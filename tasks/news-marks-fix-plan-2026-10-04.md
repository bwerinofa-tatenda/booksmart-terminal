# News marks fix plan, 2026-10-04

```
STATUS: complete
LAST UPDATED: 2026-10-04T19:46:16Z, `## CONTRACT`, `## Premises` (rows 1 to 76 and the Not evidenced list), `## Decisions` (NM-1 to NM-22), `## Steps` (the reading rules, P2 steps 2.1 to 2.3, P3 steps 3.1 to 3.10, P1 steps 1.1 to 1.4, P4 steps 4.1 to 4.4, P5 steps 5.1 to 5.7), `## For the operator's eye`, `## Risks and escalation` and `## Working notes` N1 to N39. Every phase is run from its own text: P2, P3 and P1 (N32, N34), P4 (N35), P5's backend half (N36) and its frontend half (N37). Every commit step carries its message as a wrapped block, and the fifteen planned commits pass the commit gates (N36, N37). The prose gate passes on this file as it stood at 19:46:16Z, N39 included: `vale_changed.py` exits 0 and bare vale reports 0 alerts (N39). The find texts still match after the prose edits (`match`, 167 blocks, N39).
TOOLS: PowerShell answered `git rev-parse HEAD` with 39217950f5f21039f41a53ea95fa4b3b30338b3b at 2026-10-04T15:49:11Z and with 6733c62da04b81a5b7140413f3792ae4e6e5050c at 2026-10-04T16:06:54Z, 16:19:56Z, 16:35:31Z, 16:49:44Z, 16:58:27Z, 17:06:09Z, 17:15:34Z, 17:22:23Z, 17:28:12Z, 17:33:35Z, 17:38:27Z, 17:39:43Z, 17:44:45Z, 17:53:27Z, 17:55:21Z, 17:56:34Z, 18:01:17Z, 18:03:14Z, 18:04:59Z, 18:08:11Z, 18:08:29Z, 18:11:10Z, 18:12:11Z, 18:15:21Z, 18:26:01Z, 18:36:58Z, 18:44:42Z, 18:52:58Z, 19:07:47Z, 19:08:51Z, 19:31:39Z, 19:33:40Z, 19:39:22Z, 19:44:24Z and 19:46:16Z (N8, N38, N39). Bash returned nothing twice, at about 17:36Z for a command PowerShell then answered and at about 18:44Z for an append that left the file unchanged (N35); Bash is not used for any check in this plan.
DONE: nothing committed. This run writes this one file and commits nothing.
NEXT: nothing is left for the planner. For the caller: take `## For the operator's eye` to the operator. Nothing is dispatched without the operator's go in words. At a go for P2, P3 and P1, the caller dates the CONTRACT, allocates the `Dnnn`, and briefs the implementer from step 2.1.
DECIDED: locked in `## Decisions` as NM-1 to NM-22; the notes say how each was reached. P2 reads the XML as UTC (N4, exact form N21). P1 is a registration with no clock until the first attempt (N5, exact form N20). Commit order P2, P3, P1 (N5). P3 is alembic revision 0049 with the transform in Python (N10, drafted and run in N25), a union of late and corrected keys in the state file behind a marker (N11, exact form and run in N26), and a deploy-time rule with a post-deploy query and remedy (N12). P4's look for the operator's eye is a "News" master row, default on (N22, touch points N27). P5 stores Medium USD rows as `impact='2'` outside `self._events` and puts `impact` on the wire (N23); its lesser mark is a short hollow tablet with no glyph and an `unwatched` state (N28).
OPEN: (1) P4 and P5 are the operator's to rule; neither runs without a ruling, and a ruling for a candidate other than A, or for Y2, needs new steps. (2) The go for P2, P3 and P1 is the operator's, because the three change what the trader receives. (3) Revision 0049 is run on SQLite only; its Postgres path rests on the rehearsal of step 3.7, which the caller runs before any deploy (N25). (4) Not evidenced, and listed in `## Premises`: `npx tsc -b` itself, the hook's own ruff step and `contract_freeze.py`, the build and rehearsal times, the look of the lesser mark as an image. None of the four blocks the plan; (1) to (3) gate the work.
```

Plan author: `opus-planner-xhigh` (Opus 5.5 at xhigh). Reading commit `39217950`.
A written plan ends the work: no worktree, brief, implementer, or reviewer follows this file
without the operator's go in words.

Sections on disk: `## CONTRACT`, `## Premises`, `## Decisions`, `## Steps` (the reading rules and
P2, P3, P1, P4, P5), `## For the operator's eye`, `## Risks and escalation` and
`## Working notes`.

Identifiers are local to this plan: phases `P1` to `P5`, decisions `NM-1` onward, steps `2.1`
(phase, then step), mutants `G` (P2), `MM` and `S` (P3), `M` (P1), `F` (P4), `B` and `L` (P5).
No `Dnnn` is allocated here; the caller allocates one at the go.

## CONTRACT

**FROZEN:** 2026-10-04

The operator's question: why Friday's news events (NFP and others) didn't show on the chart.
Five phases answer it. P2, P3 and P1 are the fix and ship in that commit order. P4 and P5 are each
gated on an operator ruling and are planned in full so that a ruling needs no second planning run.

### Deliverables

1. **P2, the time parse.** `EconomicCalendar._ff_to_utc` reads the feed's `<date>` and `<time>`
   as UTC. The tentative-twin key and the history-table lookup date follow. A stored release, the
   CAUTION line, the brief context, the Telegram card, the weekly schedule, and the sweep days all
   take the true time from that one change.
2. **P3, the stored rows.** Alembic revision `0049` moves every stored `econ_event` row onto its
   true instant: `event_time`, the date and time at the head of `natural_key`, and the payload's
   `event_date` and `event_time`, with a tested inverse. The posted-actual keys in
   `calendar_state.json` gain their true-time twins at the first load, so no actual is posted to
   Telegram a second time. The Timescale rehearsal script seeds and asserts the move.
3. **P1, late capture of an actual.** A check's 20-minute budget starts at its first attempt, not
   when it is scheduled. A sweep leaves an unreleased event and a polling check alone. One release
   gets one polling chain, however many refreshes ran before it.
4. **P4 (gated), the News switch.** The news marks get their own "News" row in the overlays menu,
   on by default, drawn whether or not "Event + signal pins" is on.
5. **P5 (gated), Medium releases on the chart only.** Medium-impact USD releases are stored and
   drawn as a lesser mark. They enter no CAUTION line, brief context, Telegram post, or actual
   check.

### Checks that decide done

Each is binary. The commands and the expected output are in `## Steps`.

1. Every file-scoped command named in a step exits 0 with the count that step states.
2. Each red commit fails for the reason its step states, and the commit holds test files only.
3. Each mutant in the tables for P1, P3 (the revision and the state file), P4 and P5 is killed by
   the tests the table names, and is reverted.
4. The caller's gates pass: `PYTHONPATH=src python -m pytest tests -q`,
   `python -m ruff check --no-cache src scripts tests`, and for P4 and P5 `npx tsc -b` and
   `npx vitest run` in `frontend/`.
5. `scripts/test_migrations_timescale.ps1` passes with its `0049` assert, before any deploy.
6. After the deploy, the two store queries of step 3.9 return 0 rows and 0 rows, and the three
   NFP rows read `12:30` UTC.
7. From the deploy on, the broadcaster's log holds no `Macro actual posted` line for a release
   dated before the deploy. After the first actual posted following the deploy, the broadcaster's
   state file carries `key_times` equal to `utc` (the marker is written at a save, and the load
   makes none).
8. For P1, after the first release that follows the deploy: the broadcaster's log holds
   `Calendar actual recorded` for it within 21 minutes of its release time, and no
   `Actual check timed out` line for it inside the first 20 (step 1.4).

### Anti-goals

- No change to which releases the CAUTION line, the brief context or Telegram admit (S41). P5's
  rows stay outside all three.
- No new country.
- No change to `fetch_breaking_news`.
- No second fetch cadence and no new dependency.
- No deletion of `check_actuals` or of the unused `ECONOMIC_CALENDAR` serializer. Both are
  pre-existing dead code and are named in Risks.
- No shadow stage.
- Nothing under `config/` or `skills/`.
- No change to `scripts/deploy.ps1`.
- No fix for a re-timed release stored twice (the BOJ rows of 2026-09-18). It predates this task.

## Premises

Every row was established on 2026-10-04 against `6733c62d`. `N<n>` after the evidence names the
working note that holds the full output; the note is where the output is kept, and the evidence
is the command or the `file:line` itself. "Scratch" means a file in the session scratchpad,
outside the tree; each scratch test and each planned code change is reproduced in `## Steps`.

### Why the marks didn't show

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 1 | With the shipped defaults no news tablet draws: the pins master is off and the tablets sit behind it | mechanism | `overlaySettings.ts:174` (`pins: false`), `overlays/pins.ts:143` (`if (!dc.ov.pins) return;`), `:158` (`gear.news ? newsGroups(...)`) | 2026-10-04 |
| 2 | The three stored NFP rows of 2026-10-02 sit at 16:30 UTC, four hours after the release | measured | read-only `psql`: ids 3481 to 3483, `event_time` 16:30Z, corrected 12:30Z (N9) | 2026-10-04 |
| 3 | `_ff_to_utc` builds each of its three instants in New York time | mechanism | `news/calendar.py:798`, `:804`, `:816` | 2026-10-04 |
| 4 | The store holds econ rows of impact 3 only, so a release the feed rates Medium has no row and no mark | measured | read-only `psql`: 75 `econ_event` rows, 75 with `impact='3'` (N9); `calendar.py:327` keeps `impact >= 3` | 2026-10-04 |

### P2, the time parse

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 5 | The XML `<date>` and `<time>`, read as UTC, equal the JSON feed's instant on 79 of 79 events of the week of 2026-10-04 | measured | one request to the feed at 15:54:30Z (200, 79 events), compared by index with the saved JSON body (N1) | 2026-10-04 |
| 6 | A capture of the same XML taken on 2026-02-20, under New York standard time, prints UTC wall times: `Unemployment Claims` `1:30pm`, `FOMC Meeting Minutes` `7:00pm`, UK `CPI y/y` `7:00am` | measured | Wayback raw body, 134 events, six releases read (N1) | 2026-10-04 |
| 7 | The XML's wall times don't follow New York's daylight change | observed | held on the 2 weeks measured, one in daylight time and one in standard time (rows 5 and 6) | 2026-10-04 |
| 8 | Neither body carries an `All Day` or `Tentative` time string | measured | 0 of 213 events (N1) | 2026-10-04 |
| 9 | The JSON body carries no `url` and no time string, so it can't replace the XML | measured | field names `title,country,date,impact,forecast,previous` (N1); the lookup needs `url` (`calendar.py:590-600`) | 2026-10-04 |
| 10 | `_ET` is read at six lines of `calendar.py`: three in `_ff_to_utc`, two in `_tentative_twin_key`, one in `_check_single_actual` | measured | `Grep "_ET\b"`: `:362`, `:363`, `:597`, `:798`, `:804`, `:816` | 2026-10-04 |
| 11 | The history table on an event page is dated by the feed's own date | observed | held on the 4 stored rows whose New York date differs from the feed's date (ids 10, 734, 3055, 3347); each holds an actual captured through a lookup that round-trips to the feed's date (N17) | 2026-10-04 |
| 12 | These readers take the true time from the parse with no code change: `get_upcoming`, the CAUTION line, `calendar_next`, the Telegram card, the sweep day list, the chart window | mechanism | `calendar.py:672-683`; `ai/mech_directive.py:1175-1185`; `ai/mech_inputs.py:504-521`; `telegram/formatters.py` `_macro_event_card`; `main.py:4485-4549`; `news/store.py:365-385` | 2026-10-04 |
| 13 | Nothing under `src` has ever published an `ECONOMIC_CALENDAR` event | measured | `git log -S"CalendarEvent(" -- src` returns no commit; the control `git log -S"ECONOMIC_CALENDAR" -- src/booksmart/websocket/server.py` returns `4314b60a` and `a8bfc439` (N7) | 2026-10-04 |
| 14 | The lines D575 cites as the WebSocket payload are `refresh_calendar_daily` and `publish_weekly_macro_schedule` | measured | `git show 442bc064:src/booksmart/main.py`, lines 4385 to 4400 (N7) | 2026-10-04 |
| 15 | The planned test edits fail 13 tests on the unchanged source and none on the planned code | measured | scratch copy of `tests/test_economic_calendar.py`, 79 tests, the five location-bound tests excluded (N30) | 2026-10-04 |
| 16 | Each of the six P2 mutants is killed by a named test | measured | scratch plugin, `P2_MUTANT` G1 to G6 (N30) | 2026-10-04 |
| 17 | The UTC reading turns no test red outside `tests/test_economic_calendar.py` | measured | scratch plugin over the seven files of N18: 9 failures, all in that file (N19) | 2026-10-04 |

### P3, the stored rows

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 18 | Each of the 75 stored econ rows has a `natural_key` built from its own `event_time`, and a payload whose `event_date` and `event_time` match it | measured | read-only `psql`, 75 of 75 on both (N9) | 2026-10-04 |
| 19 | No corrected key is already taken, the 75 corrected keys are distinct, and no two rows share a country and title one offset apart | measured | read-only `psql`: 0, 75 distinct, 0 (N9) | 2026-10-04 |
| 20 | Every stored row falls inside New York daylight time | measured | offset 4.0 h on 75 of 75 (N9) | 2026-10-04 |
| 21 | `scripts/deploy.ps1` runs `alembic upgrade head` from the new image while the old containers run, then `up -d`; a failed migration leaves the live application untouched | mechanism | `scripts/deploy.ps1:572-575`, `:585` | 2026-10-04 |
| 22 | The deploy's rollback retags the image and doesn't downgrade the schema | mechanism | `scripts/deploy.ps1:638-649` | 2026-10-04 |
| 23 | The alembic head is `0048` | measured | `Glob alembic/versions/004*.py`: highest is `0048_uoa_events_session_volume.py` | 2026-10-04 |
| 24 | No code under `src` reads the alembic revision at start, so an old image runs against a database at `0049` | measured | grep: one comment, `core/database.py:45` (N10) | 2026-10-04 |
| 25 | Alembic runs the chain in one transaction, so a raise inside `0049` leaves the table as it was | mechanism | `alembic/env.py:75-76` | 2026-10-04 |
| 26 | The drafted revision passes its nine tests on the SQLite store, and each of seven mutants is killed | measured | scratch run, `9 passed`; MM1 to MM7 (N25) | 2026-10-04 |
| 27 | A lightweight `sa.table()` isn't schema-translated on the test backend; a `sa.Table` is | measured | first scratch run failed with `no such table: booksmart_data.news_items`; `core/booksmart_data.py:101-103` (N25) | 2026-10-04 |
| 28 | The broadcaster's state file holds 82 posted keys, all with the late time, and is the only state file on disk | measured | `D:\booksmart-data\calendar_state.json`, 3,695 bytes, written 2026-10-02T12:31:59Z (N9) | 2026-10-04 |
| 29 | A Telegram post of an actual goes out only when `mark_actual_posted` returns true | mechanism | `main.py:4473-4483`; `calendar.py:254-262` | 2026-10-04 |
| 30 | An image ignores a state file whose `version` isn't its own | mechanism | `calendar.py:276-282` | 2026-10-04 |
| 31 | The drafted key conversion passes its six tests (five red on the unchanged source), and each of six mutants is killed | measured | scratch run, `6 passed`; S1 to S6 (N26) | 2026-10-04 |
| 32 | An old-image process writes an econ row only at a refresh or when a check records an actual | mechanism | `_persist_events` has two callers, `calendar.py:336` and `:632` | 2026-10-04 |
| 33 | The straggler pair query returns 0 on the live store and 2 on a synthetic control holding two pairs | measured | read-only `psql` at 17:14:41Z (N29) | 2026-10-04 |
| 34 | The chart reads the store on a 60 s poll, so its marks move at the first poll after the migration commits | mechanism | `websocket/server.py:247`, `:1204-1212`; `main.py:3293` (`news_fetch=news_window_snapshot`); `news/store.py:365-385` | 2026-10-04 |
| 35 | Healing rows in the application at the next refresh would reach 2 of the 75 rows | measured | only ids 3664 and 3665 fall in the current feed week (N9, N10) | 2026-10-04 |
| 36 | The zone data the revision needs is in the image | mechanism | `calendar.py:39` builds `ZoneInfo("America/New_York")` at import in the running image | 2026-10-04 |

### P1, late capture

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 37 | Each refresh stamps `now` for every event without an in-memory actual, past ones included with a zero delay | mechanism | `calendar.py:522-538` | 2026-10-04 |
| 38 | A check gives up when 20 minutes have passed since that stamp, and pops the key | mechanism | `calendar.py:563-670` (`max_wait_seconds = 20 * 60`) | 2026-10-04 |
| 39 | Sweeps run at 00:15, 06:15, 12:15 and 18:15 UTC on each release day, built from `get_upcoming(24 * 7)` | mechanism | `main.py:4518-4549`, `:4551-4555` | 2026-10-04 |
| 40 | A replay of 2026-09-30 (refresh 07:50, sweep 12:15, release 12:30) on the unchanged source captures nothing at the release, and logs the timeout at the 12:15 sweep | measured | scratch T1: `posted 0 times after 1 page requests`, log `Actual check timed out for ('2026-09-30', '12:30', ...)` (N24) | 2026-10-04 |
| 41 | With the planned code the seven P1 tests pass; five are red on the unchanged source | measured | scratch run (N24, N29) | 2026-10-04 |
| 42 | Each of the eight P1 mutants is killed by a named test | measured | scratch plugin, `P1_MUTANT` M1 to M8 (N29) | 2026-10-04 |
| 43 | The 110 existing tests of three files pass under the planned P1 code | measured | `tests/test_economic_calendar.py`, `tests/test_wp10_fix_c_esnq.py`, `tests/test_scheduler.py`: `110 passed` (N24) | 2026-10-04 |
| 44 | A release after the last sweep slot of its day is re-checked by the next refresh, so no new sweep slot is needed | mechanism | `calendar.py:324-325` clears both maps; `:522-538` schedules a zero-delay check; `main.py:52-65` puts the broadcaster's refresh at 00:05 UTC | 2026-10-04 |
| 45 | That backstop holds under the planned code | measured | scratch T7: green before and after, killed by M1 (N29) | 2026-10-04 |
| 46 | `daily_refresh` doesn't cancel the tasks an earlier refresh created | mechanism | `calendar.py:319-338` | 2026-10-04 |
| 47 | A cancel of those tasks can land after an actual is marked posted and before its Telegram send completes, which loses the post | mechanism | `main.py:4476-4478`: `mark_actual_posted` runs and saves, then `await bot.broadcast_news(...)`; the callback runs inside a check task (`calendar.py:563-670`) | 2026-10-04 |

### P4 and P5, the gated phases

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 48 | A stored settings blob gets a new top-level field only when the store version changes | mechanism | `overlaySettings.ts:160-165`, `:344-356`, `:385-389` | 2026-10-04 |
| 49 | The settings-sync server blob takes the same coercion | mechanism | `services/settingsSync.ts:134` | 2026-10-04 |
| 50 | An `OVERLAY_DEFAULTS_REV` bump re-bases a stored `cob` choice, so it isn't used to deliver the field | mechanism | `overlaySettings.ts:232`, `:245` | 2026-10-04 |
| 51 | Every calendar consumer reads `self._events`: unposted actuals, check scheduling, `get_upcoming`, `get_today`, the sweep | measured | `Grep "self\._events\b"` in `calendar.py`: `:266`, `:522`, `:677`, `:688`, `:705` | 2026-10-04 |
| 52 | `NewsStoreReader.get_upcoming` and `get_today` select every econ row whatever its impact | mechanism | `news/store.py:410-461` | 2026-10-04 |
| 53 | No profile runs with `news: off`, so no running product reads its calendar through `NewsStoreReader` | measured | `Grep "^\s*news:" config/profiles`: `gc.yaml:21` `broadcast`, `es-draft.yaml:21` `fetch`, `nq-draft.yaml:21` `fetch` | 2026-10-04 |
| 54 | The wire row carries no `impact`, and the card prints `High` from a literal | mechanism | `news/store.py:305-316`; `markerCardContent.ts:230` | 2026-10-04 |
| 55 | `impact` is rewritten on every upsert, so a re-rated release follows the feed | mechanism | `news/store.py:79-91` | 2026-10-04 |
| 56 | Medium USD releases number 4 this week against 2 kept High, and 9 against 13 in the week of 2026-02-15 | measured | the two saved feed bodies, counted by `impact` and `country` (N16) | 2026-10-04 |
| 57 | The feed re-rates a release between weeks | observed | held on the 2 weeks measured: `Unemployment Claims` is High in February and Medium this week (N16) | 2026-10-04 |
| 58 | The file-scoped baselines: seven backend files and ten frontend files, each run ending inside 30 s | measured | the tables in N18 and N29, and the baselines of N35 and N37 | 2026-10-04 |
| 59 | A first frontend test run in a cold session took 25.82 s, and the runs after it 1.64 to 1.93 s | observed | one cold sample, the run of 19:14:45Z (N37) | 2026-10-04 |
| 60 | Every Edit block in `## Steps` matches its file the stated number of times when the blocks are applied in plan order | measured | harness `match` at 19:18:01Z over 167 blocks (N32, N37) | 2026-10-04 |
| 61 | P4's red commit fails 12 tests in four files on the unchanged source; its green tree passes those four files and leaves `ChartEngine.test.ts` and `settingsSync.test.ts` at their baselines | measured | harness `p4red` and `p4green`: 5, 3, 3 and 1 failed, then 41, 24, 148 and 55 passed, with 153 and 29 (N35) | 2026-10-04 |
| 62 | Each of the eleven P4 mutants is killed by a named test | measured | harness `p4mut`, F1 to F11 (N35) | 2026-10-04 |
| 63 | P4 needs no edit to `settingsSync.test.ts` | measured | a grep of that file for `news`, `pinsGear` and `vol` finds nothing, and its 29 tests pass under the green tree (N35) | 2026-10-04 |
| 64 | P5's backend red fails 5 of the 7 new tests and the wire-shape test, on the bare tree and on the tree after P2, P3 and P1; the green tree passes | measured | harness `p5be` (N36) | 2026-10-04 |
| 65 | Each of the nine P5 backend mutants is killed by a named test | measured | harness, B1 to B9 (N36) | 2026-10-04 |
| 66 | The whitelist `impact == "3"` drops no event row stored today | measured | read-only `psql` at 19:08:14Z: `econ_event` with `impact='3'` 75 rows, `headline` with a null `impact` 8, no other pair (N36) | 2026-10-04 |
| 67 | P5's frontend red fails 9 tests in three files, on the bare tree and on the tree after P4; the green tree passes and three neighbouring files keep their baselines | measured | harness `p5fe` (N37) | 2026-10-04 |
| 68 | Each of the fifteen P5 frontend mutants is killed by a named test, on both bases | measured | harness `p5femut`, L1 to L15 (N37) | 2026-10-04 |
| 69 | The green trees of P4 and P5 raise no type diagnostic in the app project, and each red tree raises only the missing field | measured | `tscheck.mjs` over `tsconfig.app.json`, 466 root files: 16 and 0 for P4, 6 and 0 for P5 on both bases (N35, N37) | 2026-10-04 |
| 70 | The fifteen planned commits pass the message, encoding, comment-budget and test-hygiene gates | measured | harness `hooks` at 19:21:16Z, after four positive controls fired (N36, N37) | 2026-10-04 |
| 71 | The mock fixture needs no `impact`: its contract test checks the two top-level keys only | mechanism | `services/mock/fixtures/contract.test.ts:43-45`; `fixtures/events.ts:1135-1149` | 2026-10-04 |
| 72 | A no-print tablet and an invalidated signal are both drawn at reduced opacity | mechanism | `overlays/pins.ts:258`, `:534`, `:544-546` | 2026-10-04 |
| 73 | A news card lists the other releases of its bar by time and name, and a bias card lists a covered release | mechanism | `markerCardContent.ts:245-250`, `:197-208` | 2026-10-04 |
| 74 | The feed file is the current week's only, so a refresh can store no Medium row for an earlier week | mechanism | `news/calendar.py:37` (`FF_XML_URL` ends `ff_calendar_thisweek.xml`) | 2026-10-04 |
| 75 | The earlier design put the News check under the pins master on purpose, with that master off by default | mechanism | `tasks/news-mark-plan.md:604-610` (the design), `:1010` and `:1016` (its DECIDED 5 and 11); the code agrees at `overlaySettings.ts:174` | 2026-10-04 |
| 76 | A check makes at most six page requests in its 20 minutes, and a sweep today makes five before a release that P1 stops | measured | scratch T4 (6 requests, then none) and T2 (5 requests before the print on the unchanged source) (N24) | 2026-10-04 |

### Not evidenced

These are not premises. The ones that block or bound a decision are also under OPEN in the status
block.

- The Postgres path of revision `0049` (asyncpg, `timestamptz`, JSONB through alembic's own
  engine). Closed by the rehearsal of step 3.7, which the caller runs before any deploy.
- **Closed in this run, kept for the record:** the red state of the P4 and P5 frontend tests.
  This bullet said they were designed and not run, because a test copy outside `frontend/` can't
  resolve its imports. A load hook in a scratch vitest config removed that limit, and both phases
  were run from their own text (premises 61, 62, 67 and 68).
- That the planned TypeScript edits pass `npx tsc -b` itself. Premise 69 covers the app project
  through the compiler API; `tsconfig.node.json` is not in that program, and no planned edit
  touches a file it covers. The caller's gate.
- The pre-commit hook's own ruff step and `contract_freeze.py`. The harness ran the four gates of
  premise 70 and ran ruff per stage on the patched files; it did not run the hook itself.
- Which of the first two causes the operator met on Friday. It depends on the pins setting of
  the browser that was looking, which this run can't read.
- Which of Friday's other releases the feed rated Medium. That week's file can't be fetched
  again.
- How the lesser mark looks. It is specified and tested by geometry, and no image of it was
  rendered.
- How long `scripts/deploy.ps1` takes to build, and how long the Timescale rehearsal takes.
  Neither was run. The deploy-time rule of step 3.8 leaves an hour for that reason.
- The dating rule of an event page's history table beyond the 4 rows of premise 11. All four are
  JPY. A USD release early in the UTC day would separate "the feed's date" from "the release
  country's local date", and none is stored.
- How long after a release the feed's event page carries the actual. One sample: NFP's row was
  written at 12:31:43Z for a 12:30Z release.
- The 429 threshold of the feed host. The record says about twenty fetches; it was not re-measured
  and no decision below rests on it.

## Decisions

Each is locked for the implementer. NM-17 to NM-21 are the look and scope the operator rules on;
they are locked as what the steps build if the ruling is yes.

### P2

- **NM-1. Read the XML `<date>` and `<time>` as UTC.** One fetch, no join, and premises 5 to 7
  measured the one thing the earlier record left unmeasured. *Rejected:* the JSON body for dates
  with the XML for time strings and `url` (two fetches, a join, and a `natural_key` that can flip
  when one source fails; premise 9 shows the XML can't be dropped); keeping the New York reading
  and correcting each reader (six readers, premise 12, against one parse).
- **NM-2. The sentinel for `All Day`, `Tentative`, a blank and an unreadable time is midnight UTC
  of the feed's date, and the tentative twin is the same `event_date` at `00:00`.** The feed's
  date is then `event_date` on every row. *Rejected:* keeping the New York midnight sentinel, which
  leaves a zone in the parse that the feed doesn't use and puts the placeholder at `04:00` or
  `05:00` by season.
- **NM-3. The history lookup date is the event's own `event_date`.** It is the feed's date by
  construction, which is what the table is keyed on (premise 11). The value looked up for a given
  feed row doesn't change. *Rejected:* the New York date of the true instant, which misses all
  four measured rows.
- **NM-4. `_ET` and the `ZoneInfo` import stay in `calendar.py` through P2.** P3's key conversion
  uses the zone, and the two ship together. The implementer doesn't remove them.
- **NM-5. Nothing changes on the WebSocket for P2.** The payload D575 names doesn't exist
  (premises 13 and 14). The chart's `NEWS_STATE` rows take the true time from the store. The
  unused serializer stays.

### P3

- **NM-6. The rows move in alembic revision `0049`, data only, with the transform in Python.**
  The deploy runs it once, from the new image, before the recreate, while every row is still late
  (premise 21); it has a tested inverse; and Python runs the same code on the SQLite test store.
  This supersedes D575's route through `store.py`'s supersede path, which moves the key only.
  *Rejected:* healing in the application at a refresh (premise 35, and delete-on-collision code
  that would stay for good); a script run after the deploy (the new image's first refresh has by
  then inserted corrected rows beside the late ones); a migration at application start (three
  processes, so a lock); the transform in SQL (`AT TIME ZONE` has no SQLite form, so no test).
- **NM-7. The revision guards itself and orders its writes.** Before the first write it checks
  that every row's key starts with that row's own time and raises if one doesn't, which stops the
  deploy with the live application untouched (premises 21 and 25). It writes oldest first on the
  way up and newest first on the way down, so a same-name row one offset away has moved before its
  key is needed (premise 19 found none; the order covers one that arrives before the deploy).
- **NM-8. Posted keys gain their true-time twins at the first load, behind a marker.**
  `_STATE_VERSION` stays 1. A file without `"key_times": "utc"` has each key's twin added, and
  the late keys stay. `_save_state` writes the marker. *Rejected:* a version bump (premise 30: a
  rolled-back image then re-posts every released actual of the week); checking both keys at every
  read for good; editing the file by hand (the running process rewrites it from memory).
  **This is a stopgap in the repo's sense.** Owner: the caller, who files the row. Removal
  trigger: the broadcaster's state file carries the marker and 14 days have passed since the
  deploy with no image rollback. The removal deletes `_true_time_key` and the load branch.
- **NM-9. The chart needs no transition handling.** The marks move at the first poll after the
  migration commits (premise 34). No mark disappears in between.
- **NM-10. P2, P3 and P1 go out in one image through `scripts/deploy.ps1`, unchanged.** New code
  can't stop an old process, so the old-image window is handled by a rule, a query and a remedy:
  the deploy starts outside the times an old process writes (premise 32, step 3.8); the caller
  records `max(id)` first; the two queries of step 3.9 show whether a late row arrived; the remedy
  of step 3.10 is finished and unapplied. *Rejected:* a database trigger or constraint that
  refuses late keys (schema for a window of seconds, and it would break the downgrade).
- **NM-11. A rollback of the image doesn't downgrade the rows.** The old image then inserts late
  rows for the current feed week beside the corrected ones, the chart shows those releases twice,
  and no Telegram re-post follows (NM-8). The answer is to roll forward, or to run the remedy and
  then `alembic downgrade 0048` on purpose. Nothing downgrades automatically.
- **NM-12. The Timescale rehearsal carries a seed and an assert for `0049`.** It is the only
  check of the Postgres path, and the caller runs it before the deploy.

### P1

- **NM-13. `_pending_checks` maps a key to `datetime | None`.** Absent: nothing registered.
  `None`: a check is scheduled and has made no attempt. A datetime: a chain is polling, and its
  20-minute budget runs from that first attempt. A first-attempt task that wakes to find a
  datetime returns. A sweep skips an unreleased event and a polling chain. *Rejected:* a chain and
  a budget per caller (a 12:30Z release would still be served by the tail of the 12:15Z sweep, and
  pages would be polled before a release); cancelling the tasks at a refresh (premise 47: a
  post marked as sent and never sent); an epoch token per refresh (more state, same result).
- **NM-14. Commit order P2, P3, P1.** The sweep's skip of an unreleased event is a regression
  while stored times are late, so P1 never ships ahead of P2. P1's tests don't depend on P2.
- **NM-15. No sweep slot is added.** The next refresh is the backstop for a release after 18:15
  UTC (premises 44 and 45). *Rejected:* a slot at 22:15 or a sweep the next morning, which is a
  second cadence for a case the refresh already covers.
- **NM-16. New tests go in new files:** `tests/test_calendar_actual_capture.py`,
  `tests/test_calendar_posted_state.py`, `tests/test_migration_0049.py`. A new file is a whole
  write for the implementer, with no anchor to find. P2's edits stay in
  `tests/test_economic_calendar.py`, because the asserts they change live there.

### P4 and P5, for the operator's ruling

- **NM-17. P4 is a "News" master row in the overlays menu, on by default. It draws whether
  "Event + signal pins" is on or off.** `ProductOverlaySettings.news` replaces `PinsGear.news`.
  *Rejected:* candidates B, B', C and D of `## For the operator's eye`, each with its reason
  there.
- **NM-18. P4 reaches a browser with stored settings through `OVERLAY_SCHEMA_REV` 1 to 2.** The
  store version goes 4 to 5, the migration runs, and `withOverlayDefaults` fills `news`. A stored
  `pinsGear.news === false` carries over as the opt-out. No `OVERLAY_DEFAULTS_REV` bump
  (premise 50).
- **NM-19. P5 stores a Medium USD release as an `econ_event` row with `impact='2'`, outside
  `self._events`.** That one fact keeps it out of the CAUTION line, the brief context, Telegram
  and the actual checks (premise 51). `NewsStoreReader`'s two calendar readers filter on
  `impact == "3"` (premise 52). *Rejected:* a separate `kind` (kind is identity, so a re-rating
  would need a re-key, premise 57).
- **NM-20. P5 puts `impact` on the wire as an integer, and the client treats only `2` as
  Medium.** A new page against an old server then draws every release as High, which is today's
  behaviour.
- **NM-21. P5's lesser mark is a short hollow tablet with no glyph, and its card says
  `Medium` and makes no claim about a print.** No colour is used, per the operator's earlier
  rulings on the news mark. USD only (premise 56). *Rejected:* a full-size tablet at reduced
  opacity (opacity already marks a missing print and a dead signal, premise 72); a full-size
  tablet with another glyph (same size, so it doesn't read as lesser); the four stored
  currencies (choice Y2 of `## For the operator's eye`, a judgement about scope).

### The record

- **NM-22. No `Dnnn` is allocated here.** The caller allocates at the go. P2 with P3 changes
  what the trader receives (the CAUTION line fires before a release instead of hours after it,
  and Telegram cards print the true time), so that decision is the operator's and the go records
  it. P1 makes the system more active (a page request ten seconds after each release). Both facts
  are in `## Risks and escalation`.

## Steps

Order: P2 (2.1 to 2.3), P3 (3.1 to 3.10), P1 (1.1 to 1.4). P4 (4.1 to 4.4) and P5 (5.1 to 5.7)
follow only after the operator rules on them. Each of the two applies without the other and
without P1 to P3. Keep the plan's order all the same, P2, P3, P1, P4, P5: the find texts were
matched in that order and on those bases only (premise 60), so P5 before P4, or P5's backend half
before P2, is an order nobody ran. A step marked **caller** belongs to the dispatching session
and not to the implementer.

### How the implementer reads a step

- An **Edit** block names one file, the text to find, and the text that replaces it. Each find
  text matches exactly once in the file as it stands when the step is reached. A **Replace all**
  block states how many times its find text occurs. If a find text matches a different number of
  times, stop and report it. Don't adapt the text.
- A **New file** block is the whole file. Write it as given, ending in one newline.
- Some old text holds a non-ASCII character (an arrow, a long dash, a box-drawing rule). When your
  edit tool needs an exact match, copy the old text from the source file and not from this plan.
- Run every command from the repo root unless the step says `frontend/`. Tests need the source
  path: in PowerShell `$env:PYTHONPATH="src"; python -m pytest <file> -q`, in Git Bash
  `PYTHONPATH=src python -m pytest <file> -q`. Every command named here ends inside 30 seconds.
  One exception was measured: the first `npx vitest run <file>` of a session can take about 26
  seconds while its environment starts. If a first run is killed, run it once more before reading
  anything from it. If it is killed again, stop and report.
  Don't run the whole suite, `npx tsc -b`, a whole `npx vitest run`, a docker command, or a deploy.
- A **red** step must end with the count and the reason the step states. Stop and report if the
  count differs, if the failures have another reason, or if the tests pass.
- Commit after each red and each green step, and commit only the files that step names. The step
  gives the message as a block. Write that block, exactly as given, to a file named
  `commit-msg.txt` in the root of your working copy, and never `git add` that file. Then run
  `git add <files>` and `git commit --only <files> -F commit-msg.txt`. The commit hook refuses a
  body line longer than 72 characters, so don't join the lines and don't pass the body with `-m`.
  A red commit holds test files only. A green commit holds a test file only where its step names
  one. Never pass `--no-verify`. If a hook refuses the commit, stop and report the hook's own
  message.
- A **mutation** step runs only after that phase's green commit exists. For each **Mutant**
  block: apply it, run the named test file, check that the named tests fail, then run
  `git checkout -- <file>` and check that `git status --short <file>` prints nothing. Never commit
  a mutant. If a named test doesn't fail, stop and report.
- Don't touch anything under `config/` or `skills/`, `scripts/deploy.ps1`, any `.env` file, or
  any file a step doesn't name.

Baselines on the unchanged tree at `6733c62d` (N18): `tests/test_economic_calendar.py` 78 passed,
`tests/test_news_store.py` 24, `tests/test_news_store_readers.py` 16,
`tests/test_wp10_fix_c_esnq.py` 17, `tests/websocket/test_news_state.py` 16,
`tests/test_scheduler.py` 15, `tests/test_telegram_formatters.py` 88.

### P2, the time parse

#### 2.1 (red) the tests say the feed's times are UTC

Seven edits to `tests/test_economic_calendar.py`. No other file.

**Edit 2.1-a**, `tests/test_economic_calendar.py`. The whole class `TestFFToUTC`: it starts at the line `class TestFFToUTC:` and ends two blank lines above the `XML parsing tests` rule.

Find:

```python
class TestFFToUTC:
    """Test FF date/time to UTC conversion."""

    def test_standard_pm_time(self):
        """2:00pm ET on Apr 6, 2026 → 18:00 UTC (EDT active)."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "2:00pm")
        assert result is not None
        assert result.tzinfo == timezone.utc
        # Apr 6 is EDT (UTC-4), so 2:00pm ET = 18:00 UTC
        assert result.hour == 18
        assert result.minute == 0

    def test_standard_am_time(self):
        """7:00am ET on Apr 6, 2026 → 11:00 UTC (EDT active)."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "7:00am")
        assert result is not None
        assert result.hour == 11
        assert result.minute == 0

    def test_12pm_noon(self):
        """12:30pm ET → should be 16:30 UTC during EDT."""
        result = EconomicCalendar._ff_to_utc("04-09-2026", "12:30pm")
        assert result is not None
        assert result.hour == 16
        assert result.minute == 30

    def test_12am_midnight(self):
        """12:00am ET → should be 04:00 UTC during EDT."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "12:00am")
        assert result is not None
        assert result.hour == 4
        assert result.minute == 0

    def test_all_day_event(self):
        """'All Day' should default to midnight ET."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "All Day")
        assert result is not None
        assert result.date() == date(2026, 4, 5)

    def test_tentative_time(self):
        """'Tentative' should default to midnight ET."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "Tentative")
        assert result is not None

    def test_empty_time(self):
        """Empty time string should default to midnight ET."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "")
        assert result is not None

    def test_invalid_date(self):
        """Invalid date format returns None."""
        result = EconomicCalendar._ff_to_utc("2026-04-05", "2:00pm")
        assert result is None

    def test_winter_time_offset(self):
        """Jan 15 (EST, UTC-5): 2:00pm ET → 19:00 UTC."""
        result = EconomicCalendar._ff_to_utc("01-15-2026", "2:00pm")
        assert result is not None
        assert result.hour == 19
        assert result.minute == 0
```

Replace with:

```python
class TestFFToUTC:
    """The feed's date and time are UTC wall times, in summer and in winter."""

    def test_standard_pm_time(self):
        """2:00pm on Apr 6, 2026 is 14:00 UTC."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "2:00pm")
        assert result is not None
        assert result.tzinfo == timezone.utc
        assert result.hour == 14
        assert result.minute == 0

    def test_standard_am_time(self):
        """7:00am on Apr 6, 2026 is 07:00 UTC."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "7:00am")
        assert result is not None
        assert result.hour == 7
        assert result.minute == 0

    def test_12pm_noon(self):
        """12:30pm is 12:30 UTC."""
        result = EconomicCalendar._ff_to_utc("04-09-2026", "12:30pm")
        assert result is not None
        assert result.hour == 12
        assert result.minute == 30

    def test_12am_midnight(self):
        """12:00am is 00:00 UTC on the feed's own date."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "12:00am")
        assert result == datetime(2026, 4, 6, 0, 0, tzinfo=timezone.utc)

    def test_all_day_event(self):
        """'All Day' is stored at midnight UTC of the feed's date."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "All Day")
        assert result == datetime(2026, 4, 5, 0, 0, tzinfo=timezone.utc)

    def test_tentative_time(self):
        """'Tentative' is stored at midnight UTC of the feed's date."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "Tentative")
        assert result == datetime(2026, 4, 5, 0, 0, tzinfo=timezone.utc)

    def test_empty_time(self):
        """A blank time is stored at midnight UTC of the feed's date."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "")
        assert result == datetime(2026, 4, 5, 0, 0, tzinfo=timezone.utc)

    def test_unreadable_time(self):
        """A time that isn't h:MMam or h:MMpm is stored at midnight UTC too."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "after the close")
        assert result == datetime(2026, 4, 5, 0, 0, tzinfo=timezone.utc)

    def test_invalid_date(self):
        """Invalid date format returns None."""
        result = EconomicCalendar._ff_to_utc("2026-04-05", "2:00pm")
        assert result is None

    def test_winter_time_offset(self):
        """Jan 15 is in New York's winter time, and 2:00pm is still 14:00 UTC."""
        result = EconomicCalendar._ff_to_utc("01-15-2026", "2:00pm")
        assert result is not None
        assert result.hour == 14
        assert result.minute == 0
```

**Edit 2.1-b**, `tests/test_economic_calendar.py`, inside `test_a_tentative_event_that_gets_a_time_moves_its_row`.

Find:

```python
        """FF lists an event ``Tentative`` (parsed as midnight ET) and later
        publishes a concrete time. ``event_time`` is part of the identity, so
        that used to mint a SECOND row for the same event."""
        tentative = self._event(
            event_date="2026-07-23", event_time="04:00",  # midnight ET → 04:00 UTC
            event_name="Main Refinancing Rate", country="EUR",
        )
        concrete = self._event(
            event_date="2026-07-23", event_time="12:15",  # 8:15am ET
```

Replace with:

```python
        """FF lists an event ``Tentative`` (parsed as midnight UTC) and later
        publishes a concrete time. ``event_time`` is part of the identity, so
        that used to mint a SECOND row for the same event."""
        tentative = self._event(
            event_date="2026-07-23", event_time="00:00",  # the midnight UTC sentinel
            event_name="Main Refinancing Rate", country="EUR",
        )
        concrete = self._event(
            event_date="2026-07-23", event_time="12:15",
```

**Edit 2.1-c**, `tests/test_economic_calendar.py`. The whole test `test_a_tentative_event_moves_even_across_a_utc_day_boundary` is replaced by a test with a new name.

Find:

```python
    async def test_a_tentative_event_moves_even_across_a_utc_day_boundary(self, bd_session):
        """The placeholder key is midnight ET on the FF calendar day, and a late
        ET event rolls into the NEXT UTC day — so deriving it from the UTC date
        looks right all week and silently duplicates the evening releases."""
        cal = EconomicCalendar()
        # FF: BOJ Policy Rate, 07-24-2026. Tentative → midnight EDT → 04:00 UTC
        # on the 24th; concrete 11:00pm EDT → 03:00 UTC on the 25th.
        assert await cal._persist_events([
            self._event(event_date="2026-07-24", event_time="04:00",
                        event_name="BOJ Policy Rate", country="JPY")
        ]) == 1
        await cal._persist_events([
            self._event(event_date="2026-07-25", event_time="03:00",
                        event_name="BOJ Policy Rate", country="JPY")
        ])

        rows = await _news_rows()
        assert len(rows) == 1
        assert rows[0].natural_key == "2026-07-25|03:00|JPY|boj policy rate"
```

Replace with:

```python
    async def test_a_tentative_event_moves_on_the_feeds_date_not_new_yorks(self, bd_session):
        """The placeholder sits at midnight UTC on the feed's own date. A release
        early in the UTC day is still the evening before in New York, so a
        placeholder derived from the New York date would miss the row."""
        cal = EconomicCalendar()
        # BOJ Policy Rate, 07-24-2026: Tentative, then 3:00am, which is 23:00 on
        # the 23rd in New York.
        assert await cal._persist_events([
            self._event(event_date="2026-07-24", event_time="00:00",
                        event_name="BOJ Policy Rate", country="JPY")
        ]) == 1
        await cal._persist_events([
            self._event(event_date="2026-07-24", event_time="03:00",
                        event_name="BOJ Policy Rate", country="JPY")
        ])

        rows = await _news_rows()
        assert len(rows) == 1, "a time revision must move the row, not duplicate it"
        assert rows[0].natural_key == "2026-07-24|03:00|JPY|boj policy rate"
```

**Edit 2.1-d**, `tests/test_economic_calendar.py`, inside `_sentinel_and_timed`. This arrange moves with the sentinel, or the two sibling tests pass for nothing (N19).

Find:

```python
        """One FF day, one title, one country — one entry at the midnight-ET
        sentinel (All Day / Tentative / blank / unparseable all land there) and
        one at a real time. The sentinel entry carries an ``actual`` so any
        theft of its row is visible on the other event."""
        sentinel = self._event(
            event_date="2026-07-23", event_time="04:00",  # midnight EDT
```

Replace with:

```python
        """One FF day, one title, one country — one entry at the midnight-UTC
        sentinel (All Day / Tentative / blank / unparseable all land there) and
        one at a real time. The sentinel entry carries an ``actual`` so any
        theft of its row is visible on the other event."""
        sentinel = self._event(
            event_date="2026-07-23", event_time="00:00",  # the midnight UTC sentinel
```

**Replace all 2.1-e**, `tests/test_economic_calendar.py`, 4 occurrences, in the two sibling tests that follow `_sentinel_and_timed`.

Find:

```python
"2026-07-23|04:00|JPY|boj gov ueda speaks"
```

Replace with:

```python
"2026-07-23|00:00|JPY|boj gov ueda speaks"
```

**Edit 2.1-f**, `tests/test_economic_calendar.py`, the head of `TestActualCheckUsesTheFFDay`.

Find:

```python
class TestActualCheckUsesTheFFDay:
    """The history row is dated in FF's Eastern day, not the stored UTC day."""

    async def test_a_late_eastern_release_is_matched_on_its_eastern_date(self):
        cal = EconomicCalendar()
        cal._events.append(
            {
                # 00:30Z on Sep 1 is 20:30 ET on Aug 31, and FF dates the row
                # by the Eastern day, so Aug 31 is what must be looked up.
```

Replace with:

```python
class TestActualCheckUsesTheFFDay:
    """The history row is looked up on the feed's own date, which is the stored date."""

    async def test_a_release_early_in_the_utc_day_is_matched_on_the_feeds_date(self):
        cal = EconomicCalendar()
        cal._events.append(
            {
                # 00:30Z on Sep 1 is still Aug 31 in New York. The feed dates it
                # Sep 1 and the history table follows the feed's date.
```

**Edit 2.1-g**, `tests/test_economic_calendar.py`, the last assert of the same test.

Find:

```python
        assert scrape.await_args.args[1] == date(2026, 8, 31), (
            "the UTC date 2026-09-01 would match no row on the FF page"
        )
```

Replace with:

```python
        assert scrape.await_args.args[1] == date(2026, 9, 1), (
            "the New York date 2026-08-31 would match no row on the FF page"
        )
```

-> verify: `python -m pytest tests/test_economic_calendar.py -q` ends `13 failed, 66 passed`. The
13 are the nine time tests of `TestFFToUTC` (all but `test_invalid_date`),
`test_a_tentative_event_that_gets_a_time_moves_its_row`,
`test_a_tentative_event_moves_on_the_feeds_date_not_new_yorks`,
`test_a_tentative_event_still_moves_when_ff_stopped_listing_it` and
`test_a_release_early_in_the_utc_day_is_matched_on_the_feeds_date`. The reason is the old parse:
`test_standard_pm_time` reports `assert 18 == 14`. The two sibling tests pass here, and that pass
is empty until 2.2 lands (N30).

Commit `tests/test_economic_calendar.py` with this message:

```text
test(news): pin the feed's times as utc

The XML feed's date and time are UTC wall times (D575). Red until
the parse follows.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 2.2 (green) the parse reads the feed's times as UTC

Eleven edits to `src/booksmart/news/calendar.py`. No other file. `_ET`, `ZoneInfo` and `time` stay
imported and defined; step 3.5 uses `_ET` again (NM-4).

**Edit 2.2-a**, `src/booksmart/news/calendar.py`, the docstring of `_tentative_twin_key`.

Find:

```python
        ``_ff_to_utc`` collapses ``Tentative``, ``All Day`` and unparseable
        times onto midnight ET, so the same event before and after FF publishes
        a real time differs in the ``event_time`` half of its identity and used
        to land as two rows. Reconstructing the placeholder key lets the persist
        move the row instead; the FF day round-trips exactly through ET, because
        ``_ff_to_utc`` built the UTC instant from an ET wall time.
```

Replace with:

```python
        ``_ff_to_utc`` collapses ``Tentative``, ``All Day`` and unparseable
        times onto midnight UTC of the feed's date, so the same event before
        and after FF publishes a real time differs in the ``event_time`` half of
        its identity and used to land as two rows. Reconstructing the placeholder
        key lets the persist move the row instead: same date, time ``00:00``.
```

**Edit 2.2-b**, `src/booksmart/news/calendar.py`, the body of `_tentative_twin_key`.

Find:

```python
        event_dt = cls._parse_event_time(ev)
        if event_dt is None:
            return None
        ff_date = event_dt.astimezone(cls._ET).date()
        sentinel = datetime.combine(ff_date, time(0, 0), tzinfo=cls._ET).astimezone(
            timezone.utc
        )
        twin = dict(ev)
        twin["event_date"] = sentinel.date().isoformat()
        twin["event_time"] = sentinel.strftime("%H:%M")
```

Replace with:

```python
        if cls._parse_event_time(ev) is None:
            return None
        twin = dict(ev)
        twin["event_time"] = "00:00"
```

**Edit 2.2-c**, `src/booksmart/news/calendar.py`, the lookup date in `_check_single_actual`.

Find:

```python
                # FF dates the history row by its own Eastern day, so the stored
                # UTC date matches no row for anything printed after 20:00 ET.
                if event_dt is not None:
                    ff_date = event_dt.astimezone(self._ET).date()
```

Replace with:

```python
                # FF dates the history row by the feed's own date, which is the
                # stored date now that the feed is read as UTC (D575).
                if event_dt is not None:
                    ff_date = event_dt.date()
```

**Edit 2.2-d**, `src/booksmart/news/calendar.py`, the docstring of `_fetch_ff_xml`.

Find:

```python
        Times are converted from FF Eastern Time to UTC ISO format.
```

Replace with:

```python
        The feed's date and time are UTC wall times and are stored as such.
```

**Edit 2.2-e**, `src/booksmart/news/calendar.py`, one comment line in `_fetch_ff_xml`. The old line ends in a non-ASCII arrow and the word `UTC`; replace the whole line.

Find:

```python
            # Parse FF date (MM-DD-YYYY) and time (h:MMam/pm ET) → UTC
```

Replace with:

```python
            # Parse FF date (MM-DD-YYYY) and time (h:MMam/pm), both UTC
```

**Edit 2.2-f**, `src/booksmart/news/calendar.py`, the docstring of `_ff_to_utc`.

Find:

```python
        FF dates are ``MM-DD-YYYY``, times are ``h:MMam`` / ``h:MMpm`` in
        Eastern Time, or special strings like ``All Day`` / ``Tentative``.
```

Replace with:

```python
        FF dates are ``MM-DD-YYYY``, times are ``h:MMam`` / ``h:MMpm``, or
        special strings like ``All Day`` / ``Tentative``. Both are UTC wall
        times in the XML feed, in summer and in winter (D575).
```

**Edit 2.2-g**, `src/booksmart/news/calendar.py`, the `All Day` and `Tentative` site of `_ff_to_utc`.

Find:

```python
            # Default to midnight ET for "All Day" / "Tentative"
            et_dt = datetime.combine(event_date, time(0, 0), tzinfo=cls._ET)
            return et_dt.astimezone(timezone.utc)
```

Replace with:

```python
            # Midnight UTC of the feed's date for "All Day" / "Tentative"
            return datetime.combine(event_date, time(0, 0), tzinfo=timezone.utc)
```

**Edit 2.2-h**, `src/booksmart/news/calendar.py`, the unreadable-time site of `_ff_to_utc`.

Find:

```python
        if not match:
            et_dt = datetime.combine(event_date, time(0, 0), tzinfo=cls._ET)
            return et_dt.astimezone(timezone.utc)
```

Replace with:

```python
        if not match:
            return datetime.combine(event_date, time(0, 0), tzinfo=timezone.utc)
```

**Edit 2.2-i**, `src/booksmart/news/calendar.py`, the timed site of `_ff_to_utc`.

Find:

```python
        et_dt = datetime.combine(event_date, time(hour, minute), tzinfo=cls._ET)
        return et_dt.astimezone(timezone.utc)
```

Replace with:

```python
        return datetime.combine(event_date, time(hour, minute), tzinfo=timezone.utc)
```

**Edit 2.2-j**, `src/booksmart/news/calendar.py`, the docstring of `_history_row_for`.

Find:

```python
            ff_date: the release's date in FF's Eastern day.
```

Replace with:

```python
            ff_date: the release's date as the feed gives it.
```

**Edit 2.2-k**, `src/booksmart/news/calendar.py`, the docstring of `_scrape_event_page`.

Find:

```python
            ff_date: the release's date in FF's Eastern day, which is what the
```

Replace with:

```python
            ff_date: the release's date as the feed gives it, which is what the
```

-> verify: `python -m pytest tests/test_economic_calendar.py -q` ends `79 passed`. Each of
`tests/test_news_store.py` (24), `tests/test_news_store_readers.py` (16),
`tests/test_wp10_fix_c_esnq.py` (17), `tests/websocket/test_news_state.py` (16),
`tests/test_scheduler.py` (15) and `tests/test_telegram_formatters.py` (88) keeps its baseline.
`python -m ruff check --no-cache src/booksmart/news/calendar.py tests/test_economic_calendar.py`
prints `All checks passed!`.

Commit `src/booksmart/news/calendar.py` with this message:

```text
fix(news): read the calendar feed's times as utc

The feed's XML carries UTC wall times and the parse read them as
New York time, so every release sat four or five hours late (D575).

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 2.3 (mutation) six mutants of the parse

After the 2.2 commit. Each mutant is one edit to `src/booksmart/news/calendar.py`; run
`python -m pytest tests/test_economic_calendar.py -q` and revert with
`git checkout -- src/booksmart/news/calendar.py`.

**Mutant G1**, `src/booksmart/news/calendar.py`: the timed site reads New York again.

Find:

```python
        return datetime.combine(event_date, time(hour, minute), tzinfo=timezone.utc)
```

Replace with:

```python
        return datetime.combine(event_date, time(hour, minute), tzinfo=cls._ET).astimezone(timezone.utc)
```

**Mutant G2**, `src/booksmart/news/calendar.py`: the `All Day` and `Tentative` sentinel reads New York again.

Find:

```python
            # Midnight UTC of the feed's date for "All Day" / "Tentative"
            return datetime.combine(event_date, time(0, 0), tzinfo=timezone.utc)
```

Replace with:

```python
            # Midnight UTC of the feed's date for "All Day" / "Tentative"
            return datetime.combine(event_date, time(0, 0), tzinfo=cls._ET).astimezone(timezone.utc)
```

**Mutant G3**, `src/booksmart/news/calendar.py`: the unreadable-time sentinel reads New York again.

Find:

```python
        if not match:
            return datetime.combine(event_date, time(0, 0), tzinfo=timezone.utc)
```

Replace with:

```python
        if not match:
            return datetime.combine(event_date, time(0, 0), tzinfo=cls._ET).astimezone(timezone.utc)
```

**Mutant G4**, `src/booksmart/news/calendar.py`: the twin key is built from the New York date.

Find:

```python
        twin["event_time"] = "00:00"
```

Replace with:

```python
        twin["event_date"] = cls._parse_event_time(ev).astimezone(cls._ET).date().isoformat()
        twin["event_time"] = "00:00"
```

**Mutant G5**, `src/booksmart/news/calendar.py`: the lookup date goes through New York again.

Find:

```python
                    ff_date = event_dt.date()
```

Replace with:

```python
                    ff_date = event_dt.astimezone(self._ET).date()
```

**Mutant G6**, `src/booksmart/news/calendar.py`: the sibling guard is dropped.

Find:

```python
                    supersedes_natural_key=twin if twin not in known_keys else None,
```

Replace with:

```python
                    supersedes_natural_key=twin,
```

| Mutant | Tests that must fail |
|---|---|
| G1 | `test_standard_pm_time`, `test_standard_am_time`, `test_12pm_noon`, `test_12am_midnight`, `test_winter_time_offset` |
| G2 | `test_all_day_event`, `test_tentative_time`, `test_empty_time` |
| G3 | `test_unreadable_time` |
| G4 | `test_a_tentative_event_moves_on_the_feeds_date_not_new_yorks` |
| G5 | `test_a_release_early_in_the_utc_day_is_matched_on_the_feeds_date` |
| G6 | `test_a_sentinel_sibling_is_not_stolen_by_a_timed_event[AD-first]`, `test_the_single_event_persist_also_respects_a_live_sibling` |

-> verify: every row's tests fail under its mutant, and after the last revert
`git status --short src/booksmart/news/calendar.py` prints nothing and the file's tests read
`79 passed`.

### P3, the stored rows

**High-risk surface.** Steps 3.1 to 3.3 are a migration that rewrites production rows, and steps
3.4 to 3.6 guard what is posted to Telegram. Follow each block to the letter.

#### 3.1 (red) the tests for revision 0049

One new file. No other file.

**New file 3.1**, `tests/test_migration_0049.py`.

```python
"""Revision 0049 moves stored calendar releases onto their true instant."""

from __future__ import annotations

import importlib.util
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pytest
from sqlalchemy import select

from booksmart.core.booksmart_data_models import NewsItemModel
from booksmart.news.store import (
    KIND_ECON_EVENT,
    KIND_HEADLINE,
    econ_event_natural_key,
    upsert_news_item,
)

_MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0049_news_items_event_time_utc.py"
)


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0049", _MIGRATION)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


async def _run(bd, step: str) -> None:
    """Run the migration's ``upgrade`` or ``downgrade`` against the test store."""
    module = _load_migration()

    def _go(sync_conn) -> None:
        with patch.object(module.op, "get_bind", return_value=sync_conn):
            getattr(module, step)()

    async with bd.get_bd_engine().begin() as conn:
        await conn.run_sync(_go)


async def _store_release(day: str, hhmm: str, name: str, country: str = "USD", **extra) -> None:
    """Store one release the way the calendar stores it, at a given stored time."""
    event = {
        "event_date": day,
        "event_time": hhmm,
        "event_name": name,
        "country": country,
        "impact": 3,
        "forecast": "0.3%",
        "previous": "0.3%",
        "actual": extra.get("actual"),
        "url": "https://www.forexfactory.com/calendar/1-x",
    }
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key=econ_event_natural_key(event),
        title=name,
        source="forexfactory_xml",
        event_time=datetime.fromisoformat(f"{day}T{hhmm}:00+00:00"),
        impact="3",
        country=country,
        forecast="0.3%",
        previous="0.3%",
        actual=extra.get("actual"),
        first_seen_by="GC",
        payload=event,
        fetched_at=datetime(2026, 10, 2, 12, 31, 43, tzinfo=timezone.utc),
    )


async def _rows(bd) -> list[dict]:
    """Every stored row as a dict, ordered by key, with the time read as UTC."""
    async with bd.get_bd_session() as db:
        found = (await db.execute(select(NewsItemModel))).scalars().all()
    out = []
    for row in found:
        when = row.event_time
        if when is not None and when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        out.append(
            {
                "id": row.id,
                "kind": row.kind,
                "key": row.natural_key,
                "event_time": when,
                "payload": row.payload,
                "actual": row.actual,
                "fetched_at": row.fetched_at,
                "first_seen_by": row.first_seen_by,
            }
        )
    return sorted(out, key=lambda r: r["key"])


def _utc(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=timezone.utc)


async def test_upgrade_moves_a_summer_release_four_hours_earlier(bd_session):
    await _store_release("2026-10-02", "16:30", "Non-Farm Employment Change", actual="29K")
    before = (await _rows(bd_session))[0]

    await _run(bd_session, "upgrade")

    after = (await _rows(bd_session))[0]
    assert after["event_time"] == _utc("2026-10-02T12:30:00"), after
    assert after["key"] == "2026-10-02|12:30|USD|non-farm employment change", after
    assert after["payload"]["event_date"] == "2026-10-02", after
    assert after["payload"]["event_time"] == "12:30", after
    untouched = ("id", "actual", "fetched_at", "first_seen_by", "kind")
    assert {k: after[k] for k in untouched} == {k: before[k] for k in untouched}


async def test_upgrade_moves_a_winter_release_five_hours_earlier(bd_session):
    await _store_release("2026-02-19", "18:30", "Unemployment Claims")

    await _run(bd_session, "upgrade")

    after = (await _rows(bd_session))[0]
    assert after["event_time"] == _utc("2026-02-19T13:30:00"), after
    assert after["key"] == "2026-02-19|13:30|USD|unemployment claims", after


async def test_upgrade_moves_the_date_when_the_true_time_is_the_day_before(bd_session):
    await _store_release("2026-09-18", "02:30", "Late Evening Release", country="JPY")

    await _run(bd_session, "upgrade")

    after = (await _rows(bd_session))[0]
    assert after["event_time"] == _utc("2026-09-17T22:30:00"), after
    assert after["key"] == "2026-09-17|22:30|JPY|late evening release", after
    assert after["payload"]["event_date"] == "2026-09-17", after
    assert after["payload"]["event_time"] == "22:30", after


async def test_the_moved_row_is_the_one_a_corrected_fetch_lands_on(bd_session):
    """The key the migration writes must be the key the store builds from the row."""
    await _store_release("2026-10-02", "16:30", "Non-Farm Employment Change")

    await _run(bd_session, "upgrade")
    await _store_release("2026-10-02", "12:30", "Non-Farm Employment Change")

    rows = await _rows(bd_session)
    assert len(rows) == 1, [r["key"] for r in rows]
    assert econ_event_natural_key(rows[0]["payload"]) == rows[0]["key"]


async def test_upgrade_leaves_a_headline_and_a_timeless_release_alone(bd_session):
    stamp = _utc("2026-10-02T16:30:00")
    await upsert_news_item(
        kind=KIND_HEADLINE,
        natural_key="headline|https://www.forexfactory.com/news/1",
        title="Gold slips",
        source="forexfactory_news",
        event_time=stamp,
    )
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="2026-10-02||USD|untimed release",
        title="Untimed Release",
        source="forexfactory_xml",
        event_time=None,
    )
    before = await _rows(bd_session)

    await _run(bd_session, "upgrade")

    assert await _rows(bd_session) == before


async def test_upgrade_moves_two_same_named_releases_four_hours_apart(bd_session):
    """The later one moves onto the key the earlier one held."""
    await _store_release("2026-09-18", "16:30", "BOJ Press Conference", country="JPY")
    await _store_release("2026-09-18", "12:30", "BOJ Press Conference", country="JPY")

    await _run(bd_session, "upgrade")

    keys = [r["key"] for r in await _rows(bd_session)]
    assert keys == [
        "2026-09-18|08:30|JPY|boj press conference",
        "2026-09-18|12:30|JPY|boj press conference",
    ]


async def test_downgrade_puts_every_row_back(bd_session):
    await _store_release("2026-10-02", "16:30", "Non-Farm Employment Change", actual="29K")
    await _store_release("2026-02-19", "18:30", "Unemployment Claims")
    await _store_release("2026-09-18", "02:30", "Late Evening Release", country="JPY")
    await _store_release("2026-09-18", "16:30", "BOJ Press Conference", country="JPY")
    await _store_release("2026-09-18", "12:30", "BOJ Press Conference", country="JPY")
    before = await _rows(bd_session)

    await _run(bd_session, "upgrade")
    assert await _rows(bd_session) != before
    await _run(bd_session, "downgrade")

    assert await _rows(bd_session) == before


async def test_upgrade_refuses_a_key_that_does_not_carry_its_rows_time(bd_session):
    await _store_release("2026-10-02", "16:30", "Non-Farm Employment Change")
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="2026-10-02|09:00|USD|mismatched release",
        title="Mismatched Release",
        source="forexfactory_xml",
        event_time=_utc("2026-10-02T16:30:00"),
    )
    before = await _rows(bd_session)

    with pytest.raises(RuntimeError, match="natural_key does not carry"):
        await _run(bd_session, "upgrade")

    assert await _rows(bd_session) == before


def test_it_chains_onto_the_current_head():
    module = _load_migration()
    assert module.revision == "0049"
    assert module.down_revision == "0048"
```

-> verify: `python -m pytest tests/test_migration_0049.py -q` ends `9 failed`, and every failure is
a `FileNotFoundError` that names `0049_news_items_event_time_utc.py`. The revision doesn't exist
yet, which is the reason. Any other error (an `ImportError`, a missing fixture) is a stop.

Commit `tests/test_migration_0049.py` with this message:

```text
test(news): pin the move of stored releases

Revision 0049 does not exist yet, so all nine tests fail on its
missing file.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 3.2 (green) revision 0049, the data migration

One new file. No other file. Don't run `alembic` yourself; the caller runs the rehearsal and the
deploy runs the upgrade.

**New file 3.2**, `alembic/versions/0049_news_items_event_time_utc.py`.

```python
"""Move stored calendar releases onto their true instant (D575).

``_ff_to_utc`` read the feed's UTC wall times as New York time, so every
``econ_event`` row sat late by the New York offset in ``event_time``, in the
head of ``natural_key`` and in the payload. This moves all three. Data only.
It must run before a process that reads the feed as UTC writes a row, which is
the order ``scripts/deploy.ps1`` gives: tasks/news-marks-fix-plan-2026-10-04.md.

Revision ID: 0049
Revises: 0048
Create Date: 2026-10-04
"""

from datetime import datetime, timezone
from typing import Callable, Sequence, Union
from zoneinfo import ZoneInfo

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision: str = "0049"
down_revision: Union[str, None] = "0048"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_NEW_YORK = ZoneInfo("America/New_York")

# A Table, not sa.table(): only a Table follows the test backend's
# schema_translate_map, so the same statements run on SQLite and on Postgres.
_news_items = sa.Table(
    "news_items",
    sa.MetaData(),
    sa.Column("id", sa.BigInteger, primary_key=True),
    sa.Column("kind", sa.Text),
    sa.Column("natural_key", sa.Text),
    sa.Column("event_time", sa.DateTime(timezone=True)),
    sa.Column("payload", JSONB),
    schema="booksmart_data",
)


def _as_utc(stored: datetime) -> datetime:
    # The SQLite test backend drops tzinfo; Postgres returns an aware value.
    if stored.tzinfo is None:
        return stored.replace(tzinfo=timezone.utc)
    return stored.astimezone(timezone.utc)


def _to_true_instant(stored: datetime) -> datetime:
    """The stored instant's New York wall time, which is the feed's UTC time."""
    return _as_utc(stored).astimezone(_NEW_YORK).replace(tzinfo=timezone.utc)


def _to_late_instant(stored: datetime) -> datetime:
    """The old parse: the feed's UTC wall time read as New York time."""
    return _as_utc(stored).replace(tzinfo=_NEW_YORK).astimezone(timezone.utc)


def _stamp(moment: datetime) -> tuple[str, str]:
    return moment.date().isoformat(), moment.strftime("%H:%M")


def _rewrite(shift: Callable[[datetime], datetime], *, newest_first: bool) -> None:
    conn = op.get_bind()
    column = _news_items.c.event_time
    rows = conn.execute(
        sa.select(
            _news_items.c.id,
            _news_items.c.natural_key,
            _news_items.c.event_time,
            _news_items.c.payload,
        )
        .where(_news_items.c.kind == "econ_event", column.is_not(None))
        .order_by(column.desc() if newest_first else column.asc(), _news_items.c.id)
    ).all()

    # Refuse before the first write: a key that doesn't carry its own row's time
    # can't be moved by rule, and half a move is worse than none.
    strangers = [
        row.id
        for row in rows
        if not row.natural_key.startswith("|".join(_stamp(_as_utc(row.event_time))) + "|")
    ]
    if strangers:
        raise RuntimeError(
            f"news_items rows whose natural_key does not carry their event_time: {strangers}"
        )

    for row in rows:
        moved = shift(row.event_time)
        day, hhmm = _stamp(moved)
        rest = row.natural_key.split("|", 2)[2]
        values = {"event_time": moved, "natural_key": f"{day}|{hhmm}|{rest}"}
        if isinstance(row.payload, dict):
            values["payload"] = {**row.payload, "event_date": day, "event_time": hhmm}
        conn.execute(sa.update(_news_items).where(_news_items.c.id == row.id).values(**values))


def upgrade() -> None:
    # Oldest first: a row moves earlier, onto a key that only an older row of the
    # same name could hold, and that one has already moved.
    _rewrite(_to_true_instant, newest_first=False)


def downgrade() -> None:
    _rewrite(_to_late_instant, newest_first=True)
```

-> verify: `python -m pytest tests/test_migration_0049.py -q` ends `9 passed`.
`python -m ruff check --no-cache alembic/versions/0049_news_items_event_time_utc.py tests/test_migration_0049.py`
prints `All checks passed!`.

Commit the new revision file with this message:

```text
fix(news): move stored releases to their true time

Alembic revision 0049 moves each stored calendar release, its key
and its payload onto the instant the feed gave, with a tested
inverse (D575).

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 3.3 (mutation) seven mutants of the revision

After the 3.2 commit. Each mutant is one edit to
`alembic/versions/0049_news_items_event_time_utc.py`; run
`python -m pytest tests/test_migration_0049.py -q` and revert with
`git checkout -- alembic/versions/0049_news_items_event_time_utc.py`.

**Mutant MM1**, `alembic/versions/0049_news_items_event_time_utc.py`: a fixed four hours in place of the New York offset.

Find:

```python
    return _as_utc(stored).astimezone(_NEW_YORK).replace(tzinfo=timezone.utc)
```

Replace with:

```python
    return _as_utc(stored) - __import__("datetime").timedelta(hours=4)
```

**Mutant MM2**, `alembic/versions/0049_news_items_event_time_utc.py`: the key doesn't move.

Find:

```python
        values = {"event_time": moved, "natural_key": f"{day}|{hhmm}|{rest}"}
```

Replace with:

```python
        values = {"event_time": moved}
```

**Mutant MM3**, `alembic/versions/0049_news_items_event_time_utc.py`: the payload doesn't move.

Find:

```python
        if isinstance(row.payload, dict):
```

Replace with:

```python
        if False:
```

**Mutant MM4**, `alembic/versions/0049_news_items_event_time_utc.py`: headlines move too.

Find:

```python
        .where(_news_items.c.kind == "econ_event", column.is_not(None))
```

Replace with:

```python
        .where(column.is_not(None))
```

**Mutant MM5**, `alembic/versions/0049_news_items_event_time_utc.py`: the upgrade writes newest first.

Find:

```python
    _rewrite(_to_true_instant, newest_first=False)
```

Replace with:

```python
    _rewrite(_to_true_instant, newest_first=True)
```

**Mutant MM6**, `alembic/versions/0049_news_items_event_time_utc.py`: the downgrade writes oldest first.

Find:

```python
    _rewrite(_to_late_instant, newest_first=True)
```

Replace with:

```python
    _rewrite(_to_late_instant, newest_first=False)
```

**Mutant MM7**, `alembic/versions/0049_news_items_event_time_utc.py`: the guard is off.

Find:

```python
    if strangers:
```

Replace with:

```python
    if False:
```

| Mutant | Tests that must fail |
|---|---|
| MM1 | `test_upgrade_moves_a_winter_release_five_hours_earlier`, `test_downgrade_puts_every_row_back` |
| MM2 | `test_upgrade_moves_a_summer_release_four_hours_earlier`, `test_upgrade_moves_a_winter_release_five_hours_earlier`, `test_upgrade_moves_the_date_when_the_true_time_is_the_day_before`, `test_the_moved_row_is_the_one_a_corrected_fetch_lands_on`, `test_upgrade_moves_two_same_named_releases_four_hours_apart`, `test_downgrade_puts_every_row_back` |
| MM3 | `test_upgrade_moves_a_summer_release_four_hours_earlier`, `test_upgrade_moves_the_date_when_the_true_time_is_the_day_before`, `test_the_moved_row_is_the_one_a_corrected_fetch_lands_on` |
| MM4 | `test_upgrade_leaves_a_headline_and_a_timeless_release_alone` |
| MM5 | `test_upgrade_moves_two_same_named_releases_four_hours_apart`, `test_downgrade_puts_every_row_back` |
| MM6 | `test_downgrade_puts_every_row_back` |
| MM7 | `test_upgrade_refuses_a_key_that_does_not_carry_its_rows_time` |

-> verify: every row's tests fail under its mutant, and after the last revert
`git status --short alembic/versions/0049_news_items_event_time_utc.py` prints nothing and the
file's tests read `9 passed`.

#### 3.4 (red) the tests for the posted keys

One new file. No other file.

**New file 3.4**, `tests/test_calendar_posted_state.py`.

```python
"""Posted-actual keys follow the calendar's time fix (D575)."""

from __future__ import annotations

import json
from pathlib import Path

from booksmart.news.calendar import EconomicCalendar

_NFP_LATE = "2026-10-02|16:30|USD|non-farm employment change"


def _state_file(tmp_path: Path, keys: list[str]) -> Path:
    """A state file as the image before the time fix wrote it."""
    path = tmp_path / "calendar_state.json"
    body = {
        "version": 1,
        "weekly_posted_weeks": ["2026-W40"],
        "actual_posted_keys": keys,
        "updated_at": "2026-10-02T12:31:59+00:00",
    }
    path.write_text(json.dumps(body), encoding="utf-8")
    return path


def _release(
    day: str,
    hhmm: str,
    name: str = "Non-Farm Employment Change",
    country: str = "USD",
) -> dict:
    return {
        "event_date": day,
        "event_time": hhmm,
        "event_name": name,
        "country": country,
        "impact": 3,
        "actual": "29K",
    }


class TestPostedActualsFollowTheTimeFix:
    """An actual posted under the late time is not posted again under the true time."""

    def test_an_actual_posted_under_the_late_time_is_not_posted_again(self, tmp_path):
        cal = EconomicCalendar(state_file=str(_state_file(tmp_path, [_NFP_LATE])))

        again = cal.mark_actual_posted(_release("2026-10-02", "12:30"))

        assert again is False, (
            "the 12:30Z release was posted under its late 16:30Z key, "
            "so marking it must refuse and nothing is sent to Telegram twice"
        )

    def test_a_winter_key_moves_five_hours(self, tmp_path):
        late = "2026-02-19|18:30|USD|unemployment claims"
        cal = EconomicCalendar(state_file=str(_state_file(tmp_path, [late])))

        at_five = cal.is_actual_posted(_release("2026-02-19", "13:30", "Unemployment Claims"))
        at_four = cal.is_actual_posted(_release("2026-02-19", "14:30", "Unemployment Claims"))

        assert (at_five, at_four) == (True, False), (
            "a February key sits five hours late, so 13:30Z is the posted release "
            f"and 14:30Z is not; got 13:30Z={at_five}, 14:30Z={at_four}"
        )

    def test_a_key_whose_true_time_is_the_day_before_changes_its_date(self, tmp_path):
        late = "2026-09-18|02:30|JPY|late evening release"
        cal = EconomicCalendar(state_file=str(_state_file(tmp_path, [late])))

        posted = cal.is_actual_posted(
            _release("2026-09-17", "22:30", "Late Evening Release", "JPY")
        )

        assert posted, "02:30Z on the 18th, four hours late, is 22:30Z on the 17th"

    def test_the_late_key_is_kept_for_an_image_that_still_reads_late_times(self, tmp_path):
        path = _state_file(tmp_path, [_NFP_LATE])
        cal = EconomicCalendar(state_file=str(path))

        assert cal.mark_actual_posted(_release("2026-10-07", "18:00", "FOMC Meeting Minutes"))

        saved = json.loads(path.read_text(encoding="utf-8"))
        assert saved["version"] == 1, (
            f"the rolled-back image ignores any version but 1; the file says {saved['version']}"
        )
        assert _NFP_LATE in saved["actual_posted_keys"], (
            "the rolled-back image looks a release up under its late key, "
            f"and the saved file holds {saved['actual_posted_keys']}"
        )

    def test_a_saved_file_is_not_shifted_a_second_time(self, tmp_path):
        path = _state_file(tmp_path, [_NFP_LATE])
        first = EconomicCalendar(state_file=str(path))
        assert first.mark_actual_posted(_release("2026-10-07", "18:00", "FOMC Meeting Minutes"))

        second = EconomicCalendar(state_file=str(path))

        true_time = second.is_actual_posted(_release("2026-10-02", "12:30"))
        shifted_twice = second.is_actual_posted(_release("2026-10-02", "08:30"))
        assert (true_time, shifted_twice) == (True, False), (
            "a restart must read the keys it saved as they are; "
            f"12:30Z posted={true_time}, 08:30Z posted={shifted_twice}"
        )

    def test_a_key_without_a_time_does_not_stop_the_others(self, tmp_path):
        keys = ["2026-10-02||USD|untimed release", "not a key", _NFP_LATE]
        cal = EconomicCalendar(state_file=str(_state_file(tmp_path, keys)))

        timed = cal.is_actual_posted(_release("2026-10-02", "12:30"))
        untimed = cal.is_actual_posted(_release("2026-10-02", "", "Untimed Release"))

        assert (timed, untimed) == (True, True), (
            "a key that carries no time stays as it is and the rest still move; "
            f"timed posted={timed}, untimed posted={untimed}"
        )
```

-> verify: `python -m pytest tests/test_calendar_posted_state.py -q` ends `5 failed, 1 passed`.
The five failures are assertion failures: a release posted under its late key reads as not
posted under its true time. The one pass is
`test_the_late_key_is_kept_for_an_image_that_still_reads_late_times`; the unchanged code keeps the
late key trivially, and mutant S2 in step 3.6 is what pins it after the green.

Commit `tests/test_calendar_posted_state.py` with this message:

```text
test(news): pin posted keys across the time fix

The broadcaster's state file holds posted keys built from the late
times. Five tests fail until those keys follow the fix.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 3.5 (green) posted keys gain their true-time twins

Four edits to `src/booksmart/news/calendar.py`. No other file. `_STATE_VERSION` stays `1`; don't
change it.

**Edit 3.5-a**, `src/booksmart/news/calendar.py`, the class attribute above `__init__`.

Find:

```python
    _STATE_VERSION = 1
```

Replace with:

```python
    _STATE_VERSION = 1
    # Marks a state file whose posted keys carry UTC times (D575).
    _STATE_KEY_TIMES = "utc"
```

**Edit 3.5-b**, `src/booksmart/news/calendar.py`: a new classmethod directly above `_load_state`.

Find:

```python
    def _load_state(self) -> None:
```

Replace with:

```python
    @classmethod
    def _true_time_key(cls, late_key: str) -> str:
        """A posted key written under the old parse, as the UTC parse builds it."""
        parts = late_key.split("|", 2)
        if len(parts) != 3:
            return late_key
        try:
            late = datetime.fromisoformat(f"{parts[0]}T{parts[1]}").replace(tzinfo=timezone.utc)
        except ValueError:
            return late_key
        true = late.astimezone(cls._ET)
        return f"{true.date().isoformat()}|{true.strftime('%H:%M')}|{parts[2]}"

    def _load_state(self) -> None:
```

**Edit 3.5-c**, `src/booksmart/news/calendar.py`, the end of `_load_state`.

Find:

```python
                self._actual_posted_keys = {
                    str(item) for item in posted_actuals if str(item).strip()
                }
        except Exception:
            logger.exception("Failed to load calendar state file: %s", self._state_file)
```

Replace with:

```python
                self._actual_posted_keys = {
                    str(item) for item in posted_actuals if str(item).strip()
                }
                # A file from before the time fix holds late keys. Their true-time
                # twins join them, and the late keys stay for a rolled-back image.
                if data.get("key_times") != self._STATE_KEY_TIMES:
                    self._actual_posted_keys |= {
                        self._true_time_key(key) for key in self._actual_posted_keys
                    }
        except Exception:
            logger.exception("Failed to load calendar state file: %s", self._state_file)
```

**Edit 3.5-d**, `src/booksmart/news/calendar.py`, the payload in `_save_state`.

Find:

```python
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
```

Replace with:

```python
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "key_times": self._STATE_KEY_TIMES,
            }
```

-> verify: `python -m pytest tests/test_calendar_posted_state.py -q` ends `6 passed`.
`tests/test_economic_calendar.py` reads `79 passed`, `tests/test_wp10_fix_c_esnq.py` `17 passed`
and `tests/test_scheduler.py` `15 passed`.
`python -m ruff check --no-cache src/booksmart/news/calendar.py tests/test_calendar_posted_state.py`
prints `All checks passed!`.

Commit `src/booksmart/news/calendar.py` with this message:

```text
fix(news): carry posted keys across the time fix

A state file written before the fix holds posted keys with the late
times. At the first load each key gains its true-time twin, so no
actual is posted to Telegram twice, and the late keys stay for a
rolled-back image.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 3.6 (mutation) six mutants of the key conversion

After the 3.5 commit. Each mutant is one edit to `src/booksmart/news/calendar.py`; run
`python -m pytest tests/test_calendar_posted_state.py -q` and revert with
`git checkout -- src/booksmart/news/calendar.py`.

**Mutant S1**, `src/booksmart/news/calendar.py`: no key is converted.

Find:

```python
                if data.get("key_times") != self._STATE_KEY_TIMES:
```

Replace with:

```python
                if False:
```

**Mutant S2**, `src/booksmart/news/calendar.py`: the twins replace the late keys.

Find:

```python
                    self._actual_posted_keys |= {
```

Replace with:

```python
                    self._actual_posted_keys = {
```

**Mutant S3**, `src/booksmart/news/calendar.py`: the marker is never written.

Find:

```python
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "key_times": self._STATE_KEY_TIMES,
```

Replace with:

```python
                "updated_at": datetime.now(timezone.utc).isoformat(),
```

**Mutant S4**, `src/booksmart/news/calendar.py`: the marker is never read.

Find:

```python
                if data.get("key_times") != self._STATE_KEY_TIMES:
```

Replace with:

```python
                if True:
```

**Mutant S5**, `src/booksmart/news/calendar.py`: a fixed four hours in place of the New York offset.

Find:

```python
        true = late.astimezone(cls._ET)
```

Replace with:

```python
        true = late - timedelta(hours=4)
```

**Mutant S6**, `src/booksmart/news/calendar.py`: a key that can't be read raises.

Find:

```python
        if len(parts) != 3:
            return late_key
        try:
            late = datetime.fromisoformat(f"{parts[0]}T{parts[1]}").replace(tzinfo=timezone.utc)
        except ValueError:
            return late_key
```

Replace with:

```python
        late = datetime.fromisoformat(f"{parts[0]}T{parts[1]}").replace(tzinfo=timezone.utc)
```

| Mutant | Tests that must fail |
|---|---|
| S1 | `test_an_actual_posted_under_the_late_time_is_not_posted_again`, `test_a_winter_key_moves_five_hours`, `test_a_key_whose_true_time_is_the_day_before_changes_its_date`, `test_a_saved_file_is_not_shifted_a_second_time`, `test_a_key_without_a_time_does_not_stop_the_others` |
| S2 | `test_the_late_key_is_kept_for_an_image_that_still_reads_late_times` |
| S3 | `test_a_saved_file_is_not_shifted_a_second_time` |
| S4 | `test_a_saved_file_is_not_shifted_a_second_time` |
| S5 | `test_a_winter_key_moves_five_hours` |
| S6 | `test_a_key_without_a_time_does_not_stop_the_others` |

-> verify: every row's tests fail under its mutant, and after the last revert
`git status --short src/booksmart/news/calendar.py` prints nothing and
`tests/test_calendar_posted_state.py` reads `6 passed`.

#### 3.7 (green) the Timescale rehearsal seeds and asserts 0049

Three edits to `scripts/test_migrations_timescale.ps1`. No other file. The implementer makes the
edits and does **not** run the script: it starts a container and runs past 30 seconds. The script
is the only check of the revision on Postgres, and the caller runs it.

The seed is two releases stored late, the way the old parse stored them: one in New York daylight
time and one in standard time. The script seeds them while the chain is rolled back to `0021`
(the table exists from `0020`, and no later revision names it), and the re-upgrade moves them.

**Edit 3.7-a**, `scripts/test_migrations_timescale.ps1`: the seed and its assert, between the end of `Assert-0037MovedRows` and the `try {` line.

Find:

```powershell
        throw "the archive must keep the PRE-shift stamps, the rollback depends on it (got: $($archived -join ', ')) (0037)"
    }
}

try {
```

Replace with:

```powershell
        throw "the archive must keep the PRE-shift stamps, the rollback depends on it (got: $($archived -join ', ')) (0037)"
    }
}

# 0049 is a data migration too: a summer and a winter release, each stored late
# the way the old parse stored it, so a fixed four-hour move fails the winter row.
$seed0049 = "INSERT INTO booksmart_data.news_items (kind, natural_key, event_time, title, source, fetched_at, payload) VALUES " +
            "('econ_event','2026-10-02|16:30|USD|non-farm employment change','2026-10-02 16:30:00+00','Non-Farm Employment Change','forexfactory_xml','2026-10-02 12:31:43+00', " +
            "jsonb_build_object('event_date','2026-10-02','event_time','16:30','event_name','Non-Farm Employment Change','country','USD')), " +
            "('econ_event','2026-02-19|18:30|USD|unemployment claims','2026-02-19 18:30:00+00','Unemployment Claims','forexfactory_xml','2026-02-19 13:31:00+00', " +
            "jsonb_build_object('event_date','2026-02-19','event_time','18:30','event_name','Unemployment Claims','country','USD'));"

function Assert-0049MovedRows {
    $moved = @(Invoke-Psql "SELECT natural_key || '|' || to_char(event_time AT TIME ZONE 'UTC','YYYY-MM-DD HH24:MI') || '|' || (payload->>'event_date') || '|' || (payload->>'event_time') FROM booksmart_data.news_items WHERE kind='econ_event' ORDER BY natural_key;")
    if ($moved.Count -ne 2) { throw "0049 left $($moved.Count) of the 2 seeded releases (0049)" }
    if ($moved[0] -ne '2026-02-19|13:30|USD|unemployment claims|2026-02-19 13:30|2026-02-19|13:30') { throw "0049 did not move the winter release five hours (got: $($moved[0])) (0049)" }
    if ($moved[1] -ne '2026-10-02|12:30|USD|non-farm employment change|2026-10-02 12:30|2026-10-02|12:30') { throw "0049 did not move the summer release four hours (got: $($moved[1])) (0049)" }
}

try {
```

**Edit 3.7-b**, `scripts/test_migrations_timescale.ps1`: seed the two releases beside 0037's seed.

Find:

```powershell
    # Seed 0037's input while the chain is below it. See Assert-0037MovedRows.
    Invoke-Psql $seed0037 | Out-Null
```

Replace with:

```powershell
    # Seed 0037's input while the chain is below it. See Assert-0037MovedRows.
    Invoke-Psql $seed0037 | Out-Null
    Invoke-Psql $seed0049 | Out-Null
```

**Edit 3.7-c**, `scripts/test_migrations_timescale.ps1`: read the two releases back after the re-upgrade.

Find:

```powershell
    Assert-0037MovedRows
    # End by proving where the chain landed, not by proving what it found.
```

Replace with:

```powershell
    Assert-0037MovedRows
    Assert-0049MovedRows
    # End by proving where the chain landed, not by proving what it found.
```

-> verify (implementer): `git diff --numstat -- scripts/test_migrations_timescale.ps1` prints
`17	0	scripts/test_migrations_timescale.ps1` (17 lines added, none removed).

Commit `scripts/test_migrations_timescale.ps1` with this message:

```text
test(db): rehearse revision 0049 on timescale

The rehearsal seeds a summer and a winter release stored late and
reads both back after the upgrade. It is the only check of the
revision on Postgres.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

-> verify (**caller**, before any deploy, with the 3.2 commit in the tree): check free memory
first, as for a deploy build, then run `powershell -NoProfile -File scripts/test_migrations_timescale.ps1`.
It must end with `Migration rehearsal PASSED against <image>`. Then prove the assert can fail:
apply **Mutant MM1** to the revision, run the script again, and it must stop with
`0049 did not move the winter release five hours (got: 2026-02-19|14:30|USD|unemployment claims|2026-02-19 14:30|2026-02-19|14:30) (0049)`.
Revert with `git checkout -- alembic/versions/0049_news_items_event_time_utc.py`. If the clean
run fails inside `0049`, stop: that is the Postgres path this plan could not run, and the plan
goes back to the planner with the error text.

#### 3.8 (caller) before the deploy

P2, P3 and P1 go out together, in one image, through `scripts/deploy.ps1` as it stands. Nothing in
this step changes a file.

1. Step 3.7's rehearsal has passed on the commit being deployed.
2. Record the highest id and the row count. The id is what marks a straggler in step 3.9.

   ```
   docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -tA -c "select max(id), count(*) from booksmart_data.news_items where kind = 'econ_event';"
   ```

   On 2026-10-04T18:01:17Z it printed `3665|75`.
3. Run the first query of step 3.9. It must print `0` before the deploy as well. A row whose key
   doesn't carry its own time makes the revision raise, which stops the deploy with the old
   containers still running and no row changed. That is the designed stop, and it is cheaper to
   find here.
4. Pick the start time. An old-image process writes a calendar row only at a refresh or when a
   check records an actual, so the migration step should not fall near either. The build runs
   first and its length was not measured in this run, so leave an hour: start the deploy when
   none of the following began in the last 25 minutes and none begins in the next 60.
   - The daily refreshes at 00:05, 00:13 and 00:21 UTC.
   - On a day that holds a stored release: the sweep slots at 00:15, 06:15, 12:15 and 18:15 UTC.
   - A stored release's late time, which is its true time plus four hours.

   The rule lowers the odds. Step 3.9 is the net, and it finds a straggler whatever the timing.
5. The repo's standing checks for a recreate still apply (the staged `.env.prod` comparison and
   the dirty-tree gate); this plan adds nothing to them and writes no `.env` key.

#### 3.9 (caller) after the deploy

Each command is a read. `<max id>` is the number recorded in step 3.8.

1. The database is at the new revision. Today this prints `0048`; after the deploy it must print
   `0049`.

   ```
   docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -tA -c "select version_num from alembic_version;"
   ```

2. **First store query: every release's key and payload carry its own time.** Healthy: `0`.

   ```
   docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -tA -c "select count(*) from booksmart_data.news_items where kind = 'econ_event' and event_time is not null and (left(natural_key, 17) <> to_char(event_time at time zone 'UTC', 'YYYY-MM-DD|HH24:MI') || '|' or payload->>'event_date' <> to_char(event_time at time zone 'UTC', 'YYYY-MM-DD') or payload->>'event_time' <> to_char(event_time at time zone 'UTC', 'HH24:MI'));"
   ```

   This is 0 before the deploy too (measured, with two controls that flag all 75 rows, N33), so
   on its own it doesn't show that the move ran. Items 1 and 4 show that.
3. **Second store query: no release is stored twice (once late, once true).** Healthy: `0`.

   ```
   docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -tA -c "select count(*) from booksmart_data.news_items late join booksmart_data.news_items fixed on late.kind = 'econ_event' and fixed.kind = 'econ_event' and late.id <> fixed.id and substr(late.natural_key, 18) = substr(fixed.natural_key, 18) and late.event_time = ((fixed.event_time at time zone 'UTC') at time zone 'America/New_York');"
   ```

   A count above 0 is a straggler: an old-image process wrote a late row after the migration ran.
   Go to step 3.10. The query prints 0 on today's store and 2 on a synthetic control of two pairs
   (premise 33).
4. The three NFP rows sit at 12:30 UTC.

   ```
   docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -tA -c "set timezone='UTC'; select id, natural_key, event_time, payload->>'event_time' from booksmart_data.news_items where id in (3481, 3482, 3483) order by id;"
   ```

   Expected, after a first line `SET`:

   ```
   3481|2026-10-02|12:30|USD|average hourly earnings m/m|2026-10-02 12:30:00+00|12:30
   3482|2026-10-02|12:30|USD|non-farm employment change|2026-10-02 12:30:00+00|12:30
   3483|2026-10-02|12:30|USD|unemployment rate|2026-10-02 12:30:00+00|12:30
   ```

   Today each of the three reads `16:30`.
5. No actual is posted a second time. From the deploy on, the broadcaster's log (the `booksmart`
   service, which runs GC) holds no `Macro actual posted` line for a release dated before the
   deploy. Read the log the way the repo's rules say: `--tail 200` first, the newest stamp checked
   against now, and `cmd /c "docker logs ... > file 2>&1"` and not a PowerShell pipe. A healthy
   log in that window holds `Calendar refreshed:` and no `Macro actual posted` until the next real
   release.
6. After the first actual posted following the deploy, the state file carries the marker:

   ```
   (Get-Content D:\booksmart-data\calendar_state.json -Raw | ConvertFrom-Json) | Select-Object version, key_times, @{n='keys';e={$_.actual_posted_keys.Count}}
   ```

   `version` is `1` and `key_times` is `utc`. Before that first post the file is unchanged from
   the old image (82 keys on 2026-10-04, no `key_times`), because the load makes no save. That is
   expected and is not a fault.
7. Open the chart with "Event + signal pins" on and News on, and scroll to Friday 2026-10-02. The
   NFP mark sits on the 12:30 UTC bar.

#### 3.10 (caller) the remedy for a straggler, finished but unapplied

Run this only if the second query of step 3.9 printed more than 0, and before any
`alembic downgrade`, because a downgrade with a straggler present stops on the unique index.
It rewrites production rows, so it is the operator's or the caller's to run, never the
implementer's. `<max id>` is the number from step 3.8.

First look at what it would touch:

```
select late.id, late.natural_key, late.actual, fixed.id, fixed.natural_key, fixed.actual from booksmart_data.news_items late join booksmart_data.news_items fixed on late.kind = 'econ_event' and fixed.kind = 'econ_event' and late.id <> fixed.id and late.id > <max id> and substr(late.natural_key, 18) = substr(fixed.natural_key, 18) and late.event_time = ((fixed.event_time at time zone 'UTC') at time zone 'America/New_York');
```

Then, in one transaction: carry an actual the late row captured onto the true row that has none,
and delete the late row.

```
begin;
update booksmart_data.news_items fixed set actual = late.actual from booksmart_data.news_items late where late.kind = 'econ_event' and fixed.kind = 'econ_event' and late.id <> fixed.id and late.id > <max id> and substr(late.natural_key, 18) = substr(fixed.natural_key, 18) and late.event_time = ((fixed.event_time at time zone 'UTC') at time zone 'America/New_York') and fixed.actual is null and late.actual is not null;
delete from booksmart_data.news_items late using booksmart_data.news_items fixed where late.kind = 'econ_event' and fixed.kind = 'econ_event' and late.id <> fixed.id and late.id > <max id> and substr(late.natural_key, 18) = substr(fixed.natural_key, 18) and late.event_time = ((fixed.event_time at time zone 'UTC') at time zone 'America/New_York');
commit;
```

-> verify: the second query of step 3.9 prints `0`. Both statements were planned by Postgres
with `explain` and not executed (N33); neither has run against a row.

The `late.id > <max id>` term is what keeps the remedy off a pair that existed before the deploy.
None exists today (premise 19). Without a recorded `<max id>`, don't run it; read the pairs with
the first statement and decide by hand.

### P1, late capture of an actual

P1 starts only after the 3.5 commit: its edits are written against `calendar.py` as P2 and P3
leave it. It makes the system more active (a page request about ten seconds after each release),
so it carries the full mutation routine.

#### 1.1 (red) the tests for capture at the release

One new file. No other file. The tests run on a frozen clock that the test walks forward, so they
make no real wait.

**New file 1.1**, `tests/test_calendar_actual_capture.py`.

```python
"""Capture of an actual at its release: a check's budget starts at its first attempt."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

from freezegun import freeze_time

from booksmart.news.calendar import EconomicCalendar

_REAL_SLEEP = asyncio.sleep


async def _settle() -> None:
    """Let every runnable task run until it parks again or ends."""
    for _ in range(20):
        await _REAL_SLEEP(0)


class _VirtualSleep:
    """Stands in for ``asyncio.sleep`` in the calendar: a sleeper wakes once the
    frozen clock has passed its due time."""

    def __init__(self) -> None:
        self._parked: list[tuple[datetime, asyncio.Event]] = []

    async def __call__(self, delay: float) -> None:
        gate = asyncio.Event()
        due = datetime.now(timezone.utc) + timedelta(seconds=delay)
        self._parked.append((due, gate))
        await gate.wait()

    async def run_due(self) -> None:
        while True:
            now = datetime.now(timezone.utc)
            due = [gate for when, gate in self._parked if when <= now]
            if not due:
                return
            self._parked = [p for p in self._parked if p[0] > now]
            for gate in due:
                gate.set()
            await _settle()


class TestActualCaptureOwnsItsOwnClock:
    """A check's 20-minute budget starts at its first attempt, not when it is scheduled."""

    _PRINT = {"actual": "0.2%", "forecast": "0.2%", "previous": "0.3%"}

    @staticmethod
    def _event(day: str, hhmm: str) -> dict:
        return {
            "event_date": day,
            "event_time": hhmm,
            "event_name": "Core PCE Price Index m/m",
            "country": "USD",
            "impact": 3,
            "forecast": "0.2%",
            "previous": "0.3%",
            "actual": None,
            "url": "https://www.forexfactory.com/calendar/85-us-core-pce-price-index-mm",
        }

    @staticmethod
    async def _refresh(cal: EconomicCalendar, event: dict) -> None:
        feed = AsyncMock(return_value=[dict(event)])
        with patch.object(cal, "_fetch_ff_xml", feed):
            await cal.daily_refresh()
        await _settle()

    @staticmethod
    async def _run_to(clock, sleeps: _VirtualSleep, stamp: str) -> None:
        """Walk the frozen clock to ``stamp`` in 10-second steps, waking what is due."""
        target = datetime.fromisoformat(stamp).replace(tzinfo=timezone.utc)
        await _settle()
        while datetime.now(timezone.utc) < target:
            clock.tick(timedelta(seconds=10))
            await sleeps.run_due()

    async def test_a_sweep_before_the_print_does_not_cost_the_capture_at_the_print(self):
        """2026-09-30: refresh 07:50Z, sweep 12:15Z, print 12:30Z."""
        posted = AsyncMock()
        cal = EconomicCalendar()
        cal.set_actual_available_callback(posted)
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-09-30 07:50:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-09-30", "12:30"))
            await self._run_to(clock, sleeps, "2026-09-30T12:15:00")
            await cal.sweep_actuals_for_day("2026-09-30")
            await self._run_to(clock, sleeps, "2026-09-30T12:29:50")
            page.return_value = dict(self._PRINT)
            await self._run_to(clock, sleeps, "2026-09-30T12:31:00")

        assert posted.await_count == 1, (
            "the 12:30Z print must be posted by 12:31Z, before the 18:15Z sweep; "
            f"posted {posted.await_count} times after {page.await_count} page requests"
        )
        assert posted.await_args.args[0]["actual"] == "0.2%"

    async def test_a_sweep_that_runs_before_the_print_requests_no_page(self):
        """An ordinary day: the 12:15Z sweep must leave a 14:00Z print to its own check."""
        posted = AsyncMock()
        cal = EconomicCalendar()
        cal.set_actual_available_callback(posted)
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-10-05 12:10:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-10-05", "14:00"))
            await self._run_to(clock, sleeps, "2026-10-05T12:15:00")
            await cal.sweep_actuals_for_day("2026-10-05")
            await self._run_to(clock, sleeps, "2026-10-05T13:59:50")
            before_print = page.await_count
            page.return_value = dict(self._PRINT)
            await self._run_to(clock, sleeps, "2026-10-05T14:01:00")

        assert before_print == 0, (
            f"the page was requested {before_print} times before the 14:00Z print"
        )
        assert posted.await_count == 1, (
            "the 14:00Z print must be posted by 14:01Z; "
            f"posted {posted.await_count} times after {page.await_count} page requests"
        )

    async def test_two_refreshes_before_one_print_start_one_polling_chain(self):
        """Each refresh leaves a first-attempt task; the print lands at the second attempt."""
        posted = AsyncMock()
        cal = EconomicCalendar()
        cal.set_actual_available_callback(posted)
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-09-30 00:05:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-09-30", "12:30"))
            await self._run_to(clock, sleeps, "2026-09-30T07:50:00")
            await self._refresh(cal, self._event("2026-09-30", "12:30"))
            await self._run_to(clock, sleeps, "2026-09-30T12:31:00")
            page.return_value = dict(self._PRINT)
            await self._run_to(clock, sleeps, "2026-09-30T12:32:00")

        assert posted.await_count == 1, (
            "the print published a minute late must be posted at the retry; "
            f"posted {posted.await_count} times after {page.await_count} page requests"
        )
        assert page.await_count == 2, (
            f"one chain makes two requests here, and {page.await_count} were made"
        )

    async def test_a_check_gives_up_twenty_minutes_after_its_first_attempt(self):
        """No print ever lands: six requests from the print on, then silence."""
        cal = EconomicCalendar()
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-09-30 07:50:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-09-30", "12:30"))
            await self._run_to(clock, sleeps, "2026-09-30T13:00:00")
            by_one_pm = page.await_count
            await self._run_to(clock, sleeps, "2026-09-30T14:00:00")

        assert by_one_pm == 6, (
            "attempts belong at +10s, +70s and then every 300s until 20 minutes "
            f"after the first; {by_one_pm} requests were made by 13:00Z"
        )
        assert page.await_count == 6, (
            f"the chain must stop; {page.await_count} requests were made by 14:00Z"
        )

    async def test_a_sweep_leaves_a_polling_chain_alone(self):
        """The 12:15Z sweep must not start a second chain for a 12:10Z print still polling."""
        cal = EconomicCalendar()
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-09-30 07:50:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-09-30", "12:10"))
            await self._run_to(clock, sleeps, "2026-09-30T12:15:00")
            before_sweep = page.await_count
            await cal.sweep_actuals_for_day("2026-09-30")
            after_sweep = page.await_count
            await self._run_to(clock, sleeps, "2026-09-30T13:00:00")

        assert after_sweep == before_sweep, (
            f"the sweep made {after_sweep - before_sweep} request for a print "
            "whose own check was still polling"
        )
        assert page.await_count == 6, (
            f"one chain makes six requests; {page.await_count} were made"
        )

    async def test_a_later_sweep_still_captures_a_print_the_check_gave_up_on(self):
        """The safety net: the print appears hours late and the 18:15Z sweep finds it."""
        posted = AsyncMock()
        cal = EconomicCalendar()
        cal.set_actual_available_callback(posted)
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-09-30 07:50:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-09-30", "12:10"))
            await self._run_to(clock, sleeps, "2026-09-30T18:15:00")
            page.return_value = dict(self._PRINT)
            await cal.sweep_actuals_for_day("2026-09-30")
            await _settle()

        assert posted.await_count == 1, (
            "the 18:15Z sweep must capture a print its check gave up on; "
            f"posted {posted.await_count} times"
        )

    async def test_the_next_refresh_captures_an_evening_print_no_sweep_follows(self):
        """A 19:00Z print has no sweep slot behind it; the 00:05Z refresh is its safety net."""
        posted = AsyncMock()
        cal = EconomicCalendar()
        cal.set_actual_available_callback(posted)
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-12-16 18:30:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-12-16", "19:00"))
            await self._run_to(clock, sleeps, "2026-12-17T00:05:00")
            page.return_value = dict(self._PRINT)
            await self._refresh(cal, self._event("2026-12-16", "19:00"))
            await self._run_to(clock, sleeps, "2026-12-17T00:06:00")

        assert posted.await_count == 1, (
            "the 00:05Z refresh must capture a 19:00Z print its check gave up on; "
            f"posted {posted.await_count} times after {page.await_count} page requests"
        )
```

-> verify: `python -m pytest tests/test_calendar_actual_capture.py -q` ends `5 failed, 2 passed`.
The five failures are assertion failures on a count of posts or of page requests. The two passes
are `test_a_later_sweep_still_captures_a_print_the_check_gave_up_on` and
`test_the_next_refresh_captures_an_evening_print_no_sweep_follows`; they are the safety nets that
work today and must keep working, and mutants M1 and M6 in step 1.3 pin them.

Commit `tests/test_calendar_actual_capture.py` with this message:

```text
test(news): pin capture of an actual at the print

A check's 20-minute budget starts when it is scheduled, so a sweep
or a refresh before the release spends it and the release is
captured hours late. Five tests fail until the budget starts at the
first attempt.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 1.2 (green) the budget starts at the first attempt

Six edits to `src/booksmart/news/calendar.py`. No other file.

**Edit 1.2-a**, `src/booksmart/news/calendar.py`, in `__init__`.

Find:

```python
        self._pending_checks: dict[tuple[str, str, str, str], datetime] = {}
```

Replace with:

```python
        self._pending_checks: dict[tuple[str, str, str, str], datetime | None] = {}
```

**Edit 1.2-b**, `src/booksmart/news/calendar.py`, in `_schedule_upcoming_checks`.

Find:

```python
            self._pending_checks[key] = now
            self._schedule_check_task(key, delay_seconds, attempt=1)
```

Replace with:

```python
            # None until the first attempt, so the 20-minute budget starts there
            # and not at scheduling.
            self._pending_checks[key] = None
            self._schedule_check_task(key, delay_seconds, attempt=1)
```

**Edit 1.2-c**, `src/booksmart/news/calendar.py`, in `_delayed_check` inside `_schedule_check_task`.

Find:

```python
            await asyncio.sleep(delay_seconds + jitter)
            await self._check_single_actual(event_key, attempt)
```

Replace with:

```python
            await asyncio.sleep(delay_seconds + jitter)
            # Every refresh leaves a first-attempt task per event; only the
            # first to wake starts the polling chain.
            if attempt == 1 and self._pending_checks.get(event_key) is not None:
                return
            await self._check_single_actual(event_key, attempt)
```

**Edit 1.2-d**, `src/booksmart/news/calendar.py`, in `_check_single_actual`.

Find:

```python
        first_attempt_time = self._pending_checks[event_key]
        elapsed = (datetime.now(timezone.utc) - first_attempt_time).total_seconds()
```

Replace with:

```python
        first_attempt_time = self._pending_checks[event_key]
        if first_attempt_time is None:
            first_attempt_time = datetime.now(timezone.utc)
            self._pending_checks[event_key] = first_attempt_time
        elapsed = (datetime.now(timezone.utc) - first_attempt_time).total_seconds()
```

**Edit 1.2-e**, `src/booksmart/news/calendar.py`, the end of the loop in `sweep_actuals_for_day`.

Find:

```python
            if event_key not in self._pending_checks:
                self._pending_checks[event_key] = now
            await self._check_single_actual(event_key, attempt=1)
            checked += 1
```

Replace with:

```python
            # An unreleased event belongs to its scheduled check, and a datetime
            # means a chain is already polling.
            event_dt = self._parse_event_time(ev)
            if event_dt is not None and event_dt > now:
                continue
            if self._pending_checks.get(event_key) is not None:
                continue
            self._pending_checks.setdefault(event_key, None)
            await self._check_single_actual(event_key, attempt=1)
            checked += 1
```

**Edit 1.2-f**, `src/booksmart/news/calendar.py`, the first docstring line of `sweep_actuals_for_day`.

Find:

```python
        """Run immediate actual checks for all unreleased events on one day.
```

Replace with:

```python
        """Check, once each, the day's events that are due and hold no actual.
```

-> verify: `python -m pytest tests/test_calendar_actual_capture.py -q` ends `7 passed`.
`tests/test_economic_calendar.py` reads `79 passed`, `tests/test_calendar_posted_state.py`
`6 passed`, `tests/test_wp10_fix_c_esnq.py` `17 passed` and `tests/test_scheduler.py` `15 passed`.
`python -m ruff check --no-cache src/booksmart/news/calendar.py tests/test_calendar_actual_capture.py`
prints `All checks passed!`.

Commit `src/booksmart/news/calendar.py` with this message:

```text
fix(news): start a check's budget at its first try

A check is registered with no clock and takes one at its first
attempt. A sweep leaves an unreleased event and a polling check
alone, and one release gets one polling chain.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 1.3 (mutation) eight mutants of the capture

After the 1.2 commit. Each mutant is one edit to `src/booksmart/news/calendar.py`; run
`python -m pytest tests/test_calendar_actual_capture.py -q` and revert with
`git checkout -- src/booksmart/news/calendar.py`. `T1` to `T7` are the seven tests in file order.

**Mutant M1**, `src/booksmart/news/calendar.py`: the clock starts at scheduling again.

Find:

```python
            self._pending_checks[key] = None
```

Replace with:

```python
            self._pending_checks[key] = now
```

**Mutant M2**, `src/booksmart/news/calendar.py`: the sweep checks an unreleased event.

Find:

```python
            if event_dt is not None and event_dt > now:
```

Replace with:

```python
            if False:
```

**Mutant M3**, `src/booksmart/news/calendar.py`: the first attempt's time is not kept.

Find:

```python
            self._pending_checks[event_key] = first_attempt_time
```

Replace with:

```python
            pass
```

**Mutant M4**, `src/booksmart/news/calendar.py`: every first-attempt task starts a chain.

Find:

```python
            if attempt == 1 and self._pending_checks.get(event_key) is not None:
```

Replace with:

```python
            if False:
```

**Mutant M5**, `src/booksmart/news/calendar.py`: the sweep joins a polling chain. The find text is the sweep's line; the line in `_delayed_check` starts `if attempt == 1 and` and doesn't match.

Find:

```python
            if self._pending_checks.get(event_key) is not None:
```

Replace with:

```python
            if False:
```

**Mutant M6**, `src/booksmart/news/calendar.py`: the sweep registers nothing.

Find:

```python
            self._pending_checks.setdefault(event_key, None)
```

Replace with:

```python
            pass
```

**Mutant M7**, `src/booksmart/news/calendar.py`: a retry is stopped as well as a first attempt.

Find:

```python
            if attempt == 1 and self._pending_checks.get(event_key) is not None:
```

Replace with:

```python
            if self._pending_checks.get(event_key) is not None:
```

**Mutant M8**, `src/booksmart/news/calendar.py`: the sweep's release test is inverted.

Find:

```python
            if event_dt is not None and event_dt > now:
```

Replace with:

```python
            if event_dt is not None and event_dt <= now:
```

| Mutant | Tests that must fail |
|---|---|
| M1 | all seven |
| M2 | `test_a_sweep_that_runs_before_the_print_requests_no_page` (T2) |
| M3 | `test_two_refreshes_before_one_print_start_one_polling_chain` (T3), `test_a_check_gives_up_twenty_minutes_after_its_first_attempt` (T4), `test_a_sweep_leaves_a_polling_chain_alone` (T5) |
| M4 | T3 |
| M5 | T5 |
| M6 | `test_a_later_sweep_still_captures_a_print_the_check_gave_up_on` (T6) |
| M7 | T3, T4, T5, T6 |
| M8 | T2, T6 |

-> verify: every row's tests fail under its mutant, and after the last revert
`git status --short src/booksmart/news/calendar.py` prints nothing and
`tests/test_calendar_actual_capture.py` reads `7 passed`.

#### 1.4 (caller) after the deploy, at the first release

Take the first release that follows the deploy, at its true time `T` in UTC. In the broadcaster's
log (the `booksmart` service), read by the log line's own UTC stamp:

- `Calendar actual recorded: <name> (<country>) = <value>` appears between `T` and `T` plus 21
  minutes. With a print the feed's page carries at once it appears inside the first minute; how
  fast the page carries a print was measured on one release only (12:31:43Z for 12:30Z).
- No `Actual check timed out for (...)` line for that release appears before `T` plus 20 minutes.
  Under the old code that line appeared at the sweep before the release or ten seconds after it.

If the page carries no print inside 20 minutes, the timeout line appears then, and the next sweep
slot or the next refresh takes the release. That is the designed fallback and not a fault.

### P4, the News switch (gated)

**Runs only after the operator rules for NM-17.** If the ruling is for another candidate of
`## For the operator's eye`, stop: these steps don't apply as written. Every command in P4 runs
from `frontend/`, as `npx vitest run <file>`. P4 doesn't depend on P1, P2, or P3.

Baselines on the unchanged tree at `6733c62d` (N29, N35): `src/store/overlaySettings.test.ts`
38 passed, `src/features/chart/OverlayPopover.test.tsx` 24,
`src/features/chart/overlays/draw.test.ts` 147,
`src/features/chart/useOverlayData.hydrate.test.tsx` 54,
`src/features/chart/engine/ChartEngine.test.ts` 153, `src/services/settingsSync.test.ts` 29.

#### 4.1 (red) the tests say news has its own row and its own switch

Four test files, thirteen edits. No source file. The red commit doesn't pass a type check, by
design: it names `news` on types that don't carry it yet, and `vitest` doesn't check types. Don't
run `npx tsc -b`.

**Edit 4.1-a1**, `frontend/src/store/overlaySettings.test.ts`: the mirror test gains the flag, and a new test pins the default.

Find:

```ts
      kl: d.kl, cob: d.cob, lt: d.lt, gex: d.gex, sess: d.sess, pins: d.pins, lqm: d.lqm, vol: d.vol,
    });
  });
```

Replace with:

```ts
      kl: d.kl, cob: d.cob, lt: d.lt, gex: d.gex, sess: d.sess, pins: d.pins, lqm: d.lqm, vol: d.vol,
      news: d.news,
    });
  });

  it('defaults the news master ON, in the store and in the pre-store flags', () => {
    // News has its own row and draws without the pins master, so shipping it off
    // ships the marks invisible.
    expect(OVERLAY_DEFAULTS.news).toBe(true);
    expect(defaultOverlayFlags().news).toBe(true);
  });
```

**Edit 4.1-a2**, `frontend/src/store/overlaySettings.test.ts`: the two gear-key tests become three top-level tests.

Find:

```ts
  it('fills news with TRUE on a gear that predates it, and still needs no rev bump', () => {
    // The other direction from bias above, and the reason it is safe: the fill is
    // per-key, so a default-ON key arrives on an old blob without re-basing anything
    // beside it. News sits under the pins master, which is off by default, so the
    // trader still opts in once rather than twice.
    const legacy = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      cob: false,
      pinsGear: { absorption: true, sweeps: true, reactions: true, signals: false, bias: true, sizeMode: 'static' },
    } as never);
    const gear = legacy.pinsGear as typeof legacy.pinsGear & { news?: boolean };
    expect(gear.news).toBe(true);
    expect(legacy.cob).toBe(false);
    expect(legacy.pinsGear.bias).toBe(true); // the rest of the stored gear is untouched
  });

  it('honors a stored news of false rather than re-filling it from the default', () => {
    // The fill is a fill, not a re-base: a default-ON key whose stored value is OFF
    // is the trader having turned it off, and it has to survive the next reload.
    const stored = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      pinsGear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: false, sizeMode: 'relative' },
    } as never);
    expect((stored.pinsGear as typeof stored.pinsGear & { news?: boolean }).news).toBe(false);
  });
```

Replace with:

```ts
  it('fills news with TRUE on a blob that predates the row, without re-basing', () => {
    // A top-level field with no stored value takes its default, and the stored cob
    // beside it is honoured: the fill is per-key and re-bases nothing.
    const legacy = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      cob: false,
      pinsGear: { absorption: true, sweeps: true, reactions: true, signals: false, bias: true, sizeMode: 'static' },
    } as never);
    expect(legacy.news).toBe(true);
    expect(legacy.cob).toBe(false);
    expect(legacy.pinsGear.bias).toBe(true); // the rest of the stored gear is untouched
  });

  it('carries a stored pinsGear.news of false over as the opt-out', () => {
    // The switch lived in the pins gear before it had a row. An untick there is the
    // trader having turned news off, and it has to survive the move.
    const stored = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      pinsGear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: false, sizeMode: 'relative' },
    } as never);
    expect(stored.news).toBe(false);
  });

  it('lets a stored top-level news win over the old gear key', () => {
    // The row is the switch now. A blob carrying both took its top-level value from
    // the row, so the old key must not undo it.
    const both = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      news: true,
      pinsGear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: false, sizeMode: 'relative' },
    } as never);
    expect(both.news).toBe(true);
  });
```

**Edit 4.1-a3**, `frontend/src/store/overlaySettings.test.ts`: a persistence test seeded at the version a browser holds today.

Find:

```ts
    expect(gc.vol).toBe(OVERLAY_DEFAULTS.vol);
    expect(gc.cob).toBe(false); // an opt-out at the current defaultsRev survives
  });
});
```

Replace with:

```ts
    expect(gc.vol).toBe(OVERLAY_DEFAULTS.vol);
    expect(gc.cob).toBe(false); // an opt-out at the current defaultsRev survives
  });

  it('delivers the news master to the version-4 blob a browser holds today', async () => {
    // The literal 4, for the reason the literal 2 is used above. `news: undefined`
    // keeps the key out of the stored blob once the defaults carry it.
    seed(4, { ...OVERLAY_DEFAULTS, cob: false, defaultsRev: 3, news: undefined });
    const gc = await rehydrate();
    expect(gc.news).toBe(true);
    expect(gc.cob).toBe(false); // delivered by the schema counter, so nothing is re-based
  });
});
```

**Edit 4.1-b1**, `frontend/src/features/chart/OverlayPopover.test.tsx`: the test name.

Find:

```tsx
  it('renders the eight master rows (mockup #ovPop labels, then volume)', () => {
```

Replace with:

```tsx
  it('renders the nine master rows (mockup #ovPop labels, then volume, then news)', () => {
```

**Edit 4.1-b2**, `frontend/src/features/chart/OverlayPopover.test.tsx`: the ninth label.

Find:

```tsx
      'Volume bars',
    ]) {
```

Replace with:

```tsx
      'Volume bars',
      'News',
    ]) {
```

**Edit 4.1-b3**, `frontend/src/features/chart/OverlayPopover.test.tsx`: the pins gear holds five checks and no News.

Find:

```tsx
    expect(screen.getAllByRole('checkbox')).toHaveLength(6);
    // Bias is back, and only now: L3 step 10 gives it a reader in overlays/pins.ts,
    // which is the whole basis on which deleting it was ratified. News joins on the
    // same terms, and sits last because it is the only one drawn at a time rather
    // than at a price.
    for (const label of ['Absorption', 'Sweeps', 'Reactions', 'Signals', 'Bias', 'News']) {
      expect(screen.getByLabelText(label)).toBeInTheDocument();
    }
  });
```

Replace with:

```tsx
    expect(screen.getAllByRole('checkbox')).toHaveLength(5);
    // Bias is back, and only now: L3 step 10 gives it a reader in overlays/pins.ts,
    // which is the whole basis on which deleting it was ratified. News is not here:
    // it draws at a time rather than at a price and has its own master row.
    for (const label of ['Absorption', 'Sweeps', 'Reactions', 'Signals', 'Bias']) {
      expect(screen.getByLabelText(label)).toBeInTheDocument();
    }
    expect(screen.queryByLabelText('News')).toBeNull();
  });
```

**Edit 4.1-b4**, `frontend/src/features/chart/OverlayPopover.test.tsx`: the News toggle test reads the master row.

Find:

```tsx
  it('the News toggle starts on and writes its own field', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'EVENT + SIGNAL PINS settings' }));
    const news = screen.getByLabelText('News') as HTMLInputElement;
    expect(news.checked).toBe(true);

    fireEvent.click(news);
    const gear = useOverlaySettingsStore.getState().get('gc').pinsGear as { news?: boolean; bias: boolean };
    expect(gear.news).toBe(false);
    expect(gear.bias).toBe(false); // the neighbouring toggle is untouched
    const nq = useOverlaySettingsStore.getState().get('nq').pinsGear as { news?: boolean };
    expect(nq.news).toBe(true); // per-product
  });
```

Replace with:

```tsx
  it('the News row starts on, has no gear, and writes its own field', () => {
    render(<OverlayPopover product="gc" />);
    const news = screen.getByLabelText('News') as HTMLInputElement;
    expect(news.checked).toBe(true);
    // Nine rows and eight gears: one switch is the whole of the news setting.
    expect(screen.getAllByRole('button', { name: / settings$/ })).toHaveLength(8);

    fireEvent.click(news);
    expect(useOverlaySettingsStore.getState().get('gc').news).toBe(false);
    expect(useOverlaySettingsStore.getState().get('gc').pins).toBe(false); // the neighbouring master is untouched
    expect(useOverlaySettingsStore.getState().get('nq').news).toBe(true); // per-product
  });
```

**Edit 4.1-c1**, `frontend/src/features/chart/overlays/draw.test.ts`: `drawNews` takes any overlay flag.

Find:

```ts
      gearOver: Partial<PinsGear> = {},
      ov = { pins: true },
```

Replace with:

```ts
      gearOver: Partial<PinsGear> = {},
      ov: Partial<OverlayFlags> = { pins: true },
```

**Edit 4.1-c2**, `frontend/src/features/chart/overlays/draw.test.ts`: the switch is the flag, and the pins master no longer gates a tablet.

Find:

```ts
    it('honours its own gear key, the pins master, and the view cull', () => {
      expect(corners(drawNews([econ()], { news: false }))).toHaveLength(0);
      expect(corners(drawNews([econ()], {}, { pins: false }))).toHaveLength(0);
      expect(corners(drawNews([econ({ ts: 50 })]))).toHaveLength(0);
    });
```

Replace with:

```ts
    it('honours its own switch and the view cull, and ignores the pins master', () => {
      expect(corners(drawNews([econ()], {}, { pins: true, news: false }))).toHaveLength(0);
      // News is context on the time axis, so it draws with the price pins switched off.
      expect(corners(drawNews([econ()], {}, { pins: false }))).toHaveLength(4);
      expect(corners(drawNews([econ({ ts: 50 })]))).toHaveLength(0);
    });
```

**Edit 4.1-c3**, `frontend/src/features/chart/overlays/draw.test.ts`: the capsule stays under the pins master.

Find:

```ts
        const { s, hits } = both([econ()], [bias()], { bias: false });
        expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP });
        expect(s.texts).toContain('$');
        expect(hits).toHaveLength(1);
        expect(hits[0].kind).toBe('news');
      });
```

Replace with:

```ts
        const { s, hits } = both([econ()], [bias()], { bias: false });
        expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP });
        expect(s.texts).toContain('$');
        expect(hits).toHaveLength(1);
        expect(hits[0].kind).toBe('news');
      });

      it('draws the tablet whole and no capsule when the pins master is off', () => {
        // The third control. The capsule is a pin and the tablet is not, so with the
        // master off the bar carries the tablet alone, as it does with the bias gear off.
        const s = spyCtx();
        const hits: MarkHit[] = [];
        makePinsOverlay(() => ({
          absorption: [],
          sweeps: [],
          reactions: [],
          signals: [],
          bias: [bias()],
          news: [econ()],
          gear: pinsGear({ bias: true }),
        })).draw({ ...dc(s.ctx, { pins: false }), pushHit: (h: MarkHit) => hits.push(h) });
        expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP });
        expect(hits.map((h) => h.kind)).toEqual(['news']);
      });
```

**Edit 4.1-c4**, `frontend/src/features/chart/overlays/draw.test.ts`: the hit test reads the flag.

Find:

```ts
    it('pushes NOTHING when the news gear is off', () => {
      expect(drawn([newsMark], { news: false })).toHaveLength(0);
    });
```

Replace with:

```ts
    it('pushes NOTHING when the news master is off', () => {
      const { d, hits } = withHits({ pins: true, news: false });
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: [],
        news: [newsMark],
        gear: pinsGear(),
      })).draw(d);
      expect(hits).toHaveLength(0);
    });
```

**Edit 4.1-d1**, `frontend/src/features/chart/useOverlayData.hydrate.test.tsx`: the flag follows the stored master, beside the volume test it is modelled on.

Find:

```tsx
    useOverlaySettingsStore.getState().set('gc', { vol: OVERLAY_DEFAULTS.vol });
  });
});
```

Replace with:

```tsx
    useOverlaySettingsStore.getState().set('gc', { vol: OVERLAY_DEFAULTS.vol });
  });

  it('carries the stored news master through to the engine flags', async () => {
    // The tablets read `dc.ov.news` and nothing else, so this line of the settings
    // effect is the whole of the News row. A follow in both directions, as for volume.
    const { ds } = makeDataSource();
    const controller = makeController();
    const pushed: boolean[] = [];
    const realSet = controller.setOverlayFlags.bind(controller);
    controller.setOverlayFlags = (f) => {
      pushed.push(f.news);
      return realSet(f);
    };

    renderHook(() => useOverlayData(controller, 'gc', FACTS), { wrapper: wrapper(ds) });

    act(() => {
      useOverlaySettingsStore.getState().set('gc', { news: false });
    });
    await waitFor(() => expect(pushed.at(-1)).toBe(false));

    act(() => {
      useOverlaySettingsStore.getState().set('gc', { news: true });
    });
    await waitFor(() => expect(pushed.at(-1)).toBe(true));

    useOverlaySettingsStore.getState().set('gc', { news: OVERLAY_DEFAULTS.news });
  });
});
```

-> verify, each from `frontend/`:

| Command | Ends with |
|---|---|
| `npx vitest run src/store/overlaySettings.test.ts` | `5 failed \| 36 passed (41)` |
| `npx vitest run src/features/chart/OverlayPopover.test.tsx` | `3 failed \| 21 passed (24)` |
| `npx vitest run src/features/chart/overlays/draw.test.ts` | `3 failed \| 145 passed (148)` |
| `npx vitest run src/features/chart/useOverlayData.hydrate.test.tsx` | `1 failed \| 54 passed (55)` |

The twelve failures, and why each fails on the unchanged source:

- Settings store: the default test, the fill test, the carry-over test and the top-level test
  read `news` as `undefined`, because the store has no top-level `news`. The version-4 test reads
  `undefined` too: the store version is still 4, so no migration runs.
- Popover: `renders the nine master rows` and `the News row starts on` find no `News` label in
  the master list. `the pins gear carries only toggles that draw on the chart` counts 6 checks.
- Draw: `honours its own switch` draws 4 corners with `news: false`, because the overlay reads
  the gear key. `draws the tablet whole and no capsule` draws nothing, because the pins master
  returns early. `pushes NOTHING when the news master is off` gets 1 hit.
- Hydrate: `carries the stored news master` times out waiting for `false`, because the flags
  carry no `news`.

Commit the four test files, and nothing else, with this message:

```text
test(chart): pin the news row and its own switch

News gets a master row of its own and draws whether or not the pins
master is on. Red until the overlay, the store and the menu follow.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 4.2 (green) the row, the flag, and the gate

Five source files, and three arrange-only edits in two test files. The test edits change no
`expect` line. The type `PinsGear` loses `news` and `OverlayFlags` gains it, so two typed test
literals must follow or the caller's type check fails: without 4.2-f1 the check reports `TS2353`
at the `pinsGear` helper, and without 4.2-f3 it reports `TS2322` at the `flags` helper (N35).
4.2-f2 is not forced by a type: its three literals reach the overlay untyped, and the edit
removes a key nothing reads any more.

**Edit 4.2-a1**, `frontend/src/store/overlaySettings.ts`: `PinsGear` loses the key.

Find:

```ts
  bias: boolean;
  /** News marks on the time axis. Default ON, unlike bias: it sits under the `pins`
   *  master, which is off, so one flip shows news with everything else. News has no
   *  list surface, so this switch governs the chart alone. */
  news: boolean;
  sizeMode: SizeMode;
}
```

Replace with:

```ts
  bias: boolean;
  sizeMode: SizeMode;
}
```

**Edit 4.2-a2**, `frontend/src/store/overlaySettings.ts`: the master field.

Find:

```ts
  pins: boolean;
  vol: boolean;
  /** re-base marker: bumped when the default-on set changes so stale persisted
```

Replace with:

```ts
  pins: boolean;
  vol: boolean;
  /** News marks in the time-axis band. Its own master, so they draw with `pins` off. */
  news: boolean;
  /** re-base marker: bumped when the default-on set changes so stale persisted
```

**Edit 4.2-a3**, `frontend/src/store/overlaySettings.ts`: the comment above the schema counter.

Find:

```ts
 *  2026-09-21). Separate from `OVERLAY_DEFAULTS_REV` because the two bumps do
```

Replace with:

```ts
 *  2026-09-21; 2: `news`). Separate from `OVERLAY_DEFAULTS_REV` because the two bumps do
```

**Edit 4.2-a4**, `frontend/src/store/overlaySettings.ts`: the schema counter. This is what makes the migration run for a browser that already holds settings.

Find:

```ts
export const OVERLAY_SCHEMA_REV = 1;
```

Replace with:

```ts
export const OVERLAY_SCHEMA_REV = 2;
```

**Edit 4.2-a5**, `frontend/src/store/overlaySettings.ts`: the default.

Find:

```ts
  vol: true,
  defaultsRev: OVERLAY_DEFAULTS_REV,
```

Replace with:

```ts
  vol: true,
  // ON for the reason `vol` is: a trader who never opens this menu would otherwise
  // never see a release on the chart.
  news: true,
  defaultsRev: OVERLAY_DEFAULTS_REV,
```

**Edit 4.2-a6**, `frontend/src/store/overlaySettings.ts`: the default gear loses the key.

Find:

```ts
  pinsGear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: true, sizeMode: 'relative' },
```

Replace with:

```ts
  pinsGear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, sizeMode: 'relative' },
```

**Edit 4.2-a7**, `frontend/src/store/overlaySettings.ts`: the coercion fills the field and carries a stored untick over.

Find:

```ts
    vol: bool(p.vol, d.vol),
    defaultsRev: OVERLAY_DEFAULTS_REV,
```

Replace with:

```ts
    vol: bool(p.vol, d.vol),
    // The switch lived at `pinsGear.news` before it had a row, so a stored untick there
    // is the opt-out this field inherits. The gear rebuild below drops the old key.
    news: bool(p.news, bool((partial.pinsGear as { news?: unknown } | undefined)?.news, d.news)),
    defaultsRev: OVERLAY_DEFAULTS_REV,
```

**Edit 4.2-a8**, `frontend/src/store/overlaySettings.ts`: the gear rebuild stops naming the key.

Find:

```ts
      bias: bool(pn.bias, d.pinsGear.bias),
      news: bool(pn.news, d.pinsGear.news),
      sizeMode: enumOf(pn.sizeMode, SIZE_MODES, d.pinsGear.sizeMode),
```

Replace with:

```ts
      bias: bool(pn.bias, d.pinsGear.bias),
      sizeMode: enumOf(pn.sizeMode, SIZE_MODES, d.pinsGear.sizeMode),
```

**Edit 4.2-b1**, `frontend/src/features/chart/engine/types.ts`: the engine flag.

Find:

```ts
  /** Volume bars along the bottom of the PRICE pane (operator 2026-09-21). */
  vol: boolean;
}
```

Replace with:

```ts
  /** Volume bars along the bottom of the PRICE pane (operator 2026-09-21). */
  vol: boolean;
  /** News marks in the time-axis band. Separate from `pins`, which gates the price pins. */
  news: boolean;
}
```

**Edit 4.2-b2**, `frontend/src/features/chart/engine/types.ts`: the pre-store default.

Find:

```ts
  return { kl: true, cob: true, lt: true, gex: true, sess: true, pins: false, lqm: false, vol: true };
```

Replace with:

```ts
  return { kl: true, cob: true, lt: true, gex: true, sess: true, pins: false, lqm: false, vol: true, news: true };
```

**Edit 4.2-c1**, `frontend/src/features/chart/useOverlayData.ts`: the stored master reaches the engine.

Find:

```ts
      lqm: settings.lqm,
      vol: settings.vol,
    });
```

Replace with:

```ts
      lqm: settings.lqm,
      vol: settings.vol,
      news: settings.news,
    });
```

**Edit 4.2-d1**, `frontend/src/features/chart/overlays/pins.ts`: the early return becomes a gate on the price pins only.

Find:

```ts
      if (!dc.ov.pins) return;
      const { absorption, sweeps, reactions, signals, bias, news, gear } = getState();
      if (gear.absorption) drawEventPins(dc, absorption, gear.sizeMode, 'absorption');
      if (gear.sweeps) drawEventPins(dc, sweeps, gear.sizeMode, 'sweep');
      if (gear.reactions) drawReactionPins(dc, reactions);
      if (gear.signals) drawSignalPins(dc, signals);
```

Replace with:

```ts
      const { absorption, sweeps, reactions, signals, bias, news, gear } = getState();
      // The pins master gates the price pins and the bias capsule. News has its own
      // master, so the tablets draw with this one off.
      const pins = dc.ov.pins;
      if (pins) {
        if (gear.absorption) drawEventPins(dc, absorption, gear.sizeMode, 'absorption');
        if (gear.sweeps) drawEventPins(dc, sweeps, gear.sizeMode, 'sweep');
        if (gear.reactions) drawReactionPins(dc, reactions);
        if (gear.signals) drawSignalPins(dc, signals);
      }
```

**Edit 4.2-d2**, `frontend/src/features/chart/overlays/pins.ts`: the two band marks take their own gates.

Find:

```ts
      const capsules = gear.bias ? biasGroups(dc.vb, dc.i2x, bias) : null;
      const tablets = gear.news ? newsGroups(dc.vb, dc.i2x, news, dc.lastTs) : null;
```

Replace with:

```ts
      const capsules = pins && gear.bias ? biasGroups(dc.vb, dc.i2x, bias) : null;
      const tablets = dc.ov.news ? newsGroups(dc.vb, dc.i2x, news, dc.lastTs) : null;
```

**Edit 4.2-e1**, `frontend/src/features/chart/OverlayPopover.tsx`: the master key.

Find:

```tsx
type MasterKey = 'kl' | 'cob' | 'lt' | 'lqm' | 'gex' | 'sess' | 'pins' | 'vol';
```

Replace with:

```tsx
type MasterKey = 'kl' | 'cob' | 'lt' | 'lqm' | 'gex' | 'sess' | 'pins' | 'vol' | 'news';
```

**Edit 4.2-e2**, `frontend/src/features/chart/OverlayPopover.tsx`: a row may have no gear.

Find:

```tsx
interface RowDef {
  key: MasterKey;
  gear: GearKey;
```

Replace with:

```tsx
interface RowDef {
  key: MasterKey;
  /** Absent on a row whose one switch is the whole setting. It draws no gear button. */
  gear?: GearKey;
```

**Edit 4.2-e3**, `frontend/src/features/chart/OverlayPopover.tsx`: the ninth row.

Find:

```tsx
  { key: 'vol', gear: 'volumeGear', label: 'Volume bars', title: 'VOLUME BARS' },
];
```

Replace with:

```tsx
  { key: 'vol', gear: 'volumeGear', label: 'Volume bars', title: 'VOLUME BARS' },
  { key: 'news', label: 'News', title: 'NEWS' },
];
```

**Edit 4.2-e4**, `frontend/src/features/chart/OverlayPopover.tsx`: the gear view narrows on the key it was opened with.

Find:

```tsx
  if (activeRow) {
```

Replace with:

```tsx
  if (activeRow && gearKey !== null) {
```

**Edit 4.2-e5**, `frontend/src/features/chart/OverlayPopover.tsx`: the gear view renders from that key.

Find:

```tsx
        {renderGear(activeRow.gear, settings, setGear, product, floors, vpFellBack)}
```

Replace with:

```tsx
        {renderGear(gearKey, settings, setGear, product, floors, vpFellBack)}
```

**Edit 4.2-e6**, `frontend/src/features/chart/OverlayPopover.tsx`: the row reads its gear once.

Find:

```tsx
        const id = `ov-${product}-${row.key}`;
        return (
```

Replace with:

```tsx
        const id = `ov-${product}-${row.key}`;
        const gear = row.gear;
        return (
```

**Edit 4.2-e7**, `frontend/src/features/chart/OverlayPopover.tsx`: the gear button renders only for a row that has one.

Find:

```tsx
            <label htmlFor={id}>{row.label}</label>
            <button
              type="button"
              className="gear"
              aria-label={`${row.title} settings`}
              onClick={() => setGearKey(row.gear)}
            >
              <Settings2 size={12} strokeWidth={1.6} />
            </button>
```

Replace with:

```tsx
            <label htmlFor={id}>{row.label}</label>
            {gear !== undefined && (
              <button
                type="button"
                className="gear"
                aria-label={`${row.title} settings`}
                onClick={() => setGearKey(gear)}
              >
                <Settings2 size={12} strokeWidth={1.6} />
              </button>
            )}
```

**Edit 4.2-e8**, `frontend/src/features/chart/OverlayPopover.tsx`: the pins gear loses its News check.

Find:

```tsx
          {/* Last, because it is the only pin drawn at a TIME rather than at a price:
              the news marks sit in the axis band, not in the chart body. */}
          <Check
            id="ping-nws"
            label="News"
            checked={s.pinsGear.news}
            onChange={(v) => setGear(product, 'pinsGear', { news: v })}
          />
          <GearLabel>SIZE MODE</GearLabel>
```

Replace with:

```tsx
          <GearLabel>SIZE MODE</GearLabel>
```

**Edit 4.2-f1**, `frontend/src/features/chart/overlays/draw.test.ts` (arrange only): the gear helper stops supplying the removed key.

Find:

```ts
  bias: false,
  news: true,
  sizeMode: 'static',
  ...over,
});
```

Replace with:

```ts
  bias: false,
  sizeMode: 'static',
  ...over,
});
```

**Replace all 4.2-f2**, `frontend/src/features/chart/overlays/draw.test.ts`, 3 occurrences (arrange only): the three literal gears.

Find:

```ts
      gear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: true, sizeMode: 'static' },
```

Replace with:

```ts
      gear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, sizeMode: 'static' },
```

**Edit 4.2-f3**, `frontend/src/features/chart/engine/ChartEngine.test.ts` (arrange only): the flags helper names the new flag.

Find:

```ts
    lqm: false,
    vol: false,
    ...over,
```

Replace with:

```ts
    lqm: false,
    vol: false,
    news: false,
    ...over,
```

-> verify, each from `frontend/`:

| Command | Ends with |
|---|---|
| `npx vitest run src/store/overlaySettings.test.ts` | `41 passed (41)` |
| `npx vitest run src/features/chart/OverlayPopover.test.tsx` | `24 passed (24)` |
| `npx vitest run src/features/chart/overlays/draw.test.ts` | `148 passed (148)` |
| `npx vitest run src/features/chart/useOverlayData.hydrate.test.tsx` | `55 passed (55)` |
| `npx vitest run src/features/chart/engine/ChartEngine.test.ts` | `153 passed (153)` |
| `npx vitest run src/services/settingsSync.test.ts` | `29 passed (29)` |

Commit the five source files and the two test files of 4.2-f1 to 4.2-f3 with this message:

```text
feat(chart): give news marks their own switch

News moves out of the pins gear into a master row of its own, on by
default, and the tablets draw whether or not the pins master is on.
A stored untick of the old gear switch carries over. The schema
counter moves so a browser that already holds settings gets the
field.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 4.3 (mutation) eleven mutants of the switch

After the 4.2 commit. Each mutant is one edit to one source file. Run the named test file from
`frontend/`, check the named tests fail, then revert with `git checkout -- <file>` from the repo
root.

**Mutant F1**, `frontend/src/features/chart/overlays/pins.ts`: the tablets stay under the pins master.

Find:

```ts
      const tablets = dc.ov.news ? newsGroups(dc.vb, dc.i2x, news, dc.lastTs) : null;
```

Replace with:

```ts
      const tablets = pins && dc.ov.news ? newsGroups(dc.vb, dc.i2x, news, dc.lastTs) : null;
```

**Mutant F2**, `frontend/src/features/chart/overlays/pins.ts`: the tablets ignore their own master.

Find:

```ts
      const tablets = dc.ov.news ? newsGroups(dc.vb, dc.i2x, news, dc.lastTs) : null;
```

Replace with:

```ts
      const tablets = dc.ov.news || true ? newsGroups(dc.vb, dc.i2x, news, dc.lastTs) : null;
```

**Mutant F3**, `frontend/src/features/chart/overlays/pins.ts`: the capsule leaves the pins master.

Find:

```ts
      const capsules = pins && gear.bias ? biasGroups(dc.vb, dc.i2x, bias) : null;
```

Replace with:

```ts
      const capsules = gear.bias ? biasGroups(dc.vb, dc.i2x, bias) : null;
```

**Mutant F4**, `frontend/src/features/chart/overlays/pins.ts`: the price pins leave the pins master.

Find:

```ts
      if (pins) {
```

Replace with:

```ts
      if (pins || true) {
```

**Mutant F5**, `frontend/src/store/overlaySettings.ts`: the schema counter is not moved.

Find:

```ts
export const OVERLAY_SCHEMA_REV = 2;
```

Replace with:

```ts
export const OVERLAY_SCHEMA_REV = 1;
```

**Mutant F6**, `frontend/src/store/overlaySettings.ts`: a stored untick of the old gear switch is lost.

Find:

```ts
    news: bool(p.news, bool((partial.pinsGear as { news?: unknown } | undefined)?.news, d.news)),
```

Replace with:

```ts
    news: bool(p.news, d.news),
```

**Mutant F7**, `frontend/src/store/overlaySettings.ts`: the old gear key outranks the row.

Find:

```ts
    news: bool(p.news, bool((partial.pinsGear as { news?: unknown } | undefined)?.news, d.news)),
```

Replace with:

```ts
    news: bool((partial.pinsGear as { news?: unknown } | undefined)?.news, bool(p.news, d.news)),
```

**Mutant F8**, `frontend/src/store/overlaySettings.ts`: the master ships off.

Find:

```ts
  news: true,
  defaultsRev: OVERLAY_DEFAULTS_REV,
```

Replace with:

```ts
  news: false,
  defaultsRev: OVERLAY_DEFAULTS_REV,
```

**Mutant F9**, `frontend/src/features/chart/engine/types.ts`: the pre-store flag ships off.

Find:

```ts
lqm: false, vol: true, news: true };
```

Replace with:

```ts
lqm: false, vol: true, news: false };
```

**Mutant F10**, `frontend/src/features/chart/useOverlayData.ts`: the engine flag follows the wrong master.

Find:

```ts
      news: settings.news,
```

Replace with:

```ts
      news: settings.pins,
```

**Mutant F11**, `frontend/src/features/chart/OverlayPopover.tsx`: the News row grows a gear.

Find:

```tsx
  { key: 'news', label: 'News', title: 'NEWS' },
```

Replace with:

```tsx
  { key: 'news', gear: 'pinsGear', label: 'News', title: 'NEWS' },
```

| Mutant | Test file | Ends with | Tests that must fail |
|---|---|---|---|
| F1 | `src/features/chart/overlays/draw.test.ts` | `2 failed \| 146 passed (148)` | `honours its own switch and the view cull, and ignores the pins master`; `draws the tablet whole and no capsule when the pins master is off` |
| F2 | `src/features/chart/overlays/draw.test.ts` | `2 failed \| 146 passed (148)` | `honours its own switch and the view cull, and ignores the pins master`; `pushes NOTHING when the news master is off` |
| F3 | `src/features/chart/overlays/draw.test.ts` | `1 failed \| 147 passed (148)` | `draws the tablet whole and no capsule when the pins master is off` |
| F4 | `src/features/chart/overlays/draw.test.ts` | `1 failed \| 147 passed (148)` | `ov.pins=false → nothing drawn` |
| F5 | `src/store/overlaySettings.test.ts` | `1 failed \| 40 passed (41)` | `delivers the news master to the version-4 blob a browser holds today` |
| F6 | `src/store/overlaySettings.test.ts` | `1 failed \| 40 passed (41)` | `carries a stored pinsGear.news of false over as the opt-out` |
| F7 | `src/store/overlaySettings.test.ts` | `1 failed \| 40 passed (41)` | `lets a stored top-level news win over the old gear key` |
| F8 | `src/store/overlaySettings.test.ts` | `4 failed \| 37 passed (41)` | `defaults the news master ON, in the store and in the pre-store flags`; `defaultOverlayFlags mirrors OVERLAY_DEFAULTS for every master toggle`; `fills news with TRUE on a blob that predates the row, without re-basing`; `delivers the news master to the version-4 blob a browser holds today` |
| F9 | `src/store/overlaySettings.test.ts` | `2 failed \| 39 passed (41)` | `defaults the news master ON, in the store and in the pre-store flags`; `defaultOverlayFlags mirrors OVERLAY_DEFAULTS for every master toggle` |
| F10 | `src/features/chart/useOverlayData.hydrate.test.tsx` | `1 failed \| 54 passed (55)` | `carries the stored news master through to the engine flags` |
| F11 | `src/features/chart/OverlayPopover.test.tsx` | `1 failed \| 23 passed (24)` | `the News row starts on, has no gear, and writes its own field` |

The "Ends with" counts are read off one run of the four P4 test files per mutant (N35), counted
per file. Two mutants reach further than their row, and that is expected: F8 also fails
`the News row starts on, has no gear, and writes its own field` in the popover file, and F9 also
fails 47 tests in `draw.test.ts`, whose helper builds its flags from `defaultOverlayFlags()`.

-> verify: every row's tests fail under its mutant, and after the last revert
`git status --short frontend/src` prints nothing.

#### 4.4 (caller) the frontend gates

From `frontend/`: `npx tsc -b` exits 0, `npx vitest run` passes, and
`npm run check:no-legacy-client` passes. Never a bare `npm run build` on this tree. The page
reaches traders only through `scripts/deploy.ps1`, which builds into `frontend/dist.next` and
swaps.

### P5, Medium releases on the chart (gated)

**Runs only after the operator rules for NM-19 to NM-21.** P5 has a backend half (5.1 to 5.3) and
a frontend half (5.4 to 5.7). The backend half goes first: a page
that knows the lesser mark draws nothing new until the server sends a level. The backend steps
apply to the tree with or without P1 to P3.

Baselines on the unchanged tree at `6733c62d`: `tests/test_news_store_readers.py` 16 passed,
`tests/test_news_store.py` 24, `tests/test_economic_calendar.py` 78,
`tests/test_wp10_fix_c_esnq.py` 17, `tests/websocket/test_news_state.py` 16,
`tests/test_scheduler.py` 15.

#### 5.1 (red) the tests say a Medium USD release is stored for the chart only

One new test file and one edit to each of two existing test files. No source file.

**New file 5.1**, `tests/test_calendar_chart_medium.py`.

```python
"""Medium USD releases are stored for the chart and reach no calendar surface (S41)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

from freezegun import freeze_time

from booksmart.news.calendar import EconomicCalendar
from booksmart.news.store import (
    KIND_ECON_EVENT,
    NewsStoreReader,
    fetch_econ_events_between,
    upsert_news_item,
)

DAY = "2026-10-06"
MIDNIGHT = datetime(2026, 10, 6, tzinfo=timezone.utc)
HIGH = "JOLTS Job Openings"
MEDIUM = "Trade Balance"


def _release(name: str, hhmm: str, *, impact: int, country: str = "USD") -> dict:
    return {
        "event_date": DAY,
        "event_time": hhmm,
        "event_name": name,
        "country": country,
        "impact": impact,
        "forecast": "1.0",
        "previous": "0.9",
        "actual": None,
        "url": "https://www.forexfactory.com/calendar/" + name.lower().replace(" ", "-"),
    }


FEED = [
    _release(MEDIUM, "12:30", impact=2),
    _release(HIGH, "14:00", impact=3),
    _release("Factory Orders m/m", "06:00", impact=2, country="EUR"),
    _release("Economic Optimism", "14:10", impact=1),
]
HIGH_URL = FEED[1]["url"]


async def _refreshed() -> EconomicCalendar:
    """A calendar that has read FEED. Not a broadcaster, so no check is scheduled."""
    cal = EconomicCalendar(news_broadcast=False)
    feed = AsyncMock(return_value=[dict(ev) for ev in FEED])
    with patch.object(cal, "_fetch_ff_xml", feed):
        await cal.daily_refresh()
    return cal


async def _wire() -> list[dict]:
    """The chart's rows for DAY, as the news snapshot reads them."""
    return await fetch_econ_events_between(MIDNIGHT, MIDNIGHT + timedelta(days=1))


async def _row(name: str, hhmm: str, impact: str | None) -> None:
    hour, minute = (int(part) for part in hhmm.split(":"))
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key=f"{DAY}|{hhmm}|USD|{name.lower()}",
        title=name,
        source="forexfactory_xml",
        event_time=MIDNIGHT.replace(hour=hour, minute=minute),
        country="USD",
        impact=impact,
    )


async def test_the_wire_row_carries_the_level_as_an_integer(bd_session):
    await _row(HIGH, "14:00", "3")
    await _row(MEDIUM, "12:30", "2")

    levels = {r["name"]: r.get("impact") for r in await _wire()}

    assert levels == {HIGH: 3, MEDIUM: 2}, (
        f"the chart reads each release's level off its wire row, as an integer; got {levels}"
    )


async def test_a_row_with_no_level_stays_on_the_wire_with_none(bd_session):
    await _row(HIGH, "14:00", None)

    rows = [(r["name"], r.get("impact", "no impact key")) for r in await _wire()]

    assert rows == [(HIGH, None)], (
        f"a row stored with no level must reach the chart with impact None; got {rows}"
    )


async def test_the_store_reader_leaves_a_medium_release_out_of_upcoming(bd_session):
    await _row(MEDIUM, "12:30", "2")
    await _row(HIGH, "14:00", "3")

    with freeze_time("2026-10-06 11:00:00"):
        got = [ev["event_name"] for ev in await NewsStoreReader().get_upcoming(hours=4)]

    assert got == [HIGH], (
        f"get_upcoming feeds the CAUTION line, which admits High releases only (S41); got {got}"
    )


async def test_the_store_reader_leaves_a_medium_release_out_of_today(bd_session):
    await _row(MEDIUM, "12:30", "2")
    await _row(HIGH, "14:00", "3")

    with freeze_time("2026-10-06 11:00:00"):
        got = [ev["event_name"] for ev in await NewsStoreReader().get_today()]

    assert got == [HIGH], (
        f"get_today feeds the brief context, which admits High releases only (S41); got {got}"
    )


async def test_a_refresh_stores_a_medium_usd_release_beside_the_high_one(bd_session):
    with freeze_time("2026-10-06 05:00:00"):
        await _refreshed()

    levels = {r["name"]: r.get("impact") for r in await _wire()}

    assert levels == {HIGH: 3, MEDIUM: 2}, (
        "a refresh stores High releases and Medium USD releases, and neither a Medium release "
        f"of another currency nor a Low one; the chart's rows were {levels}"
    )


async def test_a_medium_release_reaches_no_calendar_surface(bd_session):
    with freeze_time("2026-10-06 11:00:00"):
        cal = await _refreshed()
        upcoming = [ev["event_name"] for ev in await cal.get_upcoming(hours=4)]
        today = [ev["event_name"] for ev in await cal.get_today()]

    assert upcoming == [HIGH], f"get_upcoming admits High releases only (S41); got {upcoming}"
    assert today == [HIGH], f"get_today admits High releases only (S41); got {today}"


async def test_a_sweep_checks_and_posts_the_high_release_only(bd_session):
    posted = AsyncMock()
    page = AsyncMock(return_value={"actual": "1.1", "forecast": "1.0", "previous": "0.9"})
    with freeze_time("2026-10-06 15:00:00"):
        cal = await _refreshed()
        cal.set_actual_available_callback(posted)
        with patch.object(cal, "_scrape_event_page", page):
            await cal.sweep_actuals_for_day(DAY)

    requested = [call.args[0] for call in page.await_args_list]
    names = [call.args[0]["event_name"] for call in posted.await_args_list]
    assert requested == [HIGH_URL], (
        f"a sweep requests a page for High releases only (S41); it requested {requested}"
    )
    assert names == [HIGH], f"only a High release's actual is posted (S41); posted {names}"
```

**Edit 5.1-a**, `tests/test_news_store_readers.py`: the wire-shape test names the new field.

Find:

```python
        "forecast": "0.1%",
        "previous": "0.2%",
    }
```

Replace with:

```python
        "forecast": "0.1%",
        "previous": "0.2%",
        "impact": 3,
    }
```

**Edit 5.1-b**, `tests/test_news_store.py` (arrange only): the stored row carries the level every real row carries. The test passes before and after this edit; without it the reader's new filter would leave the row out.

Find:

```python
        country=ev["country"],
        payload=ev,
```

Replace with:

```python
        country=ev["country"],
        impact="3",
        payload=ev,
```

-> verify, each from the repo root with `$env:PYTHONPATH="src"`:

| Command | Ends with | Why |
|---|---|---|
| `python -m pytest tests/test_calendar_chart_medium.py -q` | `5 failed, 2 passed` | The five tests of the wire level, the two store readers and the refresh fail on their own assert. `test_a_medium_release_reaches_no_calendar_surface` and `test_a_sweep_checks_and_posts_the_high_release_only` pass: they are controls and are green before and after the change. |
| `python -m pytest tests/test_news_store_readers.py -q` | `1 failed, 15 passed` | `test_econ_payload_shape_is_exactly_the_wire_fields` fails: the row has no `impact`. |
| `python -m pytest tests/test_news_store.py -q` | `24 passed` | The arrange edit changes no result. |

Commit the three test files with this message:

```text
test(news): pin medium releases as chart only

A Medium USD release is stored for the chart with its level on the
wire row, and no calendar reader returns it. Six tests fail until
the refresh and the store follow.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 5.2 (green) a refresh stores the Medium USD releases, and only the chart reads them

Three edits to `src/booksmart/news/calendar.py` and six to `src/booksmart/news/store.py`. No test
file.

**Edit 5.2-a**, `src/booksmart/news/calendar.py`: the class constant, under `COUNTRIES`.

Find:

```python
    COUNTRIES = {"USD", "EUR", "GBP", "JPY"}
```

Replace with:

```python
    COUNTRIES = {"USD", "EUR", "GBP", "JPY"}
    # Medium releases stored for the chart only. They never enter ``_events``, so
    # the CAUTION line, the briefs, Telegram and the actual checks stay High (S41).
    CHART_MEDIUM_COUNTRIES = {"USD"}
```

**Edit 5.2-b**, `src/booksmart/news/calendar.py`, the loop in `daily_refresh`.

Find:

```python
            for ev in events:
                if ev.get("impact", 0) >= 3 and ev.get("country", "") in self.COUNTRIES:
                    self._events.append(ev)
```

Replace with:

```python
            chart_only: list[dict] = []
            for ev in events:
                if ev.get("impact", 0) >= 3 and ev.get("country", "") in self.COUNTRIES:
                    self._events.append(ev)
                elif (
                    ev.get("impact", 0) == 2
                    and ev.get("country", "") in self.CHART_MEDIUM_COUNTRIES
                ):
                    chart_only.append(ev)
```

**Edit 5.2-c**, `src/booksmart/news/calendar.py`, the persist at the end of `daily_refresh`.

Find:

```python
            await self._persist_events(list(self._events))
```

Replace with:

```python
            await self._persist_events([*self._events, *chart_only])
```

**Edit 5.2-d**, `src/booksmart/news/store.py`, the last two lines of the note above `KIND_ECON_EVENT`. The first line of that note holds a long dash; don't touch it.

Find:

```python
# label for ``headline``. Nothing filters on the column today; anything that
# starts to must normalise per kind rather than assume one scale.
```

Replace with:

```python
# label for ``headline``. The calendar readers below filter on it, always beside
# ``kind == KIND_ECON_EVENT``; a filter across kinds must normalise per kind.
```

**Edit 5.2-e**, `src/booksmart/news/store.py`, the row shape in `fetch_econ_events_between`.

Find:

```python
            "previous": r.previous,
```

Replace with:

```python
            "previous": r.previous,
            "impact": int(r.impact) if (r.impact or "").isdigit() else None,
```

**Edit 5.2-f**, `src/booksmart/news/store.py`, the docstring of `NewsStoreReader.get_upcoming`.

Find:

```python
        """Econ events within the next ``hours`` hours, calendar-shaped."""
```

Replace with:

```python
        """High-impact econ events within the next ``hours`` hours, calendar-shaped."""
```

**Edit 5.2-g**, `src/booksmart/news/store.py`, the query in `NewsStoreReader.get_upcoming`.

Find:

```python
                            NewsItemModel.event_time <= cutoff,
```

Replace with:

```python
                            NewsItemModel.event_time <= cutoff,
                            NewsItemModel.impact == "3",
```

**Edit 5.2-h**, `src/booksmart/news/store.py`, the docstring of `NewsStoreReader.get_today`.

Find:

```python
        """All econ events whose UTC date is today, calendar-shaped."""
```

Replace with:

```python
        """High-impact econ events whose UTC date is today, calendar-shaped."""
```

**Edit 5.2-i**, `src/booksmart/news/store.py`, the query in `NewsStoreReader.get_today`.

Find:

```python
                            NewsItemModel.event_time <= end,
```

Replace with:

```python
                            NewsItemModel.event_time <= end,
                            NewsItemModel.impact == "3",
```

-> verify, each from the repo root with `$env:PYTHONPATH="src"`:

| Command | Ends with |
|---|---|
| `python -m pytest tests/test_calendar_chart_medium.py -q` | `7 passed` |
| `python -m pytest tests/test_news_store_readers.py -q` | `16 passed` |
| `python -m pytest tests/test_news_store.py -q` | `24 passed` |
| `python -m pytest tests/test_economic_calendar.py -q` | `79 passed` where P2 is in, `78 passed` where it isn't |
| `python -m pytest tests/test_wp10_fix_c_esnq.py -q` | `17 passed` |
| `python -m pytest tests/websocket/test_news_state.py -q` | `16 passed` |
| `python -m ruff check --no-cache src/booksmart/news tests/test_calendar_chart_medium.py` | `All checks passed!` |

Commit the two source files with this message:

```text
feat(news): store medium usd releases for the chart

A refresh stores each Medium USD release beside the High ones, and
the chart's wire row carries the level. A Medium release stays out
of the calendar's own list, so the CAUTION line, the briefs,
Telegram and the actual checks see High releases only (S41).

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 5.3 (mutation) nine mutants of the store and the refresh

After the 5.2 commit. Each mutant is one edit to one source file. Run
`python -m pytest tests/test_calendar_chart_medium.py -q`, check the named tests fail, then revert
with `git checkout -- <file>`.

**Mutant B1**, `src/booksmart/news/calendar.py`: a Medium release enters the calendar's own list.

Find:

```python
                    chart_only.append(ev)
```

Replace with:

```python
                    self._events.append(ev)
```

**Mutant B2**, `src/booksmart/news/calendar.py`: Medium releases of every watched currency are stored.

Find:

```python
                    and ev.get("country", "") in self.CHART_MEDIUM_COUNTRIES
```

Replace with:

```python
                    and ev.get("country", "") in self.COUNTRIES
```

**Mutant B3**, `src/booksmart/news/calendar.py`: Low releases are stored too.

Find:

```python
                    ev.get("impact", 0) == 2
```

Replace with:

```python
                    ev.get("impact", 0) >= 1
```

**Mutant B4**, `src/booksmart/news/calendar.py`: the Medium releases are never written.

Find:

```python
            await self._persist_events([*self._events, *chart_only])
```

Replace with:

```python
            await self._persist_events(list(self._events))
```

**Mutant B5**, `src/booksmart/news/store.py`: `get_upcoming` reads every level.

Find:

```python
                            NewsItemModel.event_time <= cutoff,
                            NewsItemModel.impact == "3",
```

Replace with:

```python
                            NewsItemModel.event_time <= cutoff,
```

**Mutant B6**, `src/booksmart/news/store.py`: `get_today` reads every level.

Find:

```python
                            NewsItemModel.event_time <= end,
                            NewsItemModel.impact == "3",
```

Replace with:

```python
                            NewsItemModel.event_time <= end,
```

**Mutant B7**, `src/booksmart/news/store.py`: a row with no level breaks the chart's read.

Find:

```python
            "impact": int(r.impact) if (r.impact or "").isdigit() else None,
```

Replace with:

```python
            "impact": int(r.impact),
```

**Mutant B8**, `src/booksmart/news/store.py`: the level goes out as the stored string.

Find:

```python
            "impact": int(r.impact) if (r.impact or "").isdigit() else None,
```

Replace with:

```python
            "impact": r.impact,
```

**Mutant B9**, `src/booksmart/news/store.py`: the chart's reader drops Medium releases.

Find:

```python
                        NewsItemModel.event_time < end,
```

Replace with:

```python
                        NewsItemModel.event_time < end,
                        NewsItemModel.impact == "3",
```

| Mutant | Ends with | Tests that must fail |
|---|---|---|
| B1 | `2 failed, 5 passed` | `test_a_medium_release_reaches_no_calendar_surface`; `test_a_sweep_checks_and_posts_the_high_release_only` |
| B2 | `1 failed, 6 passed` | `test_a_refresh_stores_a_medium_usd_release_beside_the_high_one` |
| B3 | `1 failed, 6 passed` | `test_a_refresh_stores_a_medium_usd_release_beside_the_high_one` |
| B4 | `1 failed, 6 passed` | `test_a_refresh_stores_a_medium_usd_release_beside_the_high_one` |
| B5 | `1 failed, 6 passed` | `test_the_store_reader_leaves_a_medium_release_out_of_upcoming` |
| B6 | `1 failed, 6 passed` | `test_the_store_reader_leaves_a_medium_release_out_of_today` |
| B7 | `1 failed, 6 passed` | `test_a_row_with_no_level_stays_on_the_wire_with_none` |
| B8 | `2 failed, 5 passed` | `test_the_wire_row_carries_the_level_as_an_integer`; `test_a_refresh_stores_a_medium_usd_release_beside_the_high_one` |
| B9 | `3 failed, 4 passed` | `test_the_wire_row_carries_the_level_as_an_integer`; `test_a_row_with_no_level_stays_on_the_wire_with_none`; `test_a_refresh_stores_a_medium_usd_release_beside_the_high_one` |

The counts are read off one run per mutant, on the bare tree and again on the tree after P2, P3
and P1, with the same result (N36). B8 also fails
`test_econ_payload_shape_is_exactly_the_wire_fields` in `tests/test_news_store_readers.py`; no
other mutant moves that file.

-> verify: every row's tests fail under its mutant, and after the last revert
`git status --short src/booksmart/news` prints nothing.

#### 5.4 (red) the tests say a Medium release draws a lesser mark

The counts in 5.4 to 5.6 are measured, on the bare tree and on the tree after P4 (N37).

Every command in 5.4 to 5.6 runs from `frontend/`, as `npx vitest run <file>`. The steps apply
to the tree with or without P4, and where a count differs the table gives both.

Baselines on the unchanged tree at `6733c62d`: `src/features/chart/useOverlayData.test.ts`
23 passed, `src/features/chart/markerCardContent.test.ts` 90,
`src/features/chart/overlays/draw.test.ts` 147 (148 after P4),
`src/features/chart/useMarkerInfo.test.tsx` 23,
`src/features/chart/engine/ChartEngine.test.ts` 153,
`src/features/chart/useOverlayData.hydrate.test.tsx` 54 (55 after P4).

Three test files, seven edits. No source file. Like 4.1, this commit doesn't pass a type check,
by design: it names `medium` on a type that doesn't carry it yet. Don't run `npx tsc -b`.

Three of the blocks below hold a character that isn't ASCII: the middle dot in `'USD · Medium'`
and the multiplication sign in `'×2'`. Copy them from this file. Don't retype them.

**Edit 5.4-a1**, `frontend/src/features/chart/useOverlayData.test.ts`: the wire level becomes the mark, at the end of the `applyNewsState` block.

Find:

```ts
      forecast: null,
      previous: null,
    });
  });
});
```

Replace with:

```ts
      forecast: null,
      previous: null,
    });
  });

  it('marks a Medium row for the lesser mark, and no other row', () => {
    // The mark is what draws a release smaller and keeps its card from calling a print
    // due. A row with no level comes from an older server and stays a High tablet.
    const data = createOverlayData();
    applyNewsState(data, {
      events: [
        { ...econ, key: 'medium', impact: 2 },
        { ...econ, key: 'high', impact: 3 },
        { ...econ, key: 'no level' },
        { ...econ, key: 'null level', impact: null },
      ],
      headlines: [headline],
    });

    expect(data.news.map((n) => [n.key, n.medium === true])).toEqual([
      ['medium', true],
      ['high', false],
      ['no level', false],
      ['null level', false],
      [headline.key, false],
    ]);
  });
});
```

**Edit 5.4-b1**, `frontend/src/features/chart/markerCardContent.test.ts`: the card names the level and shows no print state.

Find:

```ts
  it('says neither once the actual has landed', () => {
    at(TS + GRACE_S * 10);
    const r = text(card(econ()));
    expect(r).not.toContain('awaiting print');
    expect(r).not.toContain('no print recorded');
  });
```

Replace with:

```ts
  it('says neither once the actual has landed', () => {
    at(TS + GRACE_S * 10);
    const r = text(card(econ()));
    expect(r).not.toContain('awaiting print');
    expect(r).not.toContain('no print recorded');
  });

  it('names a Medium release as Medium, and keeps its forecast row', () => {
    at(TS + 1);
    const r = text(card(econ({ medium: true, actual: null })));
    expect(r[0]).toBe('USD · Medium');
    expect(r[1]).toBe('Fc 0.1% · Prev 0.1%');
  });

  it('never calls a Medium print due or missing, because nothing checks for one', () => {
    // No sweep looks for a Medium release's actual (S41), so either sentence would
    // describe a check that does not run.
    at(TS + 1);
    expect(text(card(econ({ medium: true, actual: null })))).not.toContain('awaiting print');
    at(TS + GRACE_S + 1);
    expect(text(card(econ({ medium: true, actual: null })))).not.toContain('no print recorded');
  });
```

**Edit 5.4-c1**, `frontend/src/features/chart/overlays/draw.test.ts`: the canvas spy keeps every `lineTo`.

Find:

```ts
  const textAt: { x: number; y: number }[] = [];
  const moves: { x: number; y: number }[] = [];
```

Replace with:

```ts
  const textAt: { x: number; y: number }[] = [];
  const moves: { x: number; y: number }[] = [];
  // Every lineTo, which is the only place a path's far edge survives: `moves` holds
  // where a path starts, and a stroke keeps only its last segment.
  const lineTos: { x: number; y: number }[] = [];
```

**Edit 5.4-c2**, `frontend/src/features/chart/overlays/draw.test.ts`: the spy's `lineTo`.

Find:

```ts
    lineTo(x: number, y: number) {
      to = { x, y };
    },
```

Replace with:

```ts
    lineTo(x: number, y: number) {
      lineTos.push({ x, y });
      to = { x, y };
    },
```

**Edit 5.4-c3**, `frontend/src/features/chart/overlays/draw.test.ts`: the spy returns the list.

Find:

```ts
    textAt,
    moves,
    fillAlphas,
```

Replace with:

```ts
    textAt,
    moves,
    lineTos,
    fillAlphas,
```

**Edit 5.4-c4**, `frontend/src/features/chart/overlays/draw.test.ts`: the lesser mark, after the count badge test.

Find:

```ts
      expect(i).toBeGreaterThanOrEqual(0);
      expect(badge.textAt[i].x).toBeGreaterThan(10 + 11 / 2);
    });
```

Replace with:

```ts
      expect(i).toBeGreaterThanOrEqual(0);
      expect(badge.textAt[i].x).toBeGreaterThan(10 + 11 / 2);
    });

    /**
     * A Medium release, stored for the chart only. Nothing checks it for a print, so the
     * mark is smaller and hollow, carries no glyph, and has no root until it is hovered.
     */
    describe('a Medium release draws the lesser mark', () => {
      const LESSER_TOP = 380;
      const medium = (over: Partial<NewsPinLive> = {}): NewsPinLive =>
        econ({ key: 'M', name: 'Trade Balance', medium: true, ...over });

      it('is 11 by 8 and ends on the edge a tablet ends on', () => {
        // Top at 380 and the right edge running down to 386, two short of the bottom at
        // 388 for the corner. A tablet starts at 373 and runs down to the same 386.
        const s = drawNews([medium()]);
        expect(corners(s)).toHaveLength(4);
        expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: LESSER_TOP });
        expect(s.lineTos).toContainEqual({ x: 10 + 11 / 2, y: 388 - 2 });
        expect(drawNews([econ()]).lineTos).toContainEqual({ x: 10 + 11 / 2, y: 388 - 2 });
      });

      it('is hollow at full opacity whatever its age, and carries no glyph', () => {
        // Past the grace a High release with no print dims. This one was never due.
        at(200 + GRACE_S + 1);
        const s = drawNews([medium()]);
        expect(s.fillStyles).toEqual(['rgba(#999999,0.25)']);
        expect(s.fillAlphas).toEqual([1]);
        expect(s.texts).toEqual([]);
      });

      it('has no root at rest, and raises the full rule when hovered', () => {
        expect(tether(drawNews([medium()]))).toHaveLength(0);
        setHoveredMark('M');
        const t = tether(drawNews([medium()]));
        expect(t).toHaveLength(1);
        expect(t[0].from).toEqual({ x: 10, y: LESSER_TOP - 1 });
        expect(t[0].to).toEqual({ x: 10, y: 18 }); // padT: the top of the plot
      });

      it('badges a bar of two with the count and nothing else', () => {
        const s = drawNews([medium(), medium({ ts: 250, key: 'M2' })]);
        expect(corners(s)).toHaveLength(4);
        expect(s.texts).toEqual(['×2']);
      });

      it('stays hoverable, at the centre every band mark shares', () => {
        const hits: MarkHit[] = [];
        drawNews([medium()], {}, { pins: true }, { pushHit: (h: MarkHit) => hits.push(h) });
        expect(hits.map((h) => [h.kind, h.x, h.y])).toEqual([['news', 10, 381.5]]);
      });

      it('gives the bar to a High release that shares it, whichever is earlier', () => {
        // The mark renders the lead, so a Medium lead would shrink a High release's tablet.
        for (const pair of [
          [medium({ ts: 200 }), econ({ ts: 250 })],
          [econ({ ts: 250 }), medium({ ts: 200 })],
        ]) {
          const s = drawNews(pair);
          expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP });
          expect(s.texts[0]).toBe('$');
        }
      });

      it('gives the bar to a headline that shares it', () => {
        const s = drawNews([medium({ ts: 200 }), headline({ ts: 250 })]);
        expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP });
        expect(s.texts[0]).toBe('!');
      });
    });
```

**Edit 5.4-c5**, `frontend/src/features/chart/overlays/draw.test.ts`: a covered lesser mark, inside the block for a tablet the capsule covers.

Find:

```ts
        if (h.kind !== 'bias') throw new Error(`expected bias, got ${h.kind}`);
        expect(h.under?.map((o) => o.key)).toEqual(['A', 'B']);
      });
```

Replace with:

```ts
        if (h.kind !== 'bias') throw new Error(`expected bias, got ${h.kind}`);
        expect(h.under?.map((o) => o.key)).toEqual(['A', 'B']);
      });

      it('draws nothing of a Medium release the capsule covers, and still hands it over', () => {
        // The lesser mark sits inside the capsule's own rows, so there is no lip to keep.
        // The release stays legible on the capsule's card.
        const { s, hits } = both([econ({ key: 'M', medium: true })]);
        expect(corners(s)).toHaveLength(0);
        expect(hits).toHaveLength(1);
        const h = hits[0];
        if (h.kind !== 'bias') throw new Error(`expected bias, got ${h.kind}`);
        expect(h.under?.map((o) => o.key)).toEqual(['M']);
      });
```

-> verify, each from `frontend/`:

| Command | Ends with |
|---|---|
| `npx vitest run src/features/chart/useOverlayData.test.ts` | `1 failed \| 23 passed (24)` |
| `npx vitest run src/features/chart/markerCardContent.test.ts` | `2 failed \| 90 passed (92)` |
| `npx vitest run src/features/chart/overlays/draw.test.ts` | `6 failed \| 149 passed (155)`, or `6 failed \| 150 passed (156)` after P4 |

The nine failures, and why each fails on the unchanged source:

- Wire: `marks a Medium row for the lesser mark, and no other row` reads `medium` as absent on
  the row whose level is 2, because `applyNewsState` doesn't read the level.
- Card: `names a Medium release as Medium` reads `USD · High`, and
  `never calls a Medium print due or missing` finds `awaiting print`.
- Draw: `is 11 by 8` finds the path starting at 373. `is hollow at full opacity` gets alpha 0.35
  and a `$`. `has no root at rest` finds one dotted stroke. `badges a bar of two` gets a `$`
  beside the count. `gives the bar to a headline` gets `$` first, because a Medium release is an
  economic row and those lead. `draws nothing of a Medium release the capsule covers` counts 4
  corners, the lip.

Two of the new draw tests pass before and after, and are there for the mutants of 5.6:
`stays hoverable` and `gives the bar to a High release that shares it`.

Commit the three test files, and nothing else, with this message:

```text
test(chart): pin the lesser mark for a medium release

A Medium release draws a short hollow mark with no glyph and no
root, ranks behind a High release and a headline on a shared bar,
and its card names the level and never calls a print due. The
canvas spy keeps every lineTo so the mark's far edge is visible.
Red until the wire field and the draw pass follow.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 5.5 (green) the level reaches the page, and a Medium release draws small

Five source files. No test file.

**Edit 5.5-a1**, `frontend/src/features/chart/overlays/data.ts`: the type's own description stops saying High only.

Find:

```ts
 * One news release on the time axis: a high-impact economic event or a breaking
 * headline. Like a bias mark it is drawn at a time and never at a price, because
```

Replace with:

```ts
 * One news release on the time axis: an economic event or a breaking headline.
 * Like a bias mark it is drawn at a time and never at a price, because
```

**Edit 5.5-a2**, `frontend/src/features/chart/overlays/data.ts`: the field.

Find:

```ts
  forecast: string | null;
  previous: string | null;
}

/** Every news release that lands on ONE bar, lead first (see `newsGroups`). */
```

Replace with:

```ts
  forecast: string | null;
  previous: string | null;
  /** Set for a Medium release only. The chart draws it as the lesser mark and nothing
   *  else reads it (S41). Absent means High, so a row from an older server is a tablet. */
  medium?: true;
}

/** Every news release that lands on ONE bar, lead first (see `newsGroups`). */
```

**Edit 5.5-b1**, `frontend/src/features/chart/useOverlayData.ts`: `applyNewsState` reads the level.

Find:

```ts
        previous: filled(raw.previous),
      });
```

Replace with:

```ts
        previous: filled(raw.previous),
        // Only a Medium row is marked, so a row with no level stays a High tablet.
        ...(raw.impact === 2 ? { medium: true as const } : {}),
      });
```

**Edit 5.5-c1**, `frontend/src/features/chart/overlays/pins.ts`: the lesser mark's height.

Find:

```ts
export const NEWS_W = 11;
export const NEWS_H = 15;
```

Replace with:

```ts
export const NEWS_W = 11;
export const NEWS_H = 15;
/** The lesser mark's height, for a Medium release: about half a tablet and bottom-aligned
 *  with it, so it stays inside the capsule's rows and never rises into the plot. */
const NEWS_H_LESSER = 8;
```

**Edit 5.5-c2**, `frontend/src/features/chart/overlays/pins.ts`: the fourth state.

Find:

```ts
export type NewsState = 'scheduled' | 'released' | 'noprint';
```

Replace with:

```ts
export type NewsState = 'scheduled' | 'released' | 'noprint' | 'unwatched';
```

**Edit 5.5-c3**, `frontend/src/features/chart/overlays/pins.ts`: the summary line above `newsStateAt`.

Find:

```ts
 * What a tablet says about its lead: due, printed, or never seen.
```

Replace with:

```ts
 * What a mark says about its lead: due, printed, never seen, or not watched.
```

**Edit 5.5-c4**, `frontend/src/features/chart/overlays/pins.ts`: `newsStateAt` answers for a Medium release first.

Find:

```ts
export function newsStateAt(p: NewsPinLive, nowS: number): NewsState {
  // A headline IS its own print; there is nothing outstanding for it to age out of.
```

Replace with:

```ts
export function newsStateAt(p: NewsPinLive, nowS: number): NewsState {
  // Nothing checks a Medium release for its print (S41), so it is never due or missing.
  if (p.medium === true) return 'unwatched';
  // A headline IS its own print; there is nothing outstanding for it to age out of.
```

**Edit 5.5-c5**, `frontend/src/features/chart/overlays/pins.ts`: `tabletPath` takes a height.

Find:

```ts
function tabletPath(x: CanvasRenderingContext2D, cx: number, top: number): void {
  const l = cx - NEWS_W / 2;
  const r = l + NEWS_W;
  const b = top + NEWS_H;
```

Replace with:

```ts
function tabletPath(x: CanvasRenderingContext2D, cx: number, top: number, h: number): void {
  const l = cx - NEWS_W / 2;
  const r = l + NEWS_W;
  const b = top + h;
```

**Edit 5.5-c6**, `frontend/src/features/chart/overlays/pins.ts`: where the mark sits, in `drawNewsPins`.

Find:

```ts
    const hidden = covered.has(group);
    const top = H - padB + BIAS_ROW.offset - (hidden ? NEWS_LIP : NEWS_RISE);
```

Replace with:

```ts
    const hidden = covered.has(group);
    // Medium sorts last (`newsKindRank`), so a Medium lead means a bar of Medium only.
    const lesser = p.medium === true;
    // Bottom-aligned and 8px tall, it has no lip above a capsule: covered, it draws nothing.
    if (lesser && hidden) continue;
    const h = lesser ? NEWS_H_LESSER : NEWS_H;
    const top = lesser
      ? H - padB + BIAS_ROW.offset + BIAS_H - h
      : H - padB + BIAS_ROW.offset - (hidden ? NEWS_LIP : NEWS_RISE);
```

**Edit 5.5-c7**, `frontend/src/features/chart/overlays/pins.ts`: the root, in `drawNewsPins`.

Find:

```ts
    if (!hidden) {
      x.save();
      x.setLineDash(BIAS_DASH);
```

Replace with:

```ts
    // The lesser mark has no root at rest. The hover rule is an affordance and stays.
    if (!hidden && (!lesser || isHovered)) {
      x.save();
      x.setLineDash(BIAS_DASH);
```

**Edit 5.5-c8**, `frontend/src/features/chart/overlays/pins.ts`: the path call, in `drawNewsPins`.

Find:

```ts
    tabletPath(x, X, top);
```

Replace with:

```ts
    tabletPath(x, X, top, h);
```

**Edit 5.5-c9**, `frontend/src/features/chart/overlays/pins.ts`: no glyph on the lesser mark.

Find:

```ts
      const glyph = newsGlyph(p);
```

Replace with:

```ts
      const glyph = lesser ? null : newsGlyph(p);
```

**Edit 5.5-c10**, `frontend/src/features/chart/overlays/pins.ts`: the lead order.

Find:

```ts
function newsKindRank(p: NewsPinLive): number {
  return p.kind === 'econ' ? 0 : 1;
}
```

Replace with:

```ts
/** High release, then headline, then Medium, so a Medium lead means a bar of Medium only. */
function newsKindRank(p: NewsPinLive): number {
  if (p.kind === 'headline') return 1;
  return p.medium === true ? 2 : 0;
}
```

**Edit 5.5-d1**, `frontend/src/features/chart/markerCardContent.ts`: the card's first row names the level. The last line of each block holds a middle dot; copy it, don't retype it.

Find:

```ts
        // Every event on this feed is high impact by construction (the scrape filters on
        // it), so the row says so once and the currency is what varies.
        rows.push([{ text: [m.country, 'High'].filter((s) => s !== null).join(' · ') }]);
```

Replace with:

```ts
        // High unless the wire row said Medium. A Medium release is stored for the chart
        // only (S41), and `newsStateAt` keeps the two print rows below off its card.
        const level = m.medium === true ? 'Medium' : 'High';
        rows.push([{ text: [m.country, level].filter((s) => s !== null).join(' · ') }]);
```

**Edit 5.5-e1**, `frontend/src/types/events.ts`: the wire row's description names the new field.

Find:

```ts
  /** `[{key, name, country, ts, actual, forecast, previous}, ...]`, ascending. */
```

Replace with:

```ts
  /** `[{key, name, country, ts, actual, forecast, previous, impact}, ...]`, ascending. */
```

-> verify, each from `frontend/`:

| Command | Ends with |
|---|---|
| `npx vitest run src/features/chart/useOverlayData.test.ts` | `24 passed (24)` |
| `npx vitest run src/features/chart/markerCardContent.test.ts` | `92 passed (92)` |
| `npx vitest run src/features/chart/overlays/draw.test.ts` | `155 passed (155)`, or `156 passed (156)` after P4 |
| `npx vitest run src/features/chart/useMarkerInfo.test.tsx` | `23 passed (23)` |
| `npx vitest run src/features/chart/engine/ChartEngine.test.ts` | `153 passed (153)` |
| `npx vitest run src/features/chart/useOverlayData.hydrate.test.tsx` | `54 passed (54)`, or `55 passed (55)` after P4 |

Commit the five source files with this message:

```text
feat(chart): draw a lesser mark for a medium release

The page reads the level off the wire and marks a Medium release.
The mark is 11 by 8, hollow, bottom-aligned with the tablet, and
has no glyph and no root until hovered. Its card says Medium and
shows no print state, since nothing checks a Medium release for
its actual.

Plan: tasks/news-marks-fix-plan-2026-10-04.md.
```

#### 5.6 (mutation) fifteen mutants of the lesser mark

After the 5.5 commit. Each mutant is one edit to one source file. Run the named test file from
`frontend/`, check the named tests fail, then revert with `git checkout -- <file>` from the repo
root.

**Mutant L1**, `frontend/src/features/chart/useOverlayData.ts`: the mark goes on the High row.

Find:

```ts
        ...(raw.impact === 2 ? { medium: true as const } : {}),
```

Replace with:

```ts
        ...(raw.impact === 3 ? { medium: true as const } : {}),
```

**Mutant L2**, `frontend/src/features/chart/useOverlayData.ts`: a row with no level is marked too.

Find:

```ts
        ...(raw.impact === 2 ? { medium: true as const } : {}),
```

Replace with:

```ts
        ...(raw.impact !== 3 ? { medium: true as const } : {}),
```

**Mutant L3**, `frontend/src/features/chart/overlays/pins.ts`: a Medium release falls through to the High states.

Find:

```ts
  // Nothing checks a Medium release for its print (S41), so it is never due or missing.
  if (p.medium === true) return 'unwatched';
```

Replace with:

```ts
  // Nothing checks a Medium release for its print (S41), so it is never due or missing.
```

**Mutant L4**, `frontend/src/features/chart/overlays/pins.ts`: the lesser mark is as tall as a tablet.

Find:

```ts
const NEWS_H_LESSER = 8;
```

Replace with:

```ts
const NEWS_H_LESSER = 15;
```

**Mutant L5**, `frontend/src/features/chart/overlays/pins.ts`: the path ignores the height it is given.

Find:

```ts
  const b = top + h;
```

Replace with:

```ts
  const b = top + NEWS_H;
```

**Mutant L6**, `frontend/src/features/chart/overlays/pins.ts`: the lesser mark hangs from the top of the capsule's rows.

Find:

```ts
      ? H - padB + BIAS_ROW.offset + BIAS_H - h
```

Replace with:

```ts
      ? H - padB + BIAS_ROW.offset
```

**Mutant L7**, `frontend/src/features/chart/overlays/pins.ts`: the lesser mark keeps a root at rest.

Find:

```ts
    if (!hidden && (!lesser || isHovered)) {
```

Replace with:

```ts
    if (!hidden) {
```

**Mutant L8**, `frontend/src/features/chart/overlays/pins.ts`: the lesser mark loses its hover rule.

Find:

```ts
    if (!hidden && (!lesser || isHovered)) {
```

Replace with:

```ts
    if (!hidden && !lesser) {
```

**Mutant L9**, `frontend/src/features/chart/overlays/pins.ts`: the lesser mark carries the currency glyph.

Find:

```ts
      const glyph = lesser ? null : newsGlyph(p);
```

Replace with:

```ts
      const glyph = newsGlyph(p);
```

**Mutant L10**, `frontend/src/features/chart/overlays/pins.ts`: a covered lesser mark still draws.

Find:

```ts
    // Bottom-aligned and 8px tall, it has no lip above a capsule: covered, it draws nothing.
    if (lesser && hidden) continue;
```

Replace with:

```ts
    // Bottom-aligned and 8px tall, it has no lip above a capsule: covered, it draws nothing.
```

**Mutant L11**, `frontend/src/features/chart/overlays/pins.ts`: a Medium release ranks with a High one.

Find:

```ts
  return p.medium === true ? 2 : 0;
```

Replace with:

```ts
  return 0;
```

**Mutant L12**, `frontend/src/features/chart/markerCardContent.ts`: the card calls every release High.

Find:

```ts
        const level = m.medium === true ? 'Medium' : 'High';
```

Replace with:

```ts
        const level = 'High';
```

**Mutant L13**, `frontend/src/features/chart/overlays/pins.ts`: the lesser mark has no badge and can't be hovered.

Find:

```ts
    if (!hidden) {
      const glyph = lesser ? null : newsGlyph(p);
```

Replace with:

```ts
    if (!hidden && !lesser) {
      const glyph = lesser ? null : newsGlyph(p);
```

**Mutant L14**, `frontend/src/features/chart/overlays/pins.ts`: the lesser mark draws solid.

Find:

```ts
    x.fillStyle = state === 'released' ? C.mid : mix(C.mid, BIAS_GROUND_ALPHA);
```

Replace with:

```ts
    x.fillStyle = state === 'released' || lesser ? C.mid : mix(C.mid, BIAS_GROUND_ALPHA);
```

**Mutant L15**, `frontend/src/features/chart/overlays/pins.ts`: a Medium release outranks a headline.

Find:

```ts
  if (p.kind === 'headline') return 1;
```

Replace with:

```ts
  if (p.kind === 'headline') return 3;
```

| Mutant | Test file | Failed | Tests that must fail |
|---|---|---|---|
| L1 | `src/features/chart/useOverlayData.test.ts` | 1 | `marks a Medium row for the lesser mark, and no other row` |
| L2 | `src/features/chart/useOverlayData.test.ts` | 3 | `marks a Medium row for the lesser mark, and no other row`; `maps an econ row and a headline row onto one list`; `reads an absent econ field as absent rather than as an empty print` |
| L3 | `src/features/chart/overlays/draw.test.ts` | 1 | `is hollow at full opacity whatever its age, and carries no glyph` |
| L4 | `src/features/chart/overlays/draw.test.ts` | 2 | `is 11 by 8 and ends on the edge a tablet ends on`; `has no root at rest, and raises the full rule when hovered` |
| L5 | `src/features/chart/overlays/draw.test.ts` | 1 | `is 11 by 8 and ends on the edge a tablet ends on` |
| L6 | `src/features/chart/overlays/draw.test.ts` | 2 | `is 11 by 8 and ends on the edge a tablet ends on`; `has no root at rest, and raises the full rule when hovered` |
| L7 | `src/features/chart/overlays/draw.test.ts` | 1 | `has no root at rest, and raises the full rule when hovered` |
| L8 | `src/features/chart/overlays/draw.test.ts` | 1 | `has no root at rest, and raises the full rule when hovered` |
| L9 | `src/features/chart/overlays/draw.test.ts` | 2 | `is hollow at full opacity whatever its age, and carries no glyph`; `badges a bar of two with the count and nothing else` |
| L10 | `src/features/chart/overlays/draw.test.ts` | 1 | `draws nothing of a Medium release the capsule covers, and still hands it over` |
| L11 | `src/features/chart/overlays/draw.test.ts` | 2 | `gives the bar to a High release that shares it, whichever is earlier`; `gives the bar to a headline that shares it` |
| L12 | `src/features/chart/markerCardContent.test.ts` | 1 | `names a Medium release as Medium, and keeps its forecast row` |
| L13 | `src/features/chart/overlays/draw.test.ts` | 2 | `badges a bar of two with the count and nothing else`; `stays hoverable, at the centre every band mark shares` |
| L14 | `src/features/chart/overlays/draw.test.ts` | 1 | `is hollow at full opacity whatever its age, and carries no glyph` |
| L15 | `src/features/chart/overlays/draw.test.ts` | 1 | `gives the bar to a headline that shares it` |

L3 also fails `never calls a Medium print due or missing, because nothing checks for one` in
`src/features/chart/markerCardContent.test.ts`, because the card reads the same function. The
table was measured on the bare tree and on the tree after P4, with the same result (N37).

-> verify: every row's tests fail under its mutant, and after the last revert
`git status --short frontend/src` prints nothing.

#### 5.7 (caller) the frontend gates

From `frontend/`: `npx tsc -b` exits 0, `npx vitest run` passes, and
`npm run check:no-legacy-client` passes. Never a bare `npm run build` on this tree. The page
reaches traders only through `scripts/deploy.ps1`, which builds into `frontend/dist.next` and
swaps. Deploy the backend half with it or before it: a page that knows the lesser mark draws
nothing new until the server sends a level.

## For the operator's eye

Three things here are the operator's. The go for P2, P3 and P1 records a decision about what the
trader receives. P4 and P5 each need a ruling before any of their steps runs. Where a table marks
an option as recommended, that option is the one the steps build, and the recommendation is the
planner's: if it is taken, the record says the operator went with a decision the planner
recommended.

### The answer to the question

Why Friday's releases didn't show on the chart. There are three causes. Which of the first two
applied depends on the "Event + signal pins" setting in the browser that was looking, which this
run can't read.

| Cause | What it did on Friday 2026-10-02 | Evidence | Fixed by |
|---|---|---|---|
| News marks draw only when "Event + signal pins" is on, and that master ships off | With the default settings no news mark draws at all | premise 1 | P4 |
| The calendar reads the feed's UTC times as New York times | The three NFP rows are stored at 16:30 UTC. With the pins on, their mark sat four hours to the right of the 12:30 release | premises 2 and 3 | P2 and P3 |
| Only a release the feed rates High is stored | A release rated Medium that week has no row, so no mark under any setting | premise 4 | P5 |

The first cause is not a defect. `tasks/news-mark-plan.md` put the News check inside the pins
gear, under a master that is off by default, so that "one flip shows news with the rest". That
was a recommendation the operator took. P4 asks whether to change it.

"The others" can't be listed by name. The feed serves the current week only, so last week's
file is gone and this run can't say which of Friday's other releases were rated Medium. One
pointer: `Unemployment Claims` is High in the February capture and Medium this week, so the feed
does move a release between levels (premise 57).

A fourth defect was found on the way, and it is P1. An actual is not sought at the release. It
is caught by whichever of four daily sweeps happens to be polling. NFP's actual was recorded at
12:31:43Z, which fits the 12:15 sweep making its fifth attempt at 12:31; that reading comes from
the code and was not checked against a log. A release at 14:00 UTC waits for the 18:15 sweep.

### What the trader sees change when the first three phases ship

| Surface | Today | After |
|---|---|---|
| CAUTION line in a signal | appears three to four hours after a release (four to five in winter) | appears in the 60 minutes before it |
| Telegram release card and weekly schedule | print a time four hours late (five in winter) | print the true time |
| Chart mark, with the pins on | four hours to the right of the release | on the release bar, from the first 60 s poll after the migration |
| The actual on the card and in Telegram | caught on the sweep grid (00:15, 06:15, 12:15, 18:15 UTC) or at the next refresh | sought from ten seconds after the release, for 20 minutes |
| Stored history | 75 releases at late times | the same 75 at their true times; none added, none removed |
| Telegram, on the day of the deploy | | no actual is posted a second time |

This changes what the trader receives, so the decision is the operator's and the go records it
(NM-22). P1 also makes the system more active: up to six requests to a release's page in the 20
minutes after it, the first ten seconds after the release. The requests a sweep makes today
before a release (five in the replay of an ordinary day, N24) stop.

How it takes effect: all three phases are image code. They reach the running system only
through `scripts/deploy.ps1`. The migration runs once, from the new image, before the recreate.
The posted-key conversion runs when the broadcaster first starts on the new image. Nothing is
under `config/` or `skills/`, and no `.env` key is written.

### Ruling 1, P4: how the news marks are switched on

| | Candidate | What a trader sees | Cost | In this plan |
|---|---|---|---|---|
| A | A "News" row of its own in the overlays menu, on by default, drawn whether or not "Event + signal pins" is on. **Recommended** | News marks on every chart from the first load of the new page, also in a browser with stored settings. Nine menu rows in place of eight. The pins gear loses its News check. A browser where News was unticked in the gear stays off | One stored-settings migration (store version 4 to 5). No stored choice is re-based | steps 4.1 to 4.4, run from their own text (N35) |
| B | Keep the News check inside the pins gear and only lift the master gate | News marks on by default, switched from the gear of a master that no longer governs them | Three lines of code, and a switch in the wrong place for good | not planned |
| B' | Show the gear's News check as a top-level row without moving the stored field | The same as A | The setting keeps its place under `pinsGear` for good | not planned |
| C | Turn "Event + signal pins" on by default, with a re-base of stored settings | Every event pin and signal pin on for everyone, and the news marks with them | It overrides a trader's own untick, and it switches on far more than the question asked for | not planned, and it needs its own steps |
| D | No change | News marks stay off until a trader turns "Event + signal pins" on | None | no step |

Candidate A supersedes two decisions of `tasks/news-mark-plan.md`: DECIDED 5, which put news
under the pins master, and the half of DECIDED 11 that left the store version alone. It keeps the
other half of DECIDED 11: there is no `OVERLAY_DEFAULTS_REV` bump, so no stored choice of any
other overlay is re-based (premise 50).

A ruling for B, B' or C needs a new set of steps. A ruling for D needs none, and P4 is dropped.

How it takes effect: the page reaches traders at the swap inside `scripts/deploy.ps1`. Each
browser migrates its own stored settings the first time it loads the new page.

### Ruling 2, P5: medium-impact releases on the chart only

What the lesser mark is, in words. No image of it exists: the look below is specified and
tested by geometry, and the first sight of it is the implemented page on a dev server.

- **Size and place.** The tablet's width (11 px) and 8 px tall against the tablet's 15. It sits
  on the same bottom edge as the tablet and the bias capsule, and stays inside the axis band,
  where a tablet rises 2 px above it.
- **Fill.** Hollow, at full opacity, whatever its age. It never fills solid, because solid is how
  a tablet says its print arrived, and nothing checks a Medium release for a print.
- **No currency glyph and no root line at rest.** Hovering raises the same rule a tablet raises
  and opens a card.
- **A bar with two or more Medium releases** shows the `×N` count.
- **A bar shared with a High release or a headline** shows that mark. The Medium release is
  listed on its card by time and name.
- **A bar where a bias capsule covers it** draws nothing of it. The release is listed on the
  capsule's card under "release this bar".
- **The card** says `USD · Medium`, then the forecast and the previous value. It never shows an
  actual, and never says "awaiting print" or "no print recorded".
- **No colour.** The operator's two earlier rulings on the news mark stand: no impact colour and
  no direction colour.

What P5 leaves alone, by construction and pinned by tests: a Medium release enters no CAUTION
line, no brief context, no Telegram post and no actual check (S41).

| | Choice | Marks added | Cost | In this plan |
|---|---|---|---|---|
| Y1 | Medium USD releases. **Recommended** | 4 this week beside 2 High. 9 beside 13 in the February week measured | All three products store the rows. `impact` becomes a filtered column | steps 5.1 to 5.7, run from their own text (N36, N37) |
| Y2 | Medium releases of all four stored currencies | 4 this week. 13 beside 13 in the February week | As Y1, with more marks in a busy week | not planned: one constant and its tests change, so steps 5.1 to 5.3 need a short revision before dispatch |
| N | No | None | None | no step, and P5 is dropped |

The reason for Y1 over Y2 is a judgement about scope and not a measurement: the question named
US releases, and USD keeps the added marks to that. The counts are measured (premise 56).

Other looks for the lesser mark that were passed over, in case one is preferred. Each would need
its own steps.

- **A full-size tablet at reduced opacity.** Opacity already says something on this chart: a
  release with no print recorded is drawn faded, and so is an invalidated signal.
- **A full-size tablet with a different glyph.** It keeps the size, so it doesn't read as lesser
  at a glance, and it puts a second symbol set in the band.

How it takes effect: the backend half ships in the image and the frontend half at the page
swap. Medium rows are stored from the first refresh on the new image, for the feed week of the
deploy. No earlier week gets one, because the feed serves one week (`calendar.py:37`). A release
the feed re-rates changes its level at the next refresh.

## Risks and escalation

### High-risk surfaces

The plan touches four. Each gets the full mutation routine, and each deserves the closer review.

| Surface | Steps | What can go wrong | What guards it |
|---|---|---|---|
| A schema migration that rewrites production rows | 3.1 to 3.3, 3.7 to 3.10 | Revision `0049` rewrites `event_time`, `natural_key` and `payload` on every stored `econ_event` row, 75 today | Nine tests and seven mutants on SQLite. A self-check that raises before the first write. One transaction. A tested inverse. The Timescale rehearsal. Two store queries after the deploy |
| The emission path: which actuals Telegram has already posted | 3.4 to 3.6 | A wrong key conversion posts every actual of the week a second time | Six tests and six mutants. The late keys are kept beside the true ones, so a rolled-back image stays silent too |
| The emission path: capture of an actual | 1.1 to 1.4 | P1 revives a check that is dead today, so the system makes requests it doesn't make now | Seven tests and eight mutants. The seam is the callback Telegram posts through and the count of page requests |
| Signal context: the time the CAUTION line and the brief context read | 2.1 to 2.3 | Every reader of the calendar moves four or five hours at once | 79 tests and six mutants. One parse, with no reader edited |

P5 adds a fifth if it is ruled in: `impact` becomes a column that readers filter on (5.1 to
5.3). A Medium row that reached `self._events` or the store reader would reach the CAUTION line.
Seven tests and nine mutants pin that it doesn't.

### What stops the implementer

Each of these is a hard stop with a report, never a judgement call:

- A find text that matches a different number of times from the one the step states.
- A red step whose count or failure reason differs from the step, or that passes.
- A baseline count that differs before any edit. That is the repo's stop condition for a test
  already failing, and the baselines are in each phase's opening lines.
- A named test that doesn't fail under its mutant.
- A hook that refuses a commit. The report carries the hook's own message. `--no-verify` is never
  the answer.
- A command killed at 30 seconds, twice. A first frontend run in a cold session measured 25.82 s
  (N37, one sample), so one kill is rerun before anything is read from it.
- Any step that seems to need a file under `config/` or `skills/`, an `.env` file,
  `scripts/deploy.ps1`, or a file the step doesn't name.

### What the caller carries at the deploy

- **The Postgres path of `0049` is not evidenced by this plan.** Every run here was on SQLite.
  The rehearsal of step 3.7 is the only check of asyncpg, `timestamptz` and JSONB through
  alembic's own connection, and contract check 5 puts it before any deploy. How long the
  rehearsal script takes was not measured.
- **A straggler row from an old-image process.** New code can't stop old code. Between the
  migration's commit and the recreate, an old process can still write a late row at a refresh or
  when a check records an actual. Step 3.8 gives the rule for when to start, step 3.9 the two
  queries, step 3.10 the remedy, finished but unapplied. A zero from the pair query is the
  healthy result: it returns 0 on today's store and 2 on a synthetic control (premise 33). The
  build length of `scripts/deploy.ps1` was not measured, which is why the rule leaves an hour.
- **A rollback of the image doesn't downgrade the rows** (NM-11). The old image then stores late
  rows for the current feed week beside the true ones, and the chart shows those releases twice.
  No Telegram re-post follows. Roll forward, or run the remedy and then downgrade on purpose.
- **A rolled-back image drops the state file's marker.** The next roll forward converts again,
  so keys that were already true gain a second twin one offset earlier. Such a twin silences a
  release only where a release of the same name and country sits exactly one offset earlier; 0
  such pairs exist among the 75 rows (premise 19).
- **The move is exact for every row stored today, and not for every possible row.** All 75 sit
  in New York daylight time (premise 20). A row whose wall time falls in the hour New York skips
  in March would not round-trip. The first such hour is on 2027-03-14, a Sunday.
- **The marker in the state file appears at the first save, not at the load** (contract check
  7). Before the first actual posted after the deploy, the file looks unchanged. That is not a
  fault.
- **A rollback after P5** leaves the Medium rows in the store. An older page draws them as High
  tablets. An older `NewsStoreReader` has no level filter, so a product running `news: off` on
  that image would admit them to the CAUTION line; no profile runs that mode today (premise 53).
  The remedy is a delete of the `kind='econ_event' and impact='2'` rows, which is the operator's,
  and a new image's next refresh stores them again.
- **P5 is not one product's change.** All three products run the refresh, so all three store
  Medium USD rows, and the rows share one table.

### Known and left alone

- **A refresh that lands while a chain is polling** clears the map, so that chain's next attempt
  returns and a later first-attempt task can start a second chain. The shape predates this task
  and P1 doesn't change it.
- **A release after the last sweep slot of its day** is picked up by the next refresh, at 00:05
  UTC for the broadcaster. That is no later than today, and a test pins it (premise 45). No sweep
  slot is added (NM-15).
- **`check_actuals` has no caller**, and the `ECONOMIC_CALENDAR` serializer has no publisher
  (premise 13). Both are pre-existing dead code. They are named here and not deleted.
- **A re-timed release is stored twice** (the BOJ rows of 2026-09-18), because the time is part
  of the key. It predates this task and no phase changes it.
- **The stale comment at `markerCardContent.test.ts:791`** predates this task and is not edited.
- **The feed host answers 429 past some number of fetches.** The record says about twenty; this
  run didn't measure it and made one request. The plan adds no fetch of the feed file and no
  second cadence. P1's requests go to a release's own page, at most six per release.

### What the review should know about the test edits

- **The frontend red commits don't pass a type check, by design** (4.1 and 5.4). Each names a
  field its type doesn't carry yet. The file-scoped test run still gives the red, and
  `npx tsc -b` is the caller's gate after the green commit.
- **P4's green commit carries three arrange edits in two test files** (4.2-f1 to f3). The types
  force f1 and f3 (N35); f2 drops a key the green commit made dead. No assert changes in a green
  commit.
- **P5's red commits edit one arrange** (5.1-b, a stored row gains its level), **one
  whole-object assert** (the wire row gains `impact`), **and the canvas spy** (5.4-c1 to c3, a
  list of every `lineTo`). The spy edit changes no existing assert.
- **P2's red commit rewrites existing asserts**, because the old ones pinned the New York
  reading. That is the behaviour change itself and not a change detector.

### The stopgap

NM-8, the posted-key conversion, is a stopgap in the repo's sense. Owner: the caller, who files
the row at the go. Removal trigger: the broadcaster's state file carries `key_times` equal to
`utc`, and 14 days have passed since the deploy with no image rollback. The removal deletes
`_true_time_key` and the branch of the load that calls it.

### Escalation

- **If the operator rules for a P4 candidate other than A, or for Y2 in P5**, the steps as
  written don't apply. Stop and re-plan that phase.
- **If a ruling changes the order of the phases**, the find texts need a fresh match in that
  order before dispatch. What was run: P2, P3, P1, P4, P5 in that order; P4 alone; P5 alone; P5
  after P4; P5's backend half after P1 to P3. What nobody ran: P4 after P5, and P2, P3, or P1
  after P5's backend half.
- **If the rehearsal of step 3.7 fails**, nothing deploys. The failure is a finding about the
  revision on Postgres and comes back to planning with the script's output.
- **If either store query of step 3.9 is above 0 after the deploy**, don't downgrade. Step 3.10
  first.
- **The record.** No `Dnnn` is allocated in this plan. The caller allocates at the go, and the
  row carries what was ruled out: reading the JSON feed beside the XML, healing rows in the
  application, a version bump of the state file, a chain per caller, and a separate `kind` for
  Medium rows.

## Working notes

Each note carries where it was read or the command that produced it. A note that turns out wrong
is marked wrong in place and not deleted.

### N1. The feed's XML wall times are UTC, in summer and in winter (measured 2026-10-04)

- One request to `https://nfs.faireconomy.media/ff_calendar_thisweek.xml` at 2026-10-04T15:54:30Z:
  status 200, 27,236 bytes, 79 `<event>` nodes, child names
  `title,country,date,time,impact,forecast,previous,url`, declared encoding `windows-1252`. Saved in
  the session scratchpad as `ff_thisweek_planner_20261004.xml`. This was the run's one request to
  the feed host.
- Compared by index against the investigator's saved JSON body (`ff_thisweek.json`, 79 events, every
  `date` with offset `-04:00`): same count, same order, title and country equal at every index, and
  the XML `<date>` plus `<time>` read as UTC equals the JSON instant on **79 of 79**. No XML time
  string this week is anything but `h:MMam/pm`; the four `Bank Holiday` rows carry clock times too.
- Winter: the Wayback Machine holds a capture of the same URL taken at 2026-02-20T05:51:05Z, when New
  York was on standard time (index query on `web.archive.org/cdx/search/cdx`; raw body fetched with
  the `id_` flag, 46,372 bytes, 134 events). It prints `Unemployment Claims` (08:30 New York) as
  `1:30pm`, `FOMC Meeting Minutes` (14:00 New York) as `7:00pm`, `Advance GDP q/q` as `1:30pm`,
  `Flash Manufacturing PMI` (09:45 New York) as `2:45pm`, UK `CPI y/y` (07:00 London) as `7:00am`
  and `German Flash Manufacturing PMI` (09:30 Berlin) as `8:30am`. Each is the UTC wall time under
  standard time. So the XML doesn't follow the New York daylight change.
- Neither body holds an `All Day` or `Tentative` string (0 of 213 events).
- The JSON carries no `url` and no time string: fields are `title,country,date,impact,forecast,previous`.

### N2. The history table on an event page is dated by the feed's own `date` field

- `docs/work-inventory.md` D478 recorded 6 of 6 released events on 2026-08-31 matching on the feed's
  `date`, and 5 of 5 unreleased events with no row. That is a recorded measurement, not one I re-ran.
- `calendar.py:597` derives the lookup date as `event_dt.astimezone(_ET).date()`. Under today's
  parse that round-trips to the XML `<date>` exactly (the parse built the instant from that date
  read as Eastern). Once the parse reads the XML as UTC, the XML `<date>` is `event_date` itself.

### N3. Capture of an actual runs on the sweep grid today, on every day, not only after a restart

- `main.py:4551-4555`: every refresh rebuilds the sweep jobs from `get_upcoming(24*7)`, four slots a
  day at 00:15, 06:15, 12:15 and 18:15 UTC (`main.py:4528`).
- `calendar.py:537` stamps `_pending_checks[key] = now` at each refresh, for every event of the week.
  The 00:05 refresh stamps a release-day key ten minutes before the 00:15 sweep; that sweep polls to
  about 00:26 and pops the key (`:656`). The per-event task then wakes at the stored time and
  returns at once (`:579-580`). So the per-event check has been dead on ordinary days as well, and a
  release is captured by whichever sweep's 20-minute poll window spans it or follows it.
- `daily_refresh` clears `_pending_checks` (`:325`) and doesn't cancel `_check_tasks`, so each
  refresh leaves one more sleeping task per event. They are harmless today only because the key is
  gone when they wake.

### N4. P2 decision reached: read the XML `<date>` and `<time>` as UTC (one fetch, no join)

- Chosen: D575's option (b). `_ff_to_utc` builds its three instants with `tzinfo=timezone.utc`
  (`calendar.py:798`, `:804`, `:816`). N1 measured the one thing D575 marked "not measured", in
  summer and in winter.
- Rejected: D575's option (a), the JSON for `date` and the XML for `time` strings and `url`. It
  doubles the requests to a host that answers 429 after about twenty fetches (D478), makes the
  refresh fail when either fetch fails, needs a join between two bodies, and any fallback from one
  source to the other can flip an event's `natural_key` between two values. Its one benefit was
  insurance against the XML's zone moving, and the winter capture in N1 refutes that risk.
- Consequences already worked out, to be written into Steps:
  - The `All Day`, `Tentative` and blank-time sentinel becomes midnight UTC of the XML date, so its
    stored `event_time` string is `00:00`.
  - `_tentative_twin_key` (`:340-370`) becomes "the same `event_date` with `event_time` `00:00`".
  - The lookup date at `:597` becomes the event's own `event_date`, which is the XML `<date>` by
    construction. The date looked up for a given feed row doesn't change (N2).
  - `_ET` (`:39`) and the `ZoneInfo` import (`:15`) lose their last users in `calendar.py`. Still to
    check by grep before the step says to remove them.
    **Superseded by N11:** the state-file key conversion keeps `_ET` as its zone, so neither is
    removed.
  - Tests that pin the Eastern reading change in P2's red commit: `TestFFToUTC`
    (`tests/test_economic_calendar.py:322-381`), the two tentative-twin tests in
    `TestCalendarPersistsRevisions`, and `TestActualCheckUsesTheFFDay` (`:1927-1962`). The twin test
    that crosses a UTC day is replaced, because that boundary existed only under the Eastern reading.
- Readers that need no code change and move four hours earlier (five in winter), to the true time:
  `get_upcoming` (`calendar.py:672-683`), the CAUTION line (`ai/mech_directive.py:1175-1185`, fires
  when `minutes_until <= 60`), `calendar_next` (`ai/mech_inputs.py:504-521`), the Telegram card
  (`telegram/formatters.py`, `_macro_event_card`, label `CAT`), `_collect_release_days` and the
  sweep day list (`main.py:4485-4549`), and the chart window (`store.py:365-385`).

### N5. P1 decision reached: a registration that carries no clock until the first attempt

Three failure modes, all from one cause, the stamp being written when a check is scheduled:

| Id | What happens | When |
|---|---|---|
| F-a | A refresh stamps the key hours before a sweep; the sweep's first attempt is already past the 20-minute budget, logs a timeout, and pops the key | 2026-09-30: refresh 07:50Z, sweep 12:15Z |
| F-b | A sweep that runs before the release polls for 20 minutes and pops the key, so the per-event task wakes at the stored time and returns at `:579-580` | Every ordinary day (N3) |
| F-c | Each refresh leaves a sleeping first-attempt task per event; with a fix for F-a and F-b each would start its own polling chain | Latent; appears only once F-a and F-b are fixed |

- Chosen shape ("Design Y"). `_pending_checks` maps a key to `datetime | None`. Absent means nothing
  is registered; `None` means a per-event check is scheduled and has made no attempt; a datetime
  means a chain is polling and its 20-minute budget runs from that first attempt.
  1. `_schedule_upcoming_checks` stores `None` where it stores `now` (`:537`).
  2. `_check_single_actual` writes the stamp when it finds `None` (`:582`).
  3. `_delayed_check` returns when it is a first attempt and the key already holds a stamp, so the
     stale tasks of earlier refreshes start one chain between them.
  4. `sweep_actuals_for_day` skips an event that hasn't been released (its scheduled check owns it)
     and a key whose chain is live; otherwise it registers `None` and makes the first attempt.
- `_check_single_actual` keeps its signature, so the existing tests that arrange a datetime stamp
  and call it directly keep their meaning.
- Rejected:
  - Separate chains per caller with their own budgets ("Design X"): it leaves a 12:30Z release
    served only by the tail of the 12:15Z sweep's poll, and keeps the polling of pages before a
    release that can't hold an actual yet.
  - Cancelling `_check_tasks` at a refresh: a cancel can land between the Telegram send and
    `mark_actual_posted` (`main.py:4473-4483`), which posts an actual twice.
    **Wrong as worded, corrected 2026-10-04T17:30Z on a re-read of `main.py:4476-4478`:** the mark
    runs first and the send second, so a cancel between them loses a post; it doesn't double one.
    The option stays rejected, for that reason (premise 47).
  - A per-refresh epoch token on each task: more state for the same result as item 3.
- **Order constraint.** Item 4's skip of an unreleased event is a regression while stored times are
  late: a 12:30Z release stored at 16:30Z would wait for 16:30Z. So P1 must not ship ahead of P2.
  The commit order is P2, P3, P1, and P2 with P3 go out in one image.
- This makes the system more active: the per-event check, dead today, starts requesting an event
  page ten seconds after each release. It goes in Risks.
- Red tests planned (seam: the `on_actual_available` callback and the count of event-page requests):
  T1 reproduces 2026-09-30 (refresh 07:50, sweep 12:15, release 12:30); T2 is the ordinary day
  (refresh 00:05, sweep 12:15, release 14:00); T3 is two refreshes before one release starting one
  chain. Mutants: M1 `None` back to `now` (T1, T2), M2 drop the unreleased skip (T2), M3 drop the
  stamp on `None` (T1, T2), M4 drop the `_delayed_check` guard (T3). Not run yet; the scratch run is
  the next measurement.

### N6. P3 leaning, not locked: an alembic data revision plus a state-file key conversion

**Superseded by N10 to N12, which lock it.** The SQL form of the transform below was validated
read-only and is not what the revision runs (N10 says why). Both hazards are answered: the state
file in N11, the pair one offset apart in N9 (none exists) and N10 (the update order).

- Leaning: revision `0049`, because `scripts/deploy.ps1` runs alembic once, from the new image,
  before the recreate, so every econ row is still late-keyed when it runs and the transform is one
  rule. `deploy.ps1` and an existing data migration are still unread, so this isn't locked.
- This would supersede D575's "through `store.py`'s existing supersede path rather than by raw SQL".
  `_rekey_row` (`store.py:94-127`) moves only the key, keeps the late row when the new key is
  taken, and the upsert that calls it overwrites `fetched_at`.
- Transform: the stored instant read in New York, with that wall time taken as UTC. In SQL,
  `(event_time AT TIME ZONE 'America/New_York') AT TIME ZONE 'UTC'`.
- Hazard found: `calendar_state.json` holds `actual_posted_keys` in the same string form as
  `natural_key`, with the late time. After P2 every released event of the feed week would read as
  unposted, and the first refresh would post its actual to Telegram again. The plan has to convert
  those keys or guard the post.
- Hazard found: a non-deferrable unique index is checked per row, so two rows with the same name
  one offset apart collide during a bulk shift. Still to measure whether any such pair exists.

### N7. D575's "WebSocket calendar payload (`main.py:4391-4395`)" isn't a WebSocket payload

- At `442bc064`, the commit that carries the D575 row, `main.py:4388-4396` is `refresh_calendar_daily`
  and `publish_weekly_macro_schedule`: two `calendar.get_upcoming(hours=24 * 7)` calls feeding
  `schedule_macro_actual_day_sweeps` and the weekly Telegram schedule
  (`git show 442bc064:src/booksmart/main.py`, lines 4385 to 4400, run 2026-10-04). The row named
  the right lines and the wrong reader.
- `git log -S"CalendarEvent(" -- src` returns no commit, and the control
  `git log -S"ECONOMIC_CALENDAR" -- src/booksmart/websocket/server.py` returns `4314b60a` and
  `a8bfc439`. So no commit in this repo ever constructed a `CalendarEvent` under `src`. The topic
  name (`websocket/server.py:162`, `:284`) and the serializer (`websocket/serializers.py:321-338`)
  exist with nothing that publishes to them, and the frontend holds the type and a mock fixture
  only (`frontend/src/types/events.ts:227`, `services/mock/fixtures/events.ts:370`).
- What the server does send about the calendar: `NEWS_STATE` from `news_window_snapshot`
  (`main.py:3285-3294`), and market holidays on connect (`websocket/server.py:1216-1224`).
- Pre-existing dead code. The plan mentions it and doesn't remove it.

### N8. The head commit moved during this run; nothing the plan reads changed

- `git rev-parse HEAD` was `39217950` at 15:49Z and `6733c62d` at 16:06Z. The two commits between
  are `7a6ba78e` and `6733c62d`, both under `tasks/`.
  `git diff --stat 39217950 6733c62d -- src frontend alembic scripts config skills tests` prints
  nothing, so every `file:line` in this file resolves at either sha.
- Still `6733c62d` at 2026-10-04T16:19:56Z, and `git status --short` over the same paths prints
  nothing.

### N9. What the store holds (measured 2026-10-04, read-only `psql`, `set timezone='UTC'`)

- `booksmart_data.news_items`: 75 rows of `kind='econ_event'`, all `source='forexfactory_xml'`, all
  `impact='3'`; 8 rows of `kind='headline'`. `event_time` runs 2026-07-29 22:00Z to 2026-10-07
  22:00Z, none null. Countries: USD 40, GBP 17, JPY 15, EUR 3. `first_seen_by`: GC 68, NQ 6, ES 1.
  39 rows hold an actual.
- `natural_key` equals `date|HH:MM|COUNTRY|lower(title)` built from the row's own `event_time` on
  75 of 75. The payload's `event_date` and `event_time` match the column on 75 of 75. Payload keys:
  `actual,country,event_date,event_name,event_time,forecast,impact,previous,url`.
- The shift: New York's offset is 4.0 h on every stored row (all inside daylight time). 0 rows sit
  on the midnight-New-York sentinel. 0 pairs share a country and title one offset apart. 0 corrected
  keys are already taken, and the 75 corrected keys are distinct. 0 rows change calendar date under
  the shift.
- The transform, validated read-only as
  `(event_time at time zone 'America/New_York') at time zone 'UTC'`: the three NFP rows (ids 3481
  to 3483) go from 16:30Z to 12:30Z; this week's two rows move too, id 3664 (BOJ Gov Ueda Speaks)
  off 2026-10-06 10:35Z onto 06:35Z and id 3665 (FOMC Meeting Minutes) off 2026-10-07 22:00Z onto
  18:00Z. Neither of this week's rows holds an actual.
- The chart window (14 days back, 24 hours ahead) holds 6 econ rows today.
- `D:\booksmart-data\calendar_state.json` is the only state file on disk (3,695 bytes, written
  2026-10-02T12:31:59Z): `version` 1, fields `actual_posted_keys, updated_at, version,
  weekly_posted_weeks`, 82 keys all of the form `date|HH:MM|CCY|name` with the late time (for
  example `2026-10-02|16:30|USD|non-farm employment change`), 23 weeks ending `2026-W40`.
  `docker-compose.yml:37`, `:121` and `:185` give `DATA_ROOT` as `/app/data`, `/app/data/es` and
  `/app/data/nq`; only GC, the `broadcast` instance, has written one.
- Out of scope, found on the way: BOJ Policy Rate of 2026-09-18 is stored twice (id 3055 at 06:30
  and id 3347 at 06:54, both with `<1.25%`), and BOJ Press Conference twice (09:30 and 10:30). A
  re-timed feed row makes a second row, because the time is part of the key. It predates this task
  and neither phase changes it. One line in the handback.

### N10. P3 locked: alembic revision `0049`, data only, transform in Python

- `scripts/deploy.ps1` (read in full): build, tag, `docker compose ... run --rm --no-deps booksmart
  alembic upgrade head` from the fresh image while the old containers still run, SPA swap, `up -d`,
  health gate of about 85 s, auto-rollback that retags `:rollback` to `:latest` and runs `up -d`.
  The rollback doesn't downgrade the schema ("Image rollback does NOT downgrade the DB schema").
- Head is `0048` (`alembic/versions/0048_uoa_events_session_volume.py`, `down_revision = "0047"`).
  Only `0020` names `news_items`. `alembic/env.py` runs through `connection.run_sync`.
- No code under `src` reads the alembic revision at boot (grep: one comment, `core/database.py:45`),
  so an old image starts against a database at `0049`.
- Why alembic: the deploy runs it exactly once, from the new image, before the recreate, at a point
  where every econ row is still late; and it carries a tested inverse.
- This supersedes D575's "through `store.py`'s existing supersede path rather than by raw SQL".
  `_rekey_row` (`store.py:94-127`) moves only the key, keeps the late row when the new key is taken,
  and its caller overwrites `fetched_at`. It can't move `event_time` or the payload.
- Rejected:
  - The application healing rows at its next refresh: it reaches only the current feed week (2 of
    75 rows today), and needs delete-on-collision code that stays in the product for good.
  - A one-off script after the deploy: a human step that runs after the new image's boot refresh
    has already inserted corrected rows, so every current-week row collides.
  - A migration at application start: three processes start it, so it needs a lock.
- The transform runs in Python inside the revision so the same code runs on the SQLite test
  backend. Select `id, event_time, natural_key, payload` where `kind = 'econ_event'` and
  `event_time is not null`, through a table construct declared in the revision with
  `schema="booksmart_data"`. For each row, `corrected = stored.astimezone(New_York)
  .replace(tzinfo=UTC)`. Rewrite `event_time`, the date and `HH:MM` parts of `natural_key`, and the
  payload's `event_date` and `event_time`. One UPDATE per row by `id`. `fetched_at`,
  `first_seen_by` and `id` stay.
- Order: ascending by `event_time` on upgrade, descending on downgrade. The unique index is checked
  per statement, so a same-name row one offset away must have moved first. No such pair exists
  today (N9); the order makes the revision right for one that arrives before the deploy.
- Downgrade is the old parse: the stored wall time read in New York, converted to UTC. Exact for
  every row in N9. Not exact for a row in the hour New York skips in March (first one 2027-03-14);
  goes in Risks.
- `ZoneInfo("America/New_York")` is constructed at import by the running image (`calendar.py:39`),
  so the zone data is in the image.

### N11. P3 locked: the "actual already posted" state (design B)

- The guard: `_broadcast_macro_actual_update` posts only when `mark_actual_posted(event)` returns
  true, and the key is `"|".join(event_key)` (`calendar.py:251-262`). At boot the broadcaster runs
  `publish_unposted_macro_actuals()` and `publish_weekly_macro_schedule()` (`main.py:6461-6464`).
- Without a conversion, every released event of the deploy's feed week has a new key after P2 and
  reads as unposted. The first refresh posts each actual to Telegram again.
- Chosen: `_STATE_VERSION` stays 1. `_load_state` adds, for a file without the marker field
  `"key_times": "utc"`, the corrected twin of every key it loads (a union; the late keys stay).
  `_save_state` always writes the marker. The set is trimmed at 5,000 (`:262`); 82 doubled is 164.
- Why a union and not a replacement: after an image rollback the old code reads the same file. With
  the late keys still in it, the old image stays silent. Why a marker: without one the conversion
  runs at every boot and shifts a corrected key a second time.
- Rejected:
  - A: bump `_STATE_VERSION`. The old image ignores a file of another version (`:276-282`), so a
    rollback re-posts every released actual of the week and the weekly schedule.
  - C: `is_actual_posted` checks both keys forever. Permanent code for a one-week condition.
  - Editing the file before the deploy: the running process rewrites it from memory.
- The conversion matters until the feed week of the deploy ends. It is a stopgap in the repo's
  sense, so the plan names an owner and a removal trigger for the caller to file.

### N12. P3 locked: what an old-image process can write after the migration

- New code can't stop old code. `_persist_events` has two callers, `daily_refresh` (`:336`) and
  `_check_single_actual` (`:632`), so an old process writes an econ row only at a refresh (boot, or
  00:05, 00:13 and 00:21 UTC) or when a check records an actual (within about 21 minutes of a sweep
  slot on a release day).
- Window S1: the seconds between the migration's commit and `up -d`. Window S2: an image rollback,
  where the old image's boot refresh inserts late rows for the current feed week beside the
  corrected ones. The chart then shows those releases twice. No Telegram re-post follows (N11) and
  nothing crashes.
- What the plan carries: a rule for when to start the deploy; a query run after it whose healthy
  result is 0; a remedy statement, finished and unapplied; the same remedy before any downgrade,
  because a downgrade with stragglers present stops on the unique index.
- The running server's 60 s `NEWS_STATE` poll reads the store, so the chart's marks move to the true
  time at the first poll after the migration commits, before the recreate.

### N13. What the operator sees change the day P2 and P3 ship

- The CAUTION line appears in the 60 minutes before a release. Today it appears between four and
  three hours after it (five and four in winter).
- A Telegram card and the weekly schedule print the true local time, four hours earlier than today
  in summer and five in winter.
- The per-event check wakes ten seconds after the true release. Until P1 ships it then finds its key
  spent (N3), so capture stays on the sweep grid until P1.
- Sweep days are the true UTC date of each release.
- The chart's mark sits on the bar of the release.

### N14. P4 leaning, the operator's to rule

- `tasks/news-mark-plan.md` DECIDED 5 put news "default-on gear under the pins master" (my
  recommendation, ratified) and DECIDED 11 chose no `OVERLAY_DEFAULTS_REV` bump. P4 supersedes both
  and says so.
- Leaning: a master row "News" in the OVERLAYS menu, default on, drawn whether the pins
  master is on or off. `ProductOverlaySettings` gains `news`; `OVERLAY_SCHEMA_REV` goes 1 to 2 so the
  persist migration runs and `withOverlayDefaults` fills the field for a stored blob and a server
  blob; a stored `pinsGear.news === false` carries over as the opt-out; `PinsGear.news` and its
  popover row go (replace, don't accumulate). Bias stays under the pins master.
- Alternatives to put to the operator: flip the pins master default on with a `defaultsRev` re-base
  (turns on every event and signal pin and overrides an explicit untick); no change.
- Files not read yet at this note: `OverlayPopover.tsx`, `engine/types.ts`, `useOverlayData.ts`.

### N15. P5 constraints found so far

- Operator rulings 1 and 2 of `tasks/news-mark-plan.md` A.0: no impact colour and no direction
  colour on the mark. A lesser mark has to differ by form or size.
- `impact` isn't on the wire (`store.py:305-316`), and the card writes `High` itself
  (`markerCardContent.ts:230`).
- `self._events` feeds the CAUTION line, the brief context, Telegram, and the sweeps. A Medium row
  must be stored without entering it.
- Design not worked out at this note. **N23 carries the backend and wire design.**

### N16. Feed counts by impact (measured 2026-10-04, the two saved bodies)

Read with `SelectSingleNode('impact').InnerText.Trim()`; a first count through `$_.impact` returned
an `XmlElement` for the CDATA child and compared false everywhere, so it printed zeros.

| Week | Events | High | High in the kept four | Medium | Medium in the kept four | Medium USD | Low | Holiday |
|---|---|---|---|---|---|---|---|---|
| 2026-10-04 to 10-09 (this week) | 79 | 4 | 2 (USD 1, JPY 1) | 6 | 4 | 4 | 65 | 4 |
| 2026-02-15 to 02-20 (Wayback capture) | 134 | 24 | 13 (USD 6, EUR 2, GBP 5) | 17 | 13 (USD 9, EUR 3, GBP 1) | 9 | 86 | 7 |

- This week's four Medium USD rows: ISM Services PMI (10-05 `2:00pm`), Unemployment Claims (10-08
  `12:30pm`), Prelim UoM Consumer Sentiment, and Prelim UoM Inflation Expectations (10-09 `2:00pm`).
- `Unemployment Claims` is High in the February capture and Medium this week. So the feed re-rates
  a release between weeks, held on the 2 weeks measured. That fits the unstored ISM Manufacturing
  PMI of 2026-10-01 and doesn't prove it; that week's feed can't be fetched again.

### N17. The event page's history row is dated by the feed's date (measured on 4 rows, 2026-10-04)

- Four stored rows hold an actual where the true New York date differs from the feed's date: BOJ
  Policy Rate ids 10 and 734 (2026-07-31) and ids 3055 and 3347 (2026-09-18). Their corrected times
  are 02:30 to 03:11 UTC, so the New York date is the day before.
- The lookup that captured them used `event_dt.astimezone(_ET).date()`, which under the Eastern
  parse round-trips to the feed's `<date>`. They matched, so the history table is dated by the
  feed's date on the 4 measured. After P2 the same value is `event_dt.date()`.

### N18. Backend baselines on the unchanged source (measured 2026-10-04, `6733c62d`)

| File | Result | Wall time with start-up |
|---|---|---|
| `tests/test_economic_calendar.py` | 78 passed | 12.8 s |
| `tests/test_news_store.py` | 24 passed | 4.7 s |
| `tests/test_news_store_readers.py` | 16 passed | 6.7 s |
| `tests/test_wp10_fix_c_esnq.py` | 17 passed | 14.3 s |
| `tests/websocket/test_news_state.py` | 16 passed, 2 warnings | pytest time 2.5 s |
| `tests/test_scheduler.py` | 15 passed | pytest time 0.4 s |
| `tests/test_telegram_formatters.py` | 88 passed | pytest time 1.0 s |

Every one is inside the implementer's 30 s cap.

### N19. Which existing tests the UTC reading turns red (measured 2026-10-04, scratch plugin)

- A pytest plugin outside the tree sets `EconomicCalendar._ET = timezone.utc`, which is the planned
  P2 behaviour at all three sites that use `_ET`. Run over the seven files of N18.
- Exactly 9 tests fail, all in `tests/test_economic_calendar.py`: `TestFFToUTC` five
  (`test_standard_pm_time`, `test_standard_am_time`, `test_12pm_noon`, `test_12am_midnight`,
  `test_winter_time_offset`); `TestCalendarPersistsRevisions` three
  (`test_a_tentative_event_that_gets_a_time_moves_its_row`,
  `test_a_tentative_event_moves_even_across_a_utc_day_boundary`,
  `test_a_tentative_event_still_moves_when_ff_stopped_listing_it`); and
  `TestActualCheckUsesTheFFDay::test_a_late_eastern_release_is_matched_on_its_eastern_date`.
  None fails in the other six files.
- **Hazard.** `test_a_sentinel_sibling_is_not_stolen_by_a_timed_event` and
  `test_the_single_event_persist_also_respects_a_live_sibling` keep passing, and pass for nothing:
  they arrange the sentinel at `04:00` (`_sentinel_and_timed`, `:1342-1357`), which the new twin
  key (`00:00`) no longer names, so the sibling guard isn't exercised. P2's red commit moves that
  arrange to `00:00` and the asserted keys with it, or the guard is unpinned.
- No reader of `news_items` exists under `scripts/`. Under `src` the readers are `news/store.py`
  and `main.py:3256-3258` (`NewsStoreReader`).

### N20. P1 in exact form, with its tests and mutants (written before the scratch run)

- The four code changes:
  1. `_pending_checks: dict[tuple[str, str, str, str], datetime | None]`;
     `_schedule_upcoming_checks` stores `None`.
  2. `_check_single_actual`: when the value is `None`, take `datetime.now(timezone.utc)` and write
     it back before the first await.
  3. `_delayed_check`: after the sleep,
     `if attempt == 1 and self._pending_checks.get(event_key) is not None: return`.
  4. `sweep_actuals_for_day`: skip an event whose time is still ahead; skip a key whose value is a
     datetime; otherwise `setdefault(event_key, None)` and make the first attempt.
- How capture works today, which explains the logs: on an ordinary day the 12:15 sweep polls at
  12:15, 12:16, 12:21, 12:26, 12:31 and 12:36, so a 12:30 release is caught at 12:31 (NFP's
  `fetched_at` is 12:31:43Z), and a 14:00 release waits for 18:15. On 2026-09-30 the 07:50 boot
  refresh stamped the key, so the 12:15 sweep was past its budget on its first attempt.
- Seam for every test: the `on_actual_available` callback and the await count of
  `_scrape_event_page`. Nothing asserts on `_pending_checks`.
- Harness: `_fetch_ff_xml` patched with an `AsyncMock` returning event dicts; `_scrape_event_page`
  patched with an `AsyncMock`; `freeze_time(...) as clock`; `asyncio.sleep` replaced by a stand-in
  that parks each sleeper until the frozen clock passes its due time; `random.uniform` patched to
  0. The clock walks in 10-second steps. No real sleep with a nonzero literal.
- Tests: T1 the 2026-09-30 chain (refresh 07:50, sweep 12:15, release 12:30, posted by 12:31);
  T2 the ordinary day (refresh 12:10, sweep 12:15, release 14:00; no request before the release,
  posted by 14:01); T3 two refreshes before one release, the page publishing at the second attempt
  (posted once, 2 requests); T4 the check gives up 20 minutes after its first attempt (6 requests,
  then none); T5 a sweep leaves a polling chain alone; T6 a later sweep still captures a release
  its check gave up on (the safety net, expected to pass before and after).
- Mutants: M1 `None` back to `now`; M2 drop the unreleased skip; M3 don't write the stamp back; M4
  drop the `_delayed_check` guard; M5 drop the live-chain skip in the sweep; M6 the sweep doesn't
  register an absent key. The kill table comes from the scratch run and isn't in this note.
- Known and unchanged: a refresh that lands while a chain is polling clears the map, so the chain's
  next attempt returns and a later first-attempt task may start a second chain. Pre-existing shape.

### N21. P2 in exact form

- The three `_ff_to_utc` sites return `datetime.combine(event_date, time(...), tzinfo=timezone.utc)`.
- `_tentative_twin_key` keeps its `_parse_event_time(ev) is None` return and becomes
  `twin = dict(ev); twin["event_time"] = "00:00"`.
- The lookup date in `_check_single_actual` becomes `event_dt.date()`.
- The Eastern-reading docstrings and comments are corrected in the same commit.
- Red commit edits in `tests/test_economic_calendar.py`: the five `TestFFToUTC` asserts (14:00,
  07:00, 12:30, 00:00, winter 14:00); the twin tests' arranges (`00:00` sentinel); the day-boundary
  twin test replaced by a late-UTC case; `_sentinel_and_timed` and the two sibling asserts (N19);
  and the lookup-date test renamed and flipped to `date(2026, 9, 1)`.

### N22. P4, the look locked for the operator's eye (design A)

- A master row "News" appended after "Volume bars" in the OVERLAYS menu, default on, drawn whether
  or not "Event + signal pins" is on.
- Changes: `ProductOverlaySettings.news` (default true); `withOverlayDefaults` fills
  `news: bool(p.news, bool(pn.news, d.news))`, so a stored `pinsGear.news === false` carries over
  as the opt-out; `PinsGear.news` and the pins gear's News check are removed;
  `OVERLAY_SCHEMA_REV` 1 to 2; `OverlayFlags.news` and `defaultOverlayFlags`;
  `useOverlayData.ts:944-950` passes `news: settings.news`; `pins.ts` draws tablets on
  `dc.ov.news` and the other pins on `dc.ov.pins`; `RowDef.gear` becomes optional and the gear
  button renders only when present.
- No `defaultsRev` re-base: a new field has no stored value to override.
- Rejected:
  - B, keep `pinsGear.news` as the switch and only lift the master gate: three lines, but the
    switch stays in the gear of a master that no longer governs it.
  - B', surface `pinsGear.news` as a top-level row: a field misnamed for good.
  - Flip the pins master default with a re-base: turns on every event and signal pin and overrides
    an explicit untick.
  - No change.
- `OverlayFlags` readers that follow the new field (grep, 2026-10-04): `engine/types.ts:225`, `:237`;
  `ChartEngine.ts:159`, `:370`; and the tests `overlaySettings.test.ts:152-157`,
  `OverlayPopover.test.tsx:44-47`, `overlays/draw.test.ts`, `ChartEngine.test.ts:717`,
  `useOverlayData.hydrate.test.tsx:1009-1010`, `settingsSync.test.ts:102`, `:316`.

### N23. P5, backend and wire design (frontend form of the lesser mark still open at this note)

- Medium rows are stored under the same `kind='econ_event'` with `impact='2'`. `impact` is already
  a mutable field (`store.py:79-91`), so a re-rated release follows the feed. A separate kind was
  rejected because `kind` is identity and a re-rating would then need a re-key.
- `daily_refresh` collects Medium rows from the same fetch for `CHART_MEDIUM_COUNTRIES = {"USD"}`
  and persists them without adding them to `self._events`. That one fact keeps them out of the
  CAUTION line, the brief context, Telegram and the sweeps, all of which read `self._events`.
- `NewsStoreReader.get_upcoming` and `get_today` (`store.py:410-461`) select every econ row today.
  They gain `NewsItemModel.impact == "3"`, pinned by a red test, or a Medium row would reach the
  products that read the store for their calendar. No current profile uses that reader.
- `fetch_econ_events_between` adds `impact` to the wire row as an integer. The client treats a mark
  as Medium only when `impact === 2` and everything else as High, so a new page against an old
  server stays correct.
- The lesser mark differs by form or size and not by colour (N15). A Medium mark has no scheduled
  or no-print state because no actual is sought for it. A group's lead prefers High over Medium.
  The card prints `Medium`.
- Volume: USD only is 4 Medium marks against 2 kept High this week, and 9 against 13 in the
  February week. The four kept currencies would be 4 and 13.

### N24. The P1 chain, run (measured 2026-10-04T16:40Z, `6733c62d`, scratch files outside the tree)

The six tests of N20 live in the session scratchpad as `test_p1_scratch.py`; the planned code is a
pytest plugin (`p1_plugin.py`) that assigns the four planned methods onto `EconomicCalendar`, with
an environment variable choosing one mutant. Command shape:
`python -m pytest <scratch>\test_p1_scratch.py -q -p no:cacheprovider -o asyncio_mode=auto [-p p1_plugin]`.

- **The mechanism holds.** On the unchanged source T1 fails with
  `posted 0 times after 1 page requests`, and the captured log holds
  `Actual check timed out for ('2026-09-30', '12:30', 'USD', 'core pce price index m/m')` at the
  12:15 sweep. That is the stated reason: the sweep's first attempt was already past the budget.
- A seventh scratch test replays the day with the stored time four hours late (16:30). It prints
  one request and a timeout at the 12:15 sweep, no request from then to 18:15, and
  `Calendar actual recorded` at the 18:15 sweep. That is the order of the five log lines of
  2026-09-30.
- **Harness defect found and fixed before trusting any red.** The first run showed 0 page requests
  where 1 was expected: the tasks a refresh creates never got a turn, because the clock walk only
  yields when a sleeper is due. The helpers now yield after a refresh and at the start of each
  walk. A red seen before that fix would have been red for the harness's reason.

| Test | Unchanged source | Planned code |
|---|---|---|
| T1 `test_a_sweep_before_the_print_does_not_cost_the_capture_at_the_print` | fails: posted 0 after 1 request | passes |
| T2 `test_a_sweep_that_runs_before_the_print_requests_no_page` | fails: 5 requests before the print | passes |
| T3 `test_two_refreshes_before_one_print_start_one_polling_chain` | fails: posted 0 after 1 request | passes |
| T4 `test_a_check_gives_up_twenty_minutes_after_its_first_attempt` | fails: 1 request by 13:00Z, expected 6 | passes |
| T5 `test_a_sweep_leaves_a_polling_chain_alone` | fails: the sweep made 1 request | passes |
| T6 `test_a_later_sweep_still_captures_a_print_the_check_gave_up_on` | passes | passes |

- T5 is red on the unchanged source for a different reason from the one its name gives: there the
  check had already given up at its first attempt, so the sweep's request starts a chain of its
  own. The step text says so.
- T6 passes before and after. It is the control for the safety net, and mutants M6 and M8 are what
  show it isn't decoration.

| Mutant | What is broken | Tests that fail |
|---|---|---|
| M1 | scheduling stores `now` again | T1 to T6 |
| M2 | the sweep doesn't skip an unreleased event | T2 |
| M3 | the first attempt's stamp isn't written back | T3, T4, T5 |
| M4 | `_delayed_check` has no guard | T3 (3 requests) |
| M5 | the sweep doesn't skip a polling chain | T5 |
| M6 | the sweep doesn't register an absent key | T6 |
| M7 | the `_delayed_check` guard applies to every attempt | T3, T4, T5, T6 |
| M8 | the sweep's release test is inverted | T2, T6 |

- **M4 survived the first draft of T3.** That draft made the page publish at its second request
  (`side_effect=[None, print]`), so a second chain's request was indistinguishable from a retry.
  T3 now publishes by the clock (at 12:31:00), and M4 dies with 3 requests against 2.
- The 110 existing tests of `tests/test_economic_calendar.py`, `tests/test_wp10_fix_c_esnq.py` and
  `tests/test_scheduler.py` pass under the planned P1 code (`110 passed`). So P1's red commit only
  adds tests; no existing assert changes.

### N25. Revision `0049`, drafted and run on SQLite (measured 2026-10-04, scratch files)

- A draft of the revision (`rev0049_draft.py`) and nine tests (`test_p3_scratch.py`) ran in the
  scratchpad against the in-memory SQLite store the `bd_session` fixture builds: `9 passed`.
- **`sa.table()` doesn't work here; the revision needs a real `sa.Table`.** The first run failed
  with `no such table: booksmart_data.news_items`. The test backend folds the schema away through
  `schema_translate_map` (`core/booksmart_data.py:101-103`), and SQLAlchemy applies that map only
  to objects with `_use_schema_map`, which a lightweight `TableClause` doesn't have. A `Table` in a
  private `MetaData()` translates on SQLite and keeps the schema on Postgres.
- The test drives `upgrade()` and `downgrade()` through `conn.run_sync` with `op.get_bind` patched
  to the test connection, seeds rows through `upsert_news_item`, and asserts on the rows read back.
- A guard added to the draft: before the first write, the revision checks that every row's
  `natural_key` starts with that row's own `date|HH:MM|`, and raises if one doesn't. All 75 stored
  rows satisfy it (N9). Alembic runs the chain in one transaction (`alembic/env.py:75-76`), so a
  raise leaves the table as it was and stops the deploy before the recreate.

| Mutant | What is broken | Tests that fail |
|---|---|---|
| MM1 | a fixed 4 hours in place of the zone | winter, downgrade round trip |
| MM2 | `natural_key` not rewritten | summer, winter, date change, corrected fetch, same-name pair, round trip |
| MM3 | payload not rewritten | summer, date change, corrected fetch |
| MM4 | the `kind` filter dropped | headline and timeless release left alone |
| MM5 | upgrade walks newest first | same-name pair, round trip (unique index) |
| MM6 | downgrade walks oldest first | round trip (unique index) |
| MM7 | the key guard removed | refuses a key that doesn't carry its row's time |

- **Not evidenced on Postgres.** SQLite returns naive datetimes and stores JSON as text; the
  production path is asyncpg with `timestamptz` and `JSONB` through alembic's own engine
  (`alembic/env.py:81-87`, which doesn't carry the application's JSON serializer). The payload's
  nine keys hold strings, an integer and nulls (N9), which the default serializer handles. The
  plan closes this with a rehearsal the caller runs: `scripts/test_migrations_timescale.ps1`
  already seeds rows for `0037` between its downgrade and its second upgrade (`:355-377`, `:509`,
  `:527`); P3 adds two seeded `news_items` rows and an assert that they moved. The seed uses
  `jsonb_build_object`, because PowerShell 5.1 strips embedded double quotes from a native argument
  (the script's own note at `:73-77`).
- No existing test covers a data migration's rows (`0026` has none); the schema tests patch `op`.

### N26. The posted-key conversion, drafted and run (measured 2026-10-04, scratch files)

- Exact form of N11. A class method `_true_time_key(late_key)` splits the key at its first two `|`,
  reads `date` and `HH:MM` as UTC, converts to `_ET` and writes that wall time back; a key with
  fewer than three parts or an unparseable time is returned as it is. `_load_state` adds the twin
  of every loaded key when the file's `key_times` isn't `"utc"`. `_save_state` writes
  `"key_times": "utc"`. `_STATE_VERSION` stays 1.
- Six tests in the scratchpad (`test_p3s_scratch.py`), seam `mark_actual_posted` and
  `is_actual_posted` (the first is the gate `_broadcast_macro_actual_update` posts through,
  `main.py:4473-4483`) and the saved file. Unchanged source: 5 fail, 1 passes. Planned code
  (`p3s_plugin.py`): `6 passed`.
- The one that passes before and after is `test_the_late_key_is_kept_for_an_image_that_still_reads_late_times`.
  It is the control for the rollback property; mutant S2 is what shows it isn't decoration.

| Mutant | What is broken | Tests that fail |
|---|---|---|
| S1 | no conversion at load | five: late time, winter, day before, saved file, key without a time |
| S2 | the twins replace the late keys | the late key is kept |
| S3 | the marker isn't written | a saved file is not shifted a second time |
| S4 | the marker is ignored at load | a saved file is not shifted a second time |
| S5 | a fixed 4 hours in place of the zone | a winter key moves five hours |
| S6 | no guard for a key without a time | a key without a time does not stop the others |

- **A rolled-back image drops the marker**, because its `_save_state` writes four fields only
  (`calendar.py:307-312`). That is the wanted behaviour: it may have added late keys, and the next
  roll forward has to convert them. The cost is that already-corrected keys get a second twin one
  offset earlier. Such a twin silences a release only if a release of the same name and country
  sits exactly one offset earlier, and N9 found 0 such pairs among 75 rows. Goes in Risks.
- The existing state tests (`tests/test_economic_calendar.py:715-743`) assert through
  `has_weekly_posted` and `is_actual_posted`, never on the file's fields, so the new field breaks
  none of them.
- **Where the new tests go.** P1's six tests and these six go into two new files,
  `tests/test_calendar_actual_capture.py` and `tests/test_calendar_posted_state.py`. A new file is
  a whole-file write for the implementer with no anchor to find, and
  `tests/test_economic_calendar.py` imports neither `asyncio` nor `json` (`:5-16`). P2's red edits
  stay in the existing file because they change asserts that live there.

### N27. The frontend reads for P4 and P5 (mechanism, read 2026-10-04 at `6733c62d`)

- **Path correction to N22.** The pins overlay is `frontend/src/features/chart/overlays/pins.ts`.
  `frontend/src/features/chart/engine/` holds `types.ts`, `ChartEngine.ts` and their tests only.
- **The stored settings version is 4 today.** `overlaySettings.ts:149` `OVERLAY_DEFAULTS_REV = 3`,
  `:158` `OVERLAY_SCHEMA_REV = 1`, `:165` `OVERLAY_STORE_VERSION` is their sum. The persist store
  (`bs.overlaySettings.v1`) runs `migrateOverlaySettings` only when the stored version differs, and
  that maps each product through `withOverlayDefaults` (`:344-356`). So a new top-level field
  reaches a stored blob by `OVERLAY_SCHEMA_REV` 1 to 2 (store version 5), with no
  `OVERLAY_DEFAULTS_REV` bump, so no stored `cob` or `lqm` choice is re-based (`:152`,
  `LQM_REBASE_REV`). The settings-sync server blob takes the same coercion
  (`services/settingsSync.ts:134`).
- **When the two keys landed** (`git log -S`): `pinsGear.news` in `518f936d` (2026-08-31),
  `OVERLAY_SCHEMA_REV = 1` in `332c5d69` (2026-09-21). A browser that loaded since 2026-09-21 ran
  the version-4 migration and holds `pinsGear.news`, true unless it was unticked.
- **P4's carry-over read.** The new top-level `news` is filled as
  `bool(p.news, bool(<stored pinsGear.news>, d.news))`. Once `news` leaves the `PinsGear` type the
  stored value is read through an untyped view of `partial.pinsGear`. The field-by-field gear
  rebuild (`:300-311`) then drops the old key by not naming it.
- **P4's touch points**, design A of N22 unchanged:
  - `overlaySettings.ts`: `PinsGear.news` removed (`:98-111`), `ProductOverlaySettings.news` added,
    `OVERLAY_DEFAULTS` (`:167-191`), `withOverlayDefaults` (`:228-323`), `OVERLAY_SCHEMA_REV`.
  - `engine/types.ts:224-240`: `OverlayFlags.news` and `defaultOverlayFlags`. One flag per master
    toggle is the existing convention, pinned by `overlaySettings.test.ts:152-159`.
  - `useOverlayData.ts:944-953`: `setOverlayFlags` gains `news: settings.news`.
  - `overlays/pins.ts:140-165`: the early `if (!dc.ov.pins) return;` becomes two gates, the price
    pins and bias capsules on `dc.ov.pins`, the tablets on `dc.ov.news`.
  - `OverlayPopover.tsx`: `MasterKey` (`:33`) gains `'news'`, `RowDef.gear` (`:35-40`) becomes
    optional, `ROWS` (`:45-54`) gains a ninth row with no gear, the gear button (`:119-140`) renders
    only when the row has one, and the `ping-nws` check (`:357-408`) is removed.
    `ROWS.find((r) => r.gear === gearKey)` at `:103` stays safe: `undefined === null` is false.
- **Asserts P4's red commit changes**: `overlaySettings.test.ts:152-159` (mirror gains `news`),
  `:200-214` and `:216-224` (the gear-key tests become top-level tests, with a stored
  `pinsGear.news === false` carried over); `OverlayPopover.test.tsx:17-40` (eight rows become
  nine), `:184-196` (`toHaveLength(6)` becomes 5), `:198-210` (the News toggle writes
  `settings.news`); `overlays/draw.test.ts:879-883` (pins off must still draw a tablet) and `:2262`.
- **Arrange-only follow-ups**, no assert change: the `pinsGear()` helper at `draw.test.ts:356-362`
  and three literal gears at `:2000`, `:2020`, `:2046` drop `news: true`; `drawNews`'s `ov`
  parameter takes `Partial<OverlayFlags>`; `ChartEngine.test.ts:717-723` `flags()` gains `news`.
- **P5's touch points**: `overlays/data.ts:173-188` (`NewsPinLive` gains the impact),
  `useOverlayData.ts:281-320` (`applyNewsState` reads `raw.impact`), `overlays/pins.ts` `newsGroups`
  (`:637-686`, lead order), `drawNewsPins` (`:505-600`, the lesser mark), `newsStateAt`,
  `markerCardContent.ts:230` (the `'High'` literal and its comment),
  `types/events.ts:544` (doc comment), `news/store.py:305-316` (the wire row has no `impact`).

### N28. P4 and P5 settled in exact form; the rehearsal edit (reasoned 2026-10-04, from the N27 reads)

- **P1's tests don't depend on P2's parse.** `test_p1_scratch.py` patches `_fetch_ff_xml` and
  `_scrape_event_page` and hands the calendar events that already carry a UTC `event_time`. So the
  order P2, P3, P1 (N5) is an operational constraint, not a test dependency. The red state of the
  P1 tests on top of P2's behaviour was not measured at the time of this note.
- **P4's red edits at the draw seam** (`overlays/draw.test.ts`):
  - `:879-883` becomes one test with three asserts: news off through the flags draws 0 corners,
    the pins master off still draws 4 corners, and the view cull still draws 0. Red today on the
    second assert, because `if (!dc.ov.pins) return;` at the top of `draw` stops the tablets.
  - `:2261-2263` becomes `withHits({ pins: true, news: false })` expecting 0 hits. Red today,
    because the tablet reads `gear.news` and the flag doesn't exist.
  - Mutants for the green commit: (a) tablets still gated on `dc.ov.pins`; (b) tablets not gated on
    `dc.ov.news`. Each must be killed by one of the two tests above.
- **The red frontend commit doesn't type-check, by design.** It names `OverlayFlags.news` before
  the type carries it. `vitest` strips types, so the file-scoped run still gives the red. `npx tsc
  -b` is the caller's gate and runs after the green commit. The steps say this to the implementer.
- **The `OVERLAY_SCHEMA_REV` bump is load-bearing.** Without it a stored version-4 blob rehydrates
  through zustand's shallow merge with `news` undefined, the flag is falsy and no tablet draws for
  that browser. A persistence test seeded at the literal version 4 pins it
  (`overlaySettings.test.ts`, beside `:308-317`, using the file's `seed` and `rehydrate` helpers).
- **The carry-over line**, placed after `vol` in `withOverlayDefaults`:
  `news: bool(p.news, bool((partial.pinsGear as unknown as Record<string, unknown> | undefined)?.news, d.news)),`
  The mirror test at `overlaySettings.test.ts:152-159` gains `news: d.news`, and the two gear-key
  tests at `:200-224` are replaced by top-level `news` tests.
- **If the operator rules for a P4 candidate other than design A**, the P4 steps don't apply as
  written. "No change" needs no step. "Flip the pins default" needs a different step set
  (an `OVERLAY_DEFAULTS_REV` bump, which re-bases stored choices). That goes under OPEN.
- **P5's frontend form, locked for the operator's eye.**
  - `NewsPinLive` gains `medium?: true`, set by `applyNewsState` only when the wire row's
    `impact === 2`, through a conditional spread. Every existing literal and every whole-object
    `toEqual` stays untouched, and a new page against an old server (no `impact` on the wire)
    treats every release as High.
  - `NewsState` gains `'unwatched'`; `newsStateAt` returns it first for `p.medium === true`. A
    Medium release has no actual sweep (S41), so "awaiting print" and "no print recorded" would
    both be false statements about it.
  - **The lesser mark**: a hollow tablet 11 wide by 8 tall (`NEWS_H_LESSER = 8`), bottom-aligned
    with the capsule row (`top = H - padB + BIAS_ROW.offset + BIAS_H - NEWS_H_LESSER`), ground fill
    at `BIAS_GROUND_ALPHA` with the `C.mid` outline, no glyph, no root stub at rest. The hover rule,
    the `xN` badge and the `pushHit` are kept. Nothing draws when a capsule covers it; the release
    still rides on the capsule's card. `tabletPath` gains a height parameter. No colour is used.
  - **Lead rank**: High econ 0, headline 1, Medium econ 2. So a lesser mark is a group holding
    only Medium releases, and a Medium release that shares a bar with a High one joins its card.
  - **Card**: first row `USD · Medium`, then the forecast and previous row, and no "awaiting
    print" or "no print recorded" row.
- **P5's backend test facts.** The `_econ` helper in `tests/test_news_store_readers.py` hard-codes
  `impact="3",` and becomes `impact=kw.pop("impact", "3"),`. The wire-shape test (`:95-115`) gains
  `"impact": 3`. `NewsStoreReader.get_upcoming` and `get_today` (`store.py:410-461`) select every
  econ row today, so each needs `NewsItemModel.impact == "3"` and a red test that a Medium row is
  left out; those two readers feed the CAUTION line and the brief context.
- **The rehearsal edit for `scripts/test_migrations_timescale.ps1`.** A `$seed0049` that inserts
  two `booksmart_data.news_items` rows while the chain sits at `0021` (the table is created by
  `0020`), one summer (`2026-10-02|16:30|USD|non-farm employment change`) and one winter
  (`2026-02-19|18:30|USD|unemployment claims`), each with a JSONB payload built by
  `jsonb_build_object`; and an `Assert-0049MovedRows` after the second `upgrade head` that reads
  `natural_key`, `to_char(event_time AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI')` and the payload's
  `event_date` and `event_time`, and expects `13:30` and `12:30`. No nullable column goes into the
  concatenation, because one NULL blanks the line.
- **The rehearsal was not run by this plan.** The planner's rules forbid running a migration, and
  the revision file doesn't exist in the tree. So the Postgres path of `0049` (asyncpg,
  `timestamptz`, JSONB through alembic's connection) is not evidenced, and the caller's rehearsal
  run is the check that closes it. It is a step, and it is listed under Risks.

### N29. Frontend baselines, the evening backstop, the straggler query (measured 2026-10-04, `6733c62d`)

- **Frontend baselines**, each run from `frontend/` as `npx vitest run <file>`, each about 5 s of
  wall time (vitest's own duration 2.1 to 3.1 s), so inside the implementer's 30 s cap:

  | file | passed |
  |---|---|
  | `src/store/overlaySettings.test.ts` | 38 |
  | `src/features/chart/OverlayPopover.test.tsx` | 24 |
  | `src/features/chart/overlays/draw.test.ts` | 147 |
  | `src/features/chart/markerCardContent.test.ts` | 90 |
  | `src/features/chart/useOverlayData.test.ts` | 23 |
  | `src/features/chart/engine/ChartEngine.test.ts` | 153 |
  | `src/services/settingsSync.test.ts` | 29 |
  | `src/services/mock/fixtures/contract.test.ts` | 72 |

  `npx vitest run --root <frontend>` from the repo root fails on every file ("Cannot find package
  'jsdom'"), so the steps tell the implementer to run from `frontend/`. `git status --short` after
  the runs showed the same 28 lines as before them.
- **P1's tests on top of P2's behaviour** (closes the gap N28 left): the scratch P1 file with the
  P2 plugin gives 5 failed and 2 passed (T1 to T5 red, T6 green); with both plugins all pass. So
  the P1 red commit fails for the same reason whether or not P2 is already in.
- **T7 added, and the P1 table re-run with seven tests.** T7 is
  `test_the_next_refresh_captures_an_evening_print_no_sweep_follows`: a 19:00 UTC release whose
  check gives up, then the 00:05 UTC refresh, then the print. Unchanged source: 5 failed, 2 passed
  (T6 and T7). Planned code: 7 passed. Mutants: M1 kills T1 to T7; M2 kills T2; M3 kills T3, T4,
  T5; M4 kills T3; M5 kills T5; M6 kills T6; M7 kills T3, T4, T5, T6; M8 kills T2, T6. T7 is a
  control (green before and after) and is killed by M1 only.
- **The backstop for a release after the last sweep slot is the next refresh, so no sweep slot is
  added** (mechanism). Once `event_date` is the true UTC date, a release after 18:15 UTC has no
  sweep slot behind it: the slots are hours 0, 6, 12, 18 at minute 15 on the release day
  (`main.py:4528`), and `get_upcoming` returns future events only (`calendar.py:672-683`). But
  every refresh clears `_events` and `_pending_checks` (`calendar.py:324-325`), and
  `_schedule_upcoming_checks` gives every past event with no in-memory actual a zero-delay check
  (`calendar.py:522-538`). The broadcaster's daily refresh runs at 00:05 UTC
  (`main.py:52-65`, `:113-130`: GC 5, ES 13, NQ 21 minutes past midnight), and a boot refresh does
  the same. T7 pins it. Side effect, which is today's behaviour and not new: each refresh requests
  the event page of every past release of the feed week that has no in-memory actual.
- **The order claim, checked.** P2 and P3 without P1 leave an evening release captured at the next
  00:05 refresh, which is no later than today. So P1 is never needed ahead of P2, and the order
  P2, P3, P1 stands. The recommendation for the caller is one image carrying all three.
- **The straggler query, validated** (read-only `psql`, 2026-10-04T17:14:41Z). A straggler is a row
  an old-image process inserts under a late key after the migration ran. The pair query joins
  `news_items` to itself on `kind = 'econ_event'`, different ids, equal `substr(natural_key, 18)`
  (country and name), and `late.event_time = ((fixed.event_time at time zone 'UTC') at time zone
  'America/New_York')`. On the live store it returns 0 pairs (75 econ rows, `max(id)` 3665). On a
  synthetic CTE holding one summer pair and one winter pair it returns 2, so the zero is a real
  zero and not a blind query.
- **The discriminator is the id, not a timestamp.** `fetched_at` is refreshed by every upsert, so
  it can't date an insert; `id` is `Identity always`. The caller records `max(id)` before the
  deploy, and a straggler is a `late` row of a pair with `id` above it.
- **The second post-deploy query**: every econ row's `natural_key` starts with its own
  `event_time` rendered as `YYYY-MM-DD|HH24:MI` in UTC. Healthy result: 0 rows that don't.
- **The remedy, finished and unapplied**: carry `actual` from the late row to the fixed row where
  the fixed row has none, then delete the late row. It runs before any downgrade, because a
  downgrade with a straggler present stops on the unique index.
- **The deploy-time rule.** An old-image process writes an econ row only at a refresh or when a
  check records an actual. So the deploy doesn't start within ten minutes before 00:05, 00:13 or
  00:21 UTC, nor, on a release day, within about 21 minutes after a sweep slot (00:15, 06:15,
  12:15, 18:15 UTC), nor within 21 minutes after a release.
- **The P2 test edits, on a scratch copy.** A copy of `tests/test_economic_calendar.py` took the
  seven planned edits; every find text matched exactly once. The mutants are G1 (the timed site
  still reads New York), G2 (the All Day and Tentative sentinel still reads New York), G3 (the
  unreadable-time sentinel still reads New York), G4 (the twin key from the New York date), G5
  (the lookup date still through `_ET`), G6 (`_persist_events` without the sibling guard).
- **The first dry run of that copy is void.** It reported 50 failed, 13 passed, 16 errors on the
  unchanged source, with unrelated classes failing (`TestBreakingNewsFiltering`,
  `TestFetchFFXMLRetry`). A file outside the repo doesn't pick up `pyproject.toml`, so
  `asyncio_mode = "auto"` was off and every async test failed. The counts are a harness fault, not
  a finding. The re-run with the repo's config is recorded in the next note.

### N30. The P2 test edits, run (measured 2026-10-04T17:25Z, `6733c62d`, scratch copy outside the tree)

Command shape: `python -m pytest <scratch copy> -q -c <repo>/pyproject.toml --rootdir <repo>
-p no:cacheprovider -p conftest`, with `PYTHONPATH` holding `src`, the scratchpad and `tests`.
The copy holds 79 tests (78 plus `test_unreadable_time`).

Five tests of `TestEventPageHistoryRow` fail in every arm, the planned code included. They read
`FIXTURES = Path(__file__).parent / "fixtures"` (`tests/test_economic_calendar.py:1861`), which a
copy outside `tests/` can't reach. They are a fault of the copy's location and are left out of
every count below. In the repo the file sits beside its fixtures.

| arm | failed (of 79, harness five excluded) | which |
|---|---|---|
| unchanged source, edited tests (the red) | 13 | 9 in `TestFFToUTC`; `test_a_tentative_event_that_gets_a_time_moves_its_row`; `test_a_tentative_event_moves_on_the_feeds_date_not_new_yorks`; `test_a_tentative_event_still_moves_when_ff_stopped_listing_it`; `test_a_release_early_in_the_utc_day_is_matched_on_the_feeds_date` |
| planned P2 code (the green) | 0 | |
| G1, timed site on New York | 5 | `test_standard_pm_time`, `test_standard_am_time`, `test_12pm_noon`, `test_12am_midnight`, `test_winter_time_offset` |
| G2: All Day and Tentative on New York | 3 | `test_all_day_event`, `test_tentative_time`, `test_empty_time` |
| G3, unreadable time on New York | 1 | `test_unreadable_time` |
| G4, twin key from the New York date | 1 | `test_a_tentative_event_moves_on_the_feeds_date_not_new_yorks` |
| G5, lookup date still through New York | 1 | `test_a_release_early_in_the_utc_day_is_matched_on_the_feeds_date` |
| G6, no sibling guard | 2 that matter | `test_a_sentinel_sibling_is_not_stolen_by_a_timed_event[AD-first]`, `test_the_single_event_persist_also_respects_a_live_sibling` |

- So the red commit of P2 is expected to read **13 failed, 66 passed** in the repo, and the green
  commit **79 passed**. Both are predictions from the scratch copy, to be confirmed by the
  implementer's own run; the 13 is the number the step states.
- The two sibling tests are green on the unchanged source with the edited key. That green is
  vacuous there: the old twin key is `04:00` and the sibling sits at `00:00`, so nothing reaches
  for it. After the green commit G6 kills them, so they pin the guard again.
- G6 in the scratch plugin is a rewrite of `_persist_events` with no per-event `try`, so it also
  failed `test_one_failing_event_does_not_abort_the_rest` and
  `test_store_outage_still_leaves_actual_checks_scheduled`. Those two kills belong to the
  rewrite's shape. In the steps G6 is the one-line source edit
  `supersedes_natural_key=twin,` and its expected kills are the two named in the table.
- `[timed-first]` survives G6: the timed event is stored before the sentinel exists, so there is
  nothing to take. Pre-existing, and not a gap of this plan.

### N31. The three new test files and the revision in their repo form (measured 2026-10-04, `6733c62d`)

Stamps 17:38:27Z and 17:39:43Z. The scratch drafts of N24 to N26 were rewritten as the files the
steps embed: `tests/test_migration_0049.py`, `alembic/versions/0049_news_items_event_time_utc.py`,
`tests/test_calendar_posted_state.py` and `tests/test_calendar_actual_capture.py`. They sit in the
session scratchpad under `p3repo\`, laid out as in the repo, and ran with the repo's
`pyproject.toml` and `tests/conftest.py`.

| what | unchanged source | planned code | wall time |
|---|---|---|---|
| migration tests, revision file absent | 9 failed, each `FileNotFoundError` on the revision's path | | 2.6 s |
| migration tests, revision present | | 9 passed | 1.7 s |
| posted-state tests | 5 failed, 1 passed | 6 passed | about 3 s |
| actual-capture tests | 5 failed, 2 passed (T6, T7) | 7 passed | 7.9 s and 5.4 s |

- MM1 to MM7 were re-run as edits to the revision's source, one at a time, and the kills are the
  table of N25: MM1 winter and round trip; MM2 summer, winter, date change, corrected fetch,
  same-name pair, round trip; MM3 summer, date change, corrected fetch; MM4 headline and timeless;
  MM5 same-name pair and round trip; MM6 round trip; MM7 the refusal.
- `python -m ruff check --no-cache` with the repo's configuration on the four files:
  `All checks passed!`.
- The repo's `tests/test_economic_calendar.py`, `tests/test_wp10_fix_c_esnq.py` and
  `tests/test_scheduler.py` under the planned state code: `110 passed`. The edited calendar test
  copy under the planned P2 and P1 code together: 74 passed plus the five location-bound failures
  of N30, so the file is expected to read 79 passed after P1's green as well.
- `Bash` returned nothing for a chained `git rev-parse HEAD` at about 17:36Z. The command was
  re-run in PowerShell, and every later command of this run went through PowerShell.
- `git status --short` stayed at 28 lines.

### N32. The steps' own text, parsed and run (measured 2026-10-04, `6733c62d`)

- **The instrument.** A scratch harness outside the tree (`nmharness\harness.py` in the session
  scratchpad) reads this file, takes every **Edit**, **Replace all**, **New file** and **Mutant**
  block of `## Steps`, applies them to copies of the repo's files, and runs the named tests
  against the copies. So what is measured is the literal find and replace text an implementer
  receives, not a draft beside it. A find text that doesn't match the stated number of times stops
  the harness. A `sys.meta_path` plugin loads `booksmart.news.calendar` from the patched copy, and
  a run counts only if its output names that copy. Command:
  `python <scratchpad>\nmharness\harness.py <repo> <stage>`, stages `p2`, `p3mig`, `p3state`,
  `p1`, `match`. Tests run with the repo's `pyproject.toml` and `tests/conftest.py`, from the repo
  root. `git status --short` read 28 lines before and after each run.
- **Two faults of the harness, found and fixed before any count was kept.** A first run reported
  14 failures for the P2 red: `test_the_profiles_still_map_to_the_flag_main_passes` reads
  `config/profiles/gc.yaml` relative to the working directory and the run started elsewhere; the
  runs now start at the repo root. And `-q` hides pytest's header, so the proof line moved to the
  terminal summary.
- **P2, run ended 17:55:21Z.** The test file after edits 2.1-a to 2.1-g equals the scratch copy of
  N30 byte for byte. Red on the unchanged source: `13 failed, 66 passed`, the 13 of N30. Green:
  `79 passed`. Under the P2 source the other files keep their baselines (24, 16, 17, 16, 15, 88).
  Ruff: `All checks passed!`. Kills: G1 five, G2 three, G3 one, G4 one, G5 one, G6 two, each the
  tests the table of step 2.3 names. This run includes the five `TestEventPageHistoryRow` tests
  that N30 had to leave out, because the harness copies the two fixtures; premises 15 to 17 now
  rest on all 79.
- **P3, the revision, 18:03:14Z.** Red with no revision file: `9 failed`. Green: `9 passed`. Ruff
  clean. MM1 kills 2, MM2 6, MM3 3, MM4 1, MM5 2, MM6 1, MM7 1, each the tests the table of step
  3.3 names. MM1 is written in the step as a single line (`__import__("datetime").timedelta`), so
  the mutant needs no second edit for an import; it was re-measured in that form. The two New
  file blocks equal the scratch files of N31.
- **P3, the posted keys, 18:04:59Z.** Red on the P2 source: `5 failed, 1 passed`. Green:
  `6 passed`; `tests/test_economic_calendar.py` 79, `tests/test_wp10_fix_c_esnq.py` 17,
  `tests/test_scheduler.py` 15. Ruff clean. S1 kills 5, S2 to S6 one each, as the table of step
  3.6 names. `_STATE_KEY_TIMES` is a class attribute in the step, where the scratch draft of N26
  used a module constant; the counts are the same.
- **The rehearsal script, 18:08:11Z.** The three edits of step 3.7 each match once.
  `git diff --no-index --ignore-cr-at-eol --numstat` between the repo file and the patched copy:
  17 added, 0 removed. `Parser.ParseFile` on the patched copy: 0 errors (the repo file: 0).
- **Line endings.** `git ls-files --eol` reads `i/lf w/crlf` for `calendar.py`,
  `tests/test_economic_calendar.py`, the rehearsal script and `0048`. The working copies are CRLF
  and the index is LF, so the harness normalises before it matches, and a new file written with
  LF is normalised by git at the add.

### N33. The store checks of steps 3.8 to 3.10, and the rehearsal's SQL (measured 2026-10-04, read-only `psql`)

Stamps 17:56:34Z, 18:01:17Z and 18:08:29Z. Every statement is a `select` or an `explain` without
`analyze`, which plans a statement and doesn't run it. `max(id)` and the count read `3665|75`
before and after.

- **The live database is at `0048`**: `select version_num from alembic_version;` prints `0048`
  (the table is in `public`).
- **First store query** (key head, payload date and payload time each equal the row's own
  `event_time`): 0 of 75. Two controls, each the same test with a truncated format: payload time
  against `HH24` only flags 75, payload date against `YYYY-MM` only flags 75. An earlier form
  without the payload terms also read 0, with a control at 75. No econ row has a null payload or a
  null `event_time` (0, 0 of 75). The query reads 0 before the migration as well as after it, so
  it checks that the three fields moved together and doesn't show that they moved.
- **Second store query** (the pair query of N29): 0.
- **The three NFP rows** (ids 3481 to 3483) read `16:30` in `event_time`, in the key, and in the
  payload.
- **The remedy's two statements plan cleanly**: `explain update ... from ...` and
  `explain delete ... using ...`, each with `late.id > 3665`, return a plan (a hash join on the
  key tail and the shifted time). Neither was executed.
- **The rehearsal's seed and assert parse on Postgres.** `explain` of the `$seed0049` insert,
  passed through PowerShell 5.1 and `docker ... psql -c` as the script passes it, returns
  `Insert on news_items` over a two-row `Values Scan`; nothing was inserted. The assert's `SELECT`
  over two synthetic rows returns exactly the two strings `Assert-0049MovedRows` compares against,
  and over the live table it returns rows of the same shape.
- What stays unmeasured: the revision's own statements on Postgres (the select, the 75 updates,
  JSONB in and out through alembic's connection). That needs the revision file in the tree and a
  throwaway database, which is the rehearsal of step 3.7.

### N34. P1's steps run from their own text; contract check 8 reworded (measured 2026-10-04, `6733c62d`)

- **P1, harness run 18:11:10Z to 18:12:11Z.** Red on the source as P2 and P3 leave it:
  `5 failed, 2 passed` (T1 to T5 fail; T6 and T7 pass). Green: `7 passed`. Under the P1 source:
  `tests/test_economic_calendar.py` 79, `tests/test_calendar_posted_state.py` 6,
  `tests/test_wp10_fix_c_esnq.py` 17, `tests/test_scheduler.py` 15. Ruff clean. Kills: M1 all
  seven, M2 T2, M3 T3 T4 T5, M4 T3, M5 T5, M6 T6, M7 T3 T4 T5 T6, M8 T2 T6, which is the table of
  step 1.3. The New file block equals the scratch file of N31.
- **Every Edit block in `## Steps` at this point matches in order**: 7 in
  `tests/test_economic_calendar.py`, 21 in `src/booksmart/news/calendar.py` (2.2, then 3.5, then
  1.2), 3 in `scripts/test_migrations_timescale.ps1`.
- **Contract check 8 was reworded in this run, before any freeze.** It read "within two minutes
  of its release time". That promised something the code doesn't control: how fast the feed's
  page carries a print, which this run measured on one release. The check now reads on the two
  things P1 does control: a `Calendar actual recorded` line inside the 20-minute budget plus one
  minute, and no `Actual check timed out` line inside the first 20 minutes. The old code logged
  that timeout at the sweep before the release or ten seconds after it (N24), so its absence is
  what separates the two behaviours.

### N35. P4 run from its own text: red, green, eleven mutants, types and lint (measured 2026-10-04, `6733c62d`)

Every run below reads the plan's own blocks and patches copies outside the tree. Nothing under
`frontend/` was written.

- **The instrument.** `nmharness/vitest.swap.config.mjs` in the session scratchpad imports the
  frontend's own `vitest.config.ts` and adds one `load` hook that serves a patched copy of a file
  when one exists in the directory `NM_FE_SWAP` names. It prints `nm-swap <path>` per served
  file, and the harness refuses a run whose expected line is missing. Control, with no swap
  directory: `src/store/overlaySettings.test.ts` 38 passed, the N29 baseline.
- **`match`, 18:37Z.** 109 blocks parsed. Every Edit block of 4.1 and 4.2 matched its file in
  plan order: 3 in `overlaySettings.test.ts`, 4 in `OverlayPopover.test.tsx`, 6 in `draw.test.ts`
  (the Replace all matched 3 times), 1 in `useOverlayData.hydrate.test.tsx`, 8 in
  `overlaySettings.ts`, 2 in `engine/types.ts`, 1 in `useOverlayData.ts`, 2 in `overlays/pins.ts`,
  8 in `OverlayPopover.tsx`, 1 in `ChartEngine.test.ts`.
- **Red, 18:38:30Z, edited tests on the unchanged source.** `overlaySettings.test.ts`
  `5 failed | 36 passed (41)`; `OverlayPopover.test.tsx` `3 failed | 21 passed (24)`;
  `draw.test.ts` `3 failed | 145 passed (148)`; `useOverlayData.hydrate.test.tsx`
  `1 failed | 54 passed (55)`. The twelve failing names are the twelve step 4.1 lists.
- **Green, 18:38:58Z.** 41, 24, 148 and 55 passed; `ChartEngine.test.ts` 153 and
  `settingsSync.test.ts` 29, both unchanged from their baselines.
- **Mutants, 18:40:03Z, the four P4 test files per mutant (268 tests).** F1 2 failed, F2 2, F3 1,
  F4 1, F5 1, F6 1, F7 1, F8 5, F9 49, F10 1, F11 1. The failing names are the table of step
  4.3. F8's fifth is the popover's News row test. F9's 49 are 2 in the settings file and 47 in
  `draw.test.ts`, because that file's `dc()` helper spreads `defaultOverlayFlags()`.
- **F4 is killed by a test P4 doesn't add**: `ov.pins=false` with one absorption pin expects no
  rectangle. It existed before, and it is what pins the block gate once the early return is gone.
- **Types, 18:41:17Z.** `nmharness/tscheck.mjs` builds the `tsconfig.app.json` program (466 root
  files, TypeScript 6.0.3) through the compiler API with the same swap. Unchanged tree: 0
  diagnostics. Red tree: 16, all `news` missing from `ProductOverlaySettings`, `OverlayFlags` or
  their partials, in the four test files. Green tree: 0. This is the app project of `tsc -b`
  and not `tsc -b` itself: `tsconfig.node.json` is not in it, and P4 touches nothing it covers.
- **Which arrange follow-ups the types force, 18:43:07Z.** Green without the 4.2-f edits: 2
  diagnostics, `ChartEngine.test.ts:717` `TS2322` and `draw.test.ts:362` `TS2353`. So 4.2-f1 and
  4.2-f3 are forced, and 4.2-f2 is not: its three literals carry a dead `news: true` and raise no
  error.
- **Lint.** `npx eslint --stdin --stdin-filename <path>` from `frontend/`, fed each of the ten
  patched files: exit 0 for all ten, as for the unchanged files. Positive control: a five-fault
  snippet under the same file name returns exit 1 with five errors, so the route does lint.
- **Wrong in N22 and N27, left standing there:** both cite `settingsSync.test.ts:102` and `:316`
  as places that follow the new field. A grep of that file for `news`, `pinsGear` and `vol`
  finds nothing, and its 29 tests pass unchanged under the green tree. P4 doesn't edit it.
- **Why the mirror test alone isn't red.** `toEqual` ignores a property whose value is
  `undefined`, so `news: d.news` passes on the unchanged source. The separate default test
  carries the red, and under F8 and F9 the mirror test does fail.
- **Bash ran nothing a second time, at about 18:44Z**: an append and a tail returned empty and
  the file was unchanged. This note went in through `Edit`.

### N36. The commit form, the commit gates, and P5's backend half run from its own text (measured 2026-10-04, `6733c62d`)

- **The commit form changed, and why.** Every commit step used to give one long `-m` paragraph.
  `scripts/hooks/commit_msg_check.py` refuses a body line past 72 (its rule 6), so each of those
  commits would have been refused. The reading rule now has the implementer write the step's
  `text` block to `commit-msg.txt` and pass it with `-F`, and each of the commit steps carries a
  wrapped block.
- **The gates, run on the plan's own text, 18:54:25Z and again 19:08:16Z** (the second run adds
  steps 5.1 and 5.2). The `hooks` stage of the scratch harness imports `commit_msg_check`,
  `comment_budget`, `test_hygiene` and `check_encoding` from the repo and feeds them each planned
  commit's message and its `git diff --no-index -U0` against the file before the step. Positive
  controls first: a wide body line returns rule 6, a four-line comment block returns a `block`
  violation, a literal sleep and a private assert return both findings, and a mojibake line
  returns 1. Then thirteen commits (2.1, 2.2, 3.1, 3.2, 3.4, 3.5, 3.7, 1.1, 1.2, 4.1, 4.2, 5.1,
  5.2): no message problem, no budget violation, no share over the cap, no hygiene finding, no
  mojibake and no new BOM. Subjects run 39 to 51 characters, summaries 27 to 39, and the widest
  body line is 67. The highest comment share is step 2.2 at 70% of 20 added lines; its net is 0,
  under the floor of 10 below which the share cap doesn't apply.
- **What this does not cover.** The hook's ruff step (the working tree's staged Python) and
  `contract_freeze.py` were not run through the harness. Ruff is run per stage on the patched
  files (N32, N34 and below); the contract gate has nothing to score until the block is dated.
- **`match`, then `p5be`, 19:04:00Z.** 130 blocks parsed. Every Edit block matched once, in plan
  order: 24 in `calendar.py` across P2, P3, P1 and P5, and 6 in `store.py`.
- **P5's backend red, on two bases** (the bare tree, and the tree after 2.2, 3.5 and 1.2):
  `tests/test_calendar_chart_medium.py` `5 failed, 2 passed`; `tests/test_news_store_readers.py`
  `1 failed, 15 passed`; `tests/test_news_store.py` `24 passed`. Same on both bases.
- **P5's backend green.** 7, 16, and 24 passed. `tests/test_economic_calendar.py` 78 on the bare
  tree and 79 after P2; `tests/test_wp10_fix_c_esnq.py` 17; `tests/websocket/test_news_state.py`
  16; `tests/test_scheduler.py` 15; after P3 and P1 also `tests/test_calendar_posted_state.py` 6
  and `tests/test_calendar_actual_capture.py` 7. Ruff `All checks passed!` on the patched files.
  No run took 9 s.
- **Mutants B1 to B9**, against the new file: 2, 1, 1, 1, 1, 1, 1, 2 and 3 failed, the names in
  the table of step 5.3. The first draft of B9's row said 2. The run said 3: the added level
  filter also drops the row with no level, so the `None` test fails with it. The table follows
  the run.
- **The level filter is a whitelist, `impact == "3"`.** It mirrors the in-memory rule
  `impact >= 3` and stays right if a Low row is ever stored. A "not Medium" filter was rejected:
  it would let any later level through to the CAUTION line. The cost is one arrange edit
  (5.1-b), because `tests/test_news_store.py` stores an event row with no level and reads it
  back through `NewsStoreReader`.
- **The store today, 19:08:14Z** (`select kind, impact, count(*) ... group by 1,2`):
  `econ_event` with `impact='3'` 75 rows, `headline` with a null `impact` 8 rows, and no other
  pair. So the whitelist drops no stored event row on the day it ships.
- **Which product runs which news mode** (grep of `config/profiles/*.yaml`, read only):
  `gc.yaml` `news: broadcast`, `es-draft.yaml` and `nq-draft.yaml` `news: fetch`. No profile says
  `off`, so `NewsStoreReader` (built only on the `off` arm, `main.py:3244-3258`) is constructed
  by no running product, and all three run `daily_refresh`.
- **The rollback hazard P5 adds.** An older image leaves the `impact='2'` rows in the store. Its
  `fetch_econ_events_between` sends them with no level, so the page draws them as High tablets.
  Its `NewsStoreReader` has no level filter, so a `news: off` product on that image would admit
  them to the CAUTION line and the brief context; none runs today. The remedy is a delete of
  the `kind='econ_event' and impact='2'` rows, which is the operator's, and a new image's next
  refresh restores them.
- **A re-rated release follows at the next refresh.** `impact` is in the store's mutable fields
  and the key is the release's identity, so a release the feed moves from Medium to High, or
  back, changes its stored level in place.

### N37. P5's frontend half run from its own text: red, green, fifteen mutants, types, lint and the commit gates (measured 2026-10-04, `6733c62d`)

Every run reads the plan's own blocks and patches copies outside the tree, through the swap
config of N35. Each stage ran on two bases: the bare tree, and the tree after P4's 4.1 and 4.2.

- **Baselines, 19:14:45Z, unchanged tree.** `useOverlayData.test.ts` 23 passed,
  `markerCardContent.test.ts` 90, `overlays/draw.test.ts` 147, `useMarkerInfo.test.tsx` 23.
- **A cold first run is close to the implementer's cap.** The first vitest run of that batch
  reported a duration of 25.82 s, of which 19.78 s was the environment. The runs after it took
  1.64 to 1.93 s. One sample. Cline kills a command at 30 s, so a first run it kills is rerun
  before anything is concluded from it (Risks).
- **`match`, 19:18:01Z.** 167 blocks parsed. Every Edit find matched once, in plan order, across
  P4 and P5 together: 11 edits in `draw.test.ts`, 12 in `overlays/pins.ts`, 2 in
  `useOverlayData.ts`, 2 in `overlays/data.ts`, and 1 each in `markerCardContent.ts`,
  `types/events.ts`, `useOverlayData.test.ts` and `markerCardContent.test.ts`.
- **Red, 19:18:01Z to 19:19:04Z, edited tests on the unchanged source.**
  `useOverlayData.test.ts` `1 failed | 23 passed (24)`; `markerCardContent.test.ts`
  `2 failed | 90 passed (92)`; `draw.test.ts` `6 failed | 149 passed (155)` on the bare tree and
  `6 failed | 150 passed (156)` after P4. The nine failing names are the nine step 5.4 lists.
  The two draw tests that pass in the red commit (hover centre, and a High release taking the
  bar) are controls: they hold before and after, and mutants L11 and L13 are what they catch.
- **Green.** 24, 92 and 155 passed (156 after P4); `useMarkerInfo.test.tsx` 23,
  `ChartEngine.test.ts` 153, `useOverlayData.hydrate.test.tsx` 54 (55 after P4), each unchanged
  from its baseline.
- **Mutants, 19:19:12Z to 19:21:09Z, the three P5 test files per mutant** (271 tests on the bare
  tree, 272 after P4). L1 1 failed, L2 3, L3 2 (one in the card file, one in the draw file), L4
  2, L5 1, L6 2, L7 1, L8 1, L9 2, L10 1, L11 2, L12 1, L13 2, L14 1, L15 1. Same on both bases.
  The failing names are the table of step 5.6, which was written before the run and did not
  need a correction.
- **Types, 19:21:16Z.** Red tree: 6 diagnostics on both bases, all `medium` missing from
  `NewsPinLive` or its partial (`TS2353` at `markerCardContent.test.ts:867`, `:876`, `:878` and
  `draw.test.ts:1136`, `:1322`; `TS2339` at `useOverlayData.test.ts:390`). Green tree: 0 on both
  bases. As in N35 this is the app project through the compiler API and not `tsc -b` itself.
- **Lint.** The eslint route of N35 over every patched file: exit 0 for the 8 files of the bare
  base and the 15 of the base after P4, as for the unchanged files.
- **The commit gates, 19:21:16Z to 19:24:15Z.** The `hooks` stage of N36 over fifteen commits
  now, 5.4 and 5.5 added: no message problem, no mojibake, and no new BOM. 5.4 has subject 53,
  summary 40, and widest body line 65; 5.5 has 52, 39, and 65. Across the fifteen, subjects run 39
  to 53 and summaries 27 to 40. The comment budget and the hygiene gate score Python only, so
  the frontend commits get the message and encoding checks and nothing else.
- **The spy gains `lineTos`, in the red commit.** The canvas spy of `draw.test.ts` kept every
  `moveTo` and only the last `lineTo` of a stroke, so the far edge of a mark could not be
  asserted, and a mutant that ignored the height (L5) would have lived. The three edits 5.4-c1 to
  c3 add a list and change no existing assert; the 147 existing tests pass with them.
- **The hit entry keeps its geometry for the lesser mark.** Same band centre and same radius as
  a tablet. A mark 8 pixels tall with a hit area sized to it would be hard to hover, and every
  band mark sharing one centre is what the existing hit tests pin.
- **The mock fixture is left alone.** `buildNewsState` sends no `impact`, so its rows draw as
  tablets, which is what the absent-level rule says they should. Its contract test checks the
  top-level keys only, and the mock is off the request path.
- **Two summary lines are edited because the change makes them false**: the `NewsPinLive` doc in
  `overlays/data.ts` (5.5-a1) and the `newsStateAt` doc in `overlays/pins.ts` (5.5-c3). The stale
  comment at `markerCardContent.test.ts:791` predates this task and is not touched.

### N38. The reads behind the operator's section and the Risks section (2026-10-04, `6733c62d`)

- **The earlier design, read at the source.** `tasks/news-mark-plan.md:604-610`: `PinsGear.news`,
  default true, "under the existing `pins` master, itself default-off", with "no
  `OVERLAY_DEFAULTS_REV` bump and no `OVERLAY_STORE_VERSION` change". Its DECIDED 5 (`:1010`) is
  marked as recommendations the operator ratified, and DECIDED 11 (`:1016`) as the earlier
  session's own. So cause 1 of the operator's question is that design working as written, and
  P4's design A supersedes DECIDED 5 and the store-version half of DECIDED 11. **This corrects
  N14**, which says P4 supersedes both in full: design A keeps "no `OVERLAY_DEFAULTS_REV` bump".
- **Opacity is taken on this chart.** `overlays/pins.ts:258` draws an invalidated signal at
  `INVALID_ALPHA`, and `:534` and `:544-546` draw a no-print tablet at the same value. That is the
  reason a faded full-size tablet was passed over as the lesser mark.
- **What a card lists.** `markerCardContent.ts:245-250`: a news card adds `+N more this bar` and
  one line per other release (time and name). `:197-208`: a bias card lists a covered release
  under `release this bar`. Neither line states a level, so a Medium release that shares a bar
  is named there without the word Medium.
- **No earlier week gets a Medium row.** `news/calendar.py:37`: the feed URL is the current
  week's file, and `daily_refresh` reads nothing else.
- **The mock's contract.** `services/mock/fixtures/contract.test.ts:43-45` compares
  `contract.events.NEWS_STATE` with `['events', 'headlines']` and reads no row field.
- **The order nobody ran.** The harness applies blocks in plan order, on these bases: the bare
  tree; P4 on the bare tree; P5's frontend on the bare tree and after P4; P5's backend on the
  bare tree and after 2.2, 3.5 and 1.2. P4 after P5, and P2, P3 or P1 after P5's backend half,
  were not run. `overlays/pins.ts` and `calendar.py` are each edited by two phases, so a find
  text can miss in an order that was not matched. The steps and the Risks section say so.
- **HEAD at 19:31:39Z** is still `6733c62d`, with 28 status lines, and
  `git diff --stat 6733c62d HEAD -- src frontend alembic scripts config skills tests` prints
  nothing.
- **Y2 is not planned.** Medium rows for the four stored currencies would change
  `CHART_MEDIUM_COUNTRIES` (edit 5.2-a) and the tests of 5.1 that pin USD only, with mutants to
  match. Counts: 4 this week and 13 in the February week (N16, N23).

### N39. The prose gate on this file (measured 2026-10-04, `6733c62d`)

- **The first run failed.** `python scripts/vale_changed.py tasks/news-marks-fix-plan-2026-10-04.md`
  printed `vale_changed: 61 on changed lines, 0 suppressed as pre-existing, across 1 file(s)` and
  exited 1 (output saved at 19:34:33Z). The file is untracked, so every line counts as changed.
  Bare `vale --output=line` gave the same 61. By rule: `Google.Headings` 28, `Google.OxfordComma`
  27, `Google.Ranges` 3, `Google.AMPM` 3.
- **How the heading rule scores a step heading** (observed on two scratch probes of 40 headings,
  each probe with controls that were flagged): a heading passes when at least 8 in 10 of its
  words are lower-case, and the step number at its head counts against it. So a short heading
  with one capitalised word fails, and a long one passes. Held on the 40 probed; the rule's own
  source was not read past its definition file.
- **What changed in the text.** All 28 step headings now start lower-case after their tag. Three
  were reworded past that so they clear the bar (2.2, 3.2, 5.2), 4.2 gained a serial comma, and
  3.10 now says "finished but unapplied", which is the phrase the repo's rules use. Three other
  headings were reworded: the two in `## For the operator's eye` and the one on N8. In prose, a
  serial comma or a rephrase closed the comma alerts; the three range alerts were "from" before
  a date and were reworded (premise 6, N1, N9); and N16's feed time strings went into code spans.
- **What did not change.** No number, no finding, and no fenced block. NM-17's lead sentence and
  the red-step reading rule say the same thing in other words. No cross-reference quoted a
  renamed heading: two searches for the old titles found the headings themselves, the sentence
  of contract check 6, and NM-8's own lead sentence.
- **The re-run passed.** At 19:44:24Z `vale_changed.py` printed
  `vale_changed: 0 on changed lines, 0 suppressed as pre-existing, across 1 file(s)` and exited 0.
  Bare vale printed `0 errors, 0 warnings and 0 suggestions in 1 file` at 19:44:37Z.
- **The blocks still match.** `match` at 19:44:38Z: 167 blocks, every find text matched once in
  plan order. The harness finds a step by its number, so a renamed heading moves no block.
- **Dashes.** A search for the en dash finds 0 in this file, and the same search finds the arrow
  character 10 times, so it reads non-ASCII text here. The pattern `\w -- \w` matches 8 lines,
  and each is a git command inside a code span.

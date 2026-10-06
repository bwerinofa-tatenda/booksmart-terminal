# Intel redesign part 2: code review (plan step L1, K38)

```
STATUS: complete
LAST UPDATED: 2026-10-06T11:35:44Z (pasted from Get-Date at the last check; the
       stamp in the earlier drafts of this block, 11:55Z, was typed and was wrong)
TOOLS: Bash DEAD (first command returned empty, exit 0). PowerShell works
       (git rev-parse printed 4705c47a569dfd6ae737149e60da90d5fa6cb74b at the
       start and again at the close). No test suite, build, npm or docker was
       run: the caller forbade them because a test run is using the worktree.
       So every mutant in this report is ANALYTIC (reasoned, not applied) and
       is labelled so at the claim. One thing WAS executed: a read-only timing
       script over the committed fixtures (finding m1). `git status --porcelain`
       on the worktree printed nothing afterwards.
RANGE: main..intel-part2 in D:\bs-worktrees\bs-intel-part2, 110 commits,
       base 53e19be1, HEAD 4705c47a. All file:line citations are against
       4705c47a.
DONE: backend production code; frontend production code; the six flagged
      places; the test mends; a test-strength pass (backend service, cadence,
      forward tests read in full; frontend page and grid tests read in full,
      the rest sampled); the anti-goal pass
NEXT: nothing. The caller adjudicates B1 and decides on m1 to m7.
```

## Summary

| severity | count | items |
|---|---|---|
| BLOCKER | 1 | B1 |
| MAJOR | 0 | |
| MINOR | 7 | m1 to m7 |
| refuted suspicions | 8 | R1 to R8 |

The backend is sound on every failure path the brief named. The one blocker is in the
frontend and is a one-line fix. The six flagged places are clean but for one mild test
weakening (m3) and one comment that points at a file that doesn't exist (m5).

## Findings

### B1. BLOCKER. The Cycles grid is drawn one column out of step: the day row has no leading label cell

`frontend/src/features/intel/specialists/CycleGrid.tsx:128-134`.

The grid is `grid-template-columns:104px repeat(24,...)` (`intel.css:69`): one label column and 24
close columns. Every row must therefore start with a cell in the label column. The mockup does
that for the day row with an empty label: `g.appendChild(el('div', 'lab'))` at
`docs/intel-redesign-mockup.html:791`, before the day groups at `:792-800`.

`CycleGrid.tsx:129` renders `model.dayGroups` as the first children of `.itl-tl` with nothing
before them. `dayGroupsOf` (`intelView.ts:195`) builds the groups from the 24 columns only, so
their spans sum to 24, and no rule in `intel.css` gives `.itl-lab` or `.itl-day` an explicit
`grid-column` (`:70`, `:72`). CSS auto-placement therefore puts the day groups in columns 1 to 24,
the `close · NY` label in column 25 of the day row, the 24 close buttons in columns 1 to 24 of the
next row, the `svi` label in column 25 of the close row, and so on. Each specialist row's label
sits at the right-hand end of the row above it, and each specialist row's cells start in the 104px
label column. The `.itl-sepr` separator spans `1/-1` (`intel.css:83`) and so resets placement: the
three answer rows (fusion, bias 4H, bias 30m) are placed correctly, which leaves the close header
and the six specialist rows one column to the left of the bias rows they are read against.

Evidence: the lines above, re-read after the first draft to try to refute it (a leading entry in
`dayGroups`, or an explicit `grid-column` on the label, would have done so; neither exists).
**Analytic**: no browser was run. jsdom has no layout, so no test in the range can see this;
`CycleGrid.test.tsx:87-91` asserts only that the two texts exist. The caller's own look at the page
(plan K52, task log `:231`) has not happened yet and will show it.

Fix: one `<div className="itl-lab" />` before `model.dayGroups.map(...)`.

A test can pin it without layout: the first child of `.itl-tl` is a label cell, or the count of
children before the first `.itl-hr` button is `dayGroups.length + 2`.

### m1. MINOR. Each bias run does 0.14 s to 0.28 s of synchronous work on the event loop, plus an unmeasured row load

`src/booksmart/outlook/loader.py:181-199`, `src/booksmart/outlook/service.py:169-170`.

Only the model call is moved off the loop (`service.py:171`, `asyncio.to_thread`). The per-bar
`session_fields` loop, `build()` and `render()` run on the loop of the product process, which also
carries the feed. **Measured** on this host, idle, with a read-only script over the committed
fixtures (best of 5):

```
gc_30m: bars=6478  build+render=55 ms session_fields_loop=84 ms
gc_4h:  bars=11033 build+render=78 ms session_fields_loop=199 ms
```

So about 140 ms per 30m run and 280 ms per 4H run, per product, 48 and 6 times a day. **Not
measured**: the hydration of those 6,500 to 11,000 bar rows inside `bar_repo.load_range`, which is
also on the loop and adds to it, and the same work inside a loaded container. The plan carries no
premise about this stall (a grep of the plan for "event loop" found none). It is bounded and
infrequent, which is why it is minor; it is also on the process whose tape lateness this project
has measured before.

Fix: run the row conversion, `build` and `render` inside the same `asyncio.to_thread` call as
`ask`.

### m2. MINOR. Three lines of `main.py` wiring are killed by no test, and the after-deploy check can't see one of them

`src/booksmart/main.py:3322`, `:5251-5256`, `:6894`.

**Analytic mutants**, each named with what would fail:

| deleted line | test that fails | runtime check that would notice |
|---|---|---|
| `asyncio.create_task(outlook_service.schedule_loop())` (`:6894`) | none | CONTRACT check 9 (one `outlook_runs` row per product) |
| `ws_server.set_outlook_service(outlook_service)` (`:3322`) | none | GENERATE NOW answers `outlook_unavailable` |
| `scheduler.add_cron_job(half_hour_specialist_run, ...)` (`:5251`) | none | **none at cadence `hour`**: check 9 asserts zero half-hour rows, which a missing job also satisfies |

A grep of `tests/` for `half_hour_specialist_run`, `set_outlook_service` and `schedule_loop` finds
only direct calls on the service and the server, never the wiring. `main()` has no test harness in
this repo, so this is the existing state of that file and not a regression. The practical cost is
the third row: the half-hour job is proven only when somebody sets a cadence to `half` on the live
page and looks for a `half_hour` fusion row at the next :30. Add that as a step after the deploy.

### m3. MINOR. One page-test assertion was weakened by its mend (flagged place 1)

`frontend/src/features/intel/IntelPage.test.tsx:187`, commit `f9a5618f`.

The red test said `within(options region).getByText('DEFER')`; the mend says
`expect(options region).toHaveTextContent('DEFER')`. It "matched twice" because a deferred finding
shows the word in two places: the vote chip (`SpecialistCard.tsx:21`) and the state text (the
fixture sets `state: 'DEFER'`, `testFixtures.ts:183`). The substring form passes when either one is
present. **Analytic mutant**: change the chip's text at `SpecialistCard.tsx:21`; the page test still
passes on the state word. The chip is covered by its own component test
(`SpecialistCard.test.tsx:47-79`), so the page loses a duplicate guard and not the only one.

The other two changes of that commit scope `getByRole('status')` to the Bias region with the same
text assertion. That is a narrowing, not a weakening. `714c78b3` only adds a type annotation.

Fix, if wanted: give the fixture a state other than `DEFER` and go back to `getByText`.

### m4. MINOR. The grid, its bias rows and column selection disappear when the specialist read fails or is empty

`frontend/src/features/intel/IntelPage.tsx:195-198`.

`CycleGrid` is drawn only in the `done` branch with at least one cycle. The grid's two bias rows
come from `outlook.runs`, a separate read, and are hidden with it; the strip's stepper still moves
the selection with nothing on screen to show where it is. The page test pins the empty case
(`IntelPage.test.tsx:412`, `queryByRole('region', { name: 'Cycles' })` is null), so this is as
written and partly a matter of taste. It costs something only when `specialist_findings` fails and
`outlook_runs` doesn't.

### m5. MINOR. A reworded comment names a file that doesn't exist (flagged place 4)

`frontend/src/features/flow/regimeTransition.ts:146`, commit `9e4eef89`.

The comment was changed from `intel/format.ts:ageLabel` to `lib/units.ts:ageLabel`.
`Test-Path frontend/src/lib/units.ts` printed `False`, and a grep for `ageLabel` finds only two
private functions, in `HealthModule.tsx:15` and `HedgingStrip.tsx:61`. The plan row (`:1135`) asks
only that the comment be reworded. Fix: drop the parenthesis.

### m6. MINOR. A failed store ends a GENERATE NOW wait with no message

`src/booksmart/outlook/service.py:138-142`, `frontend/src/features/intel/outlook/useOutlook.ts`.

When `save_run` can't write, the service still publishes `OutlookRunCompleted` with `id=None`
(pinned by `test_a_run_the_store_refuses_is_still_announced`). The page's wait ends on that event,
re-reads the list, finds no new row, and shows the previous answer with nothing to say the run was
lost. **Analytic**, from the read of `useOutlook.ts` in the first half of this review; not
re-read in this pass. Store-failure only.

### m7. MINOR, taste. The two migration tests assert on mocked `op` calls

`tests/test_migration_0050_schema.py:35-66`, `tests/test_migration_0051_schema.py:30-65`.

They read `op.add_column.call_args_list` and `op.create_table.call_args`: a mock of a type the
project doesn't own, asserted through its call record. They would pass on a migration that
Postgres rejects. Both migrations were read and are additive (a nullable JSONB column; a new
table), so the old image runs safely against the new schema. If the repo's other migration tests
have this shape, this is the house convention and the caller should discount it.

## The six flagged places

| # | place | verdict |
|---|---|---|
| 1 | `f9a5618f`, `714c78b3` | one mild weakening (m3); the status scoping is a narrowing; the second commit is type-only |
| 2 | step 6.5 `ec01c1da` | clean. `itl-solo` has its rule at `intel.css:30`; `itl-against` and `itl-chg` at `:123-124`; the `intel-fact-` id is read by nothing else (grep), so the rename only keeps a DOM id out of the `.itl-` class namespace |
| 3 | `.itl-tag` in `intel.css` | REFUTED as a defect in the code (R1) |
| 4 | step 6.6b `9e4eef89` | clean. `--name-status` lists exactly the 21 files of plan `:1080-1091`. In `specialistCycle.ts` exactly the names of plan `:1125` went and `FlowVote` lost only its `export`. In the test file 13 tests went (directive parser 5, mech 4, health 1, `biasVariant` 1, and 2 of the 4 cases of the parametrized mock-cursor test) and one assertion, on `cycles[0].brief`; no surviving test lost another assertion. One wrong comment (m5) |
| 5 | step 6.8 `2fded1a0` | clean. The nine-file diff matches plan `:1100-1106` and `:1128-1134`. Still present afterwards: `OUTLOOK`, `SPECIALIST_CYCLE`, `outlook_runs`, `specialist_findings`, `fusion_panels`, and the four actions in `MOCK_ACTIONS` (`get_specialist_cadence`, `set_specialist_cadence`, `generate_outlook` visible in the hunk's context, `get_outlook_run` read earlier) |
| 6 | phase 5 test mends | clean. No mend changes an assertion to fit the code (table below) |

| mend | what it changes |
|---|---|
| `ad0bb412`, `ee941a4f`, `714c78b3` | a type annotation |
| `517fac69` | wraps two calls in `act`; removes three `console.error` spies. No assertion touched |
| `124823eb`, `eb65b477` | adds the missing `draw()` arrange to 11 tests; `eb65b477` also ADDS two negative assertions |
| `f6d7efcb` | wraps two tests in a `describe` |
| `c8f6fc6c` | `as const` on three table rows, and type narrowing in `intelView.ts` with no behaviour change |
| `24064b6f` | moves three names out of `terminal_unused` in `ws_contract.json` |
| `21ed8ff9` (backend) | strengthens two cadence tests: both products read after one save; a refused save after a good one |

## Refuted suspicions

- **R1. `.itl-tag` contradicts the plan's table.** The mockup uses `.tag` on candle cells
  (`docs/intel-redesign-mockup.html:882`, the H12 and STATE tags), so the page needs the rule. The
  plan row that excludes mockup `:92-93` (plan `:3731`, `:8433`) is the defect. `.tag.plan` is
  correctly left out.
- **R2. No key breaks something.** `models.ask` returns `answer: None` with the one attempt line;
  the run is stored as `no_answer` with its facts and announced.
  `test_no_key_stores_no_answer_with_the_facts` pins every stored column.
- **R3. A slow or refusing provider blocks the hourly cycle.** The bias run takes its own lock, not
  `brief_generation_lock`, and runs in its own task; the call is in a thread. `_once` catches
  everything around load, build and ask; `save_run` doesn't raise; `schedule_loop` survives a
  failing pass (`test_an_error_in_one_pass_of_the_loop_does_not_stop_it`).
- **R4. The old image breaks on the new schema.** `0050` adds a nullable column and `0051` a new
  table. Nothing existing is altered.
- **R5. The wire names disagree.** Serializers, `ws_contract.json` and `types/events.ts` agree on
  `OUTLOOK` (ts, id, frame, trigger, status) and `SPECIALIST_CYCLE` (ts, cycleId, cycleMode); the
  ten lean `outlook_runs` columns, the `cells` shape, the permission and confidence sets, and the
  4H close hours agree on both sides.
- **R6. The signal path imports the bias.** A grep of `src/booksmart` outside `outlook/` finds the
  package imported only by `main.py` and `websocket/server.py`. `providers.py` and `config.py` are
  not in the range's diff stat.
- **R7. The half-hour run is on by default or can wedge the brief lock.** The default is `hour`
  (`specialist_cadence.py:21`); a tick behind a held lock returns `busy` without waiting, and a run
  that raises frees the lock. All four branches have a test that asserts the return and the calls.
- **R8. The cycle-event forward leaks signals to the main bus.** It subscribes one type, and
  `test_a_signal_event_does_not_cross_from_the_specialist_bus` pins the negative.

## Test strength

Backend tests read in full: `tests/outlook/test_outlook_service.py`,
`tests/core/test_specialist_cadence.py`, `tests/test_main_cycle_event_forward.py`, and the
`21ed8ff9` diff of `tests/websocket/test_cadence_actions.py`. They assert through the seam (stored
rows, published events, return values), arrange through constructor seams (K39), and carry failure
messages. A grep of the new backend test files for a private-state assert, a sleep and a mock call
record found: `asyncio.sleep(0)` (a scheduler yield, allowed), two injected `sleep` fakes, the
migration tests (m7), `server._dispatch_history_action` called at `test_cadence_actions.py:121` (a
call, not an assert on state), and `bf._candles` asserted in `test_outlook_candles.py:53-57` (a
ported test of the application's private helper; taste).

Frontend tests read in full: `IntelPage.test.tsx`, `CycleGrid.test.tsx`. They query by role and
text and fake only `Date`. Their blind spot is layout (B1), by construction.

## Coverage of this review

- **Read fully:** `outlook/service.py`, `models.py`, `loader.py`, `store.py`, `schedule.py`,
  `validate.py`; `core/specialist_cadence.py`; `ai/specialist_cells.py`;
  `feeds/bars/session_change.py`; both migrations; every file under
  `frontend/src/features/intel/` that is not a test, but for the two named below; the page test,
  the grid test, `testFixtures.ts`; the diffs of `main.py`, `ai/orchestrator.py`,
  `websocket/server.py`, `history_api.py`, `serializers.py`, `core/types.py`,
  `booksmart_data_models.py`, `signals/repository.py`, `backfill/seeder.py`,
  `indicators/delta/tracker.py`, `scripts/signal_review_dossiers.py`; the diffs of the contract,
  types, topics and mock files; the commits of the six flagged places.
- **Sampled:** the other frontend test files (by grep and through the mend diffs); the backend
  tests not listed above (by grep).
- **Not reached:** `outlook/facts.py` past line 200, `outlook/prompt.py`, `outlook/candles.py`
  (copied files, which CONTRACT checks 4 and 5 cover by diff and by fixture);
  `specialistCache.ts`, `testSupport.tsx`; the five leg reports; the orchestrator prefactor
  `83835917` was read as a diff only and its behaviour preservation was not shown by a run.

## The cull

Dropped after trying to make them fail: a duplicate React key on the day groups (needs one grid to
span two days with the same weekday name, which 24 columns can't at any grain short of a week of
holidays); duplicate keys in the reason list and the fact chips (needs the model to repeat a
sentence or an id); `pageRange` marking `truncated` on exactly five full pages (moved code, not
changed in the range); the per-second recompute of the grid model (not measured, so not claimed).

## Open questions, not verified

- Between a candle close and the end of its run (150 s plus the model call), the NOW column's bias
  cell in the grid is blank while the BIAS card still shows the previous answer. From the first
  half's read of `biasRunAt`; whether that is the intended reading of "in force" is the operator's.
- `SpecialistCycleStored` is now published from the hourly cycle as well as the half-hour run, so
  each page re-reads its window once an hour. That looks intended (K43) and was not checked against
  the plan's text.
- K56 changes `full_session_cvd` after a restart inside a session, and `ai/prompt_builder.py:1101`
  reads the same value. A ruled bug fix; named here only for its reach.

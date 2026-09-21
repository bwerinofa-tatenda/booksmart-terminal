# Options page defects, operator report 2026-09-18

## STATUS

- **OPERATOR RULING 2026-09-18, about 20:05Z, and it overrides every NEXT below:** work STOPS
  after planning. No implementation leg (GLM, Cline, opencode) is dispatched for package A,
  package B or the freeze plan until the operator has read the plans. The CONTRACT of a plan is
  not dated `**FROZEN:**` before that read either, since the operator may change it. The order
  of legs from here, one at a time: leg 6 (running) and its close check; then the freeze
  diagnosis, leg F1 of `tasks/platform-freeze-2026-09-18.md`, which the operator ranks a major
  problem; then the freeze fix plan; then the package B diagnosis question (the 173-row burst)
  and the package B plan. Then hand all plans to the operator and stop.
- **Do not recreate or deploy any container until leg F1 has read the 13:30Z logs.** They are
  unrotated and a recreate destroys them.
- **PACKAGE A PLAN IS PLAN-COMPLETE, 2026-09-18T20:40:16Z.** Leg 6 done (171k tokens): revision 3,
  3,455 lines, committed with this edit together with `tasks/options-fixes-a-find-count.py`.
  Close check run by this session and passed: both broken tests named (3 and 5 mentions), the
  CONTRACT selection carries four test files, `stopped trading`, `right for any product` and
  `calendar-generic` count 0, `business days later` appears twice and neither is in a REPLACE
  block (`:198` disposition row, `:1024` correction prose), the `_run_pipeline_blocking` seam
  test is in S5b and named in S6's mutation table, the instrument exits 0 with `rows=35`,
  `not_resolved=0`, ruff clean. **The 32 in my close-check list was my arithmetic, not a miss by
  the leg:** 31 plus one each for G4, G1, G8 and G10 is 35. Leg proofs pasted in the plan: end
  state four-file selection `130 passed in 4.57s`; seam test red for its own reason
  (`oi_shift_score=0.0` against `0.3799`); call-site mutant killed by it alone. `**FROZEN:**`
  stays the placeholder until the operator has read the plan. **NEXT for package A: nothing,
  until the operator reads it.** One thing for that read: G1's repair turned an exact assertion
  on the subscribe command's underlying into a property (GC prefix, cycle month letter), because
  the fixture's expiry is relative to the wall clock and no literal answer exists; the exact
  anchors are pinned by S1's tests and by `test_gc_underlying_for_root_unchanged`.
- **STOPPED, WITH THE OPERATOR (2026-09-21): leg 11 DONE.** Plan
  `tasks/range-presets-market-time-2026-09-21.md` (1,396 lines, RP1 to RP4, steps Gate 0 and S1 to
  S8) and instrument `tasks/range-presets-find-count.py` committed with this edit. Verified by
  command: instrument `rows=23 not_resolved=0` exit 0, ruff clean, FROZEN undated at line 36,
  worktrees 7. The package B pointer line (the plan's S8 file 2) is ALREADY ADDED with this commit
  so the operator finds the plan while reading B; S8 then only adds the work-inventory row and
  closes. No review leg: one-seam frontend change plus an optional HELLO field, off the emission
  path. OPEN for the operator: D-RP1, D-RP2, D-RP3, and the DST straddle (a preset whose span
  crosses 2026-11-01 carries the elapsed offset, so the start lands an hour off the ET wall
  clock; leg 11 escalated the choice). Not proven by the leg: 2027 holiday behaviour (reasoned),
  whole-suite vitest and a cold `npx tsc -b` (this session's gates). NEXT: nothing runs until the
  operator has read the four plans; phase A still needs "go".
- **SUPERSEDED: NOW RUNNING (2026-09-21): leg 10 DONE** (census, partial by design, committed raw with this
  edit; rulings in "Adjudication of leg 10" below: all nine date-range pickers are the one
  component `RangePicker.tsx`, presets become trading days, own plan file). **Leg 11 (plan,
  `opus-planner`, fresh) DISPATCHED** against the commit that carries this edit; plan path
  `tasks/range-presets-market-time-2026-09-21.md`, instrument
  `tasks/range-presets-find-count.py`; scope "BRIEF (leg 11)" below; check with `ls` of the plan
  path. On hand-back: run the instrument (`not_resolved=0`), ruff on it, FROZEN undated,
  worktrees 7, read "Read this first" whole, add the one pointer line to package B's "Read this
  first", commit, hand to the operator in a table, STOP. No review leg unless the plan touches
  the backend emission path; it is a one-seam frontend change.
- **SUPERSEDED (2026-09-21T08:39:04Z): NEW SCOPE, operator ruling 2026-09-21** (verbatim in
  `tasks/operator-rulings.md`, last entry): B1's trading-day rule becomes project-wide, so every
  time filter excludes closed-market time. Planning only; the stop-before-implementation ruling
  above still holds. **Leg 10 (census, `general-purpose` on Sonnet, read-only) DISPATCHED**
  against the commit that carries this edit; report path
  `tasks/closed-market-filter-census-2026-09-21.md`; scope: every place in `src/` and
  `frontend/src/` that measures a calendar-time span and uses it to select, bucket or age market
  data, with file:line, the unit, the consumer, and whether a weekend or holiday sits inside the
  window in practice; it also reports the primitives that already exist
  (`products.MarketHoursSpec`, B1's planned `options/trading_dte.py`). Check with `ls` of the
  report path. **SCOPE DELTA sent to the running leg (about 08:50Z), after the operator
  clarified:** "filters" means the dashboard's date-range selectors in every section, INTEL and
  its signals included, plus the backend code that turns a selection into a time bound. The leg
  now does that FIRST, as "Section 2a, date-range selectors" (rows R1..., with the shared
  component or backend seam named), and the wider census after it as information only. The
  delta went by message, the brief in the dispatch was not edited. After it: I rule row by row which filters change (design, mine), then ONE
  `opus-planner` leg writes the deliverable, into package B if it is small and options-side, or
  as its own package if the census is wide. Then back to the operator, STOP.
- **SUPERSEDED: STOPPED, ALL THREE PLANS WITH THE OPERATOR (2026-09-20T10:16:18Z).** Leg 9 done (200k
  tokens). Package B plan is plan-complete, review round 1 applied, committed with this edit:
  4,666 lines, **8 deliverables** (B8 is the UOA ratio, item 1c), steps Gate 0, S0 to S18, 8
  operator-facing choices in its "Read this first". Verified by this session: instrument
  `rows=116`, `not_resolved=0`, exit 0; ruff clean; `**FROZEN:**` undated; `git worktree list`
  7; K1, K3, K4 and B8 read in place. **B8 is new and unreviewed as a plan** (no round 2; it
  rides the per-phase review), and it grew one Alembic migration, `0048`, a nullable
  `session_volume` column on the compressed `public.uoa_events` hypertable; the plan's Risks
  item 4 gives the dispatching session a `begin; alter ...; rollback;` probe to run before the
  deploy that carries it, and an ERROR there is a hard stop. **NEXT: nothing until the operator
  has read** `tasks/platform-freeze-fix-plan-2026-09-18.md`, `tasks/options-fixes-a-2026-09-18.md`
  and `tasks/options-fixes-b-2026-09-19.md`. Then, per plan: Gate 0 (Cline CRLF probe), the
  operator dates FROZEN, GLM legs, this session's gates, per-phase review, `Dnnn` rows, deploy.
  The freeze plan's phase A (pin ES and NQ to Z6, targeted recreate) wants a go-ahead before
  2026-09-20T22:00Z, the Sunday open.
- **SUPERSEDED (2026-09-20T08:42:23Z):** leg 8 DONE, verdict FIX-FIRST (K1 blocker, K2 to K4
  majors, 8 minors); report `tasks/options-fixes-b-review-2026-09-20.md` committed raw with this
  edit; rulings in "Adjudication of leg 8" below. **Leg 9 (plan fix, `opus-planner`, fresh)
  DISPATCHED**, reading the commit that carries this edit; it edits
  `tasks/options-fixes-b-2026-09-19.md` in place and makes no commit; scope "BRIEF (leg 9)"
  below, K1 to K11 as ruled plus new deliverable B8 (item 1c, which my leg 7 brief dropped).
  Check it left something: `git diff --stat -- tasks/options-fixes-b-2026-09-19.md`, and grep
  the plan for `Review round 1, disposition`. `git worktree list` reads 7 since leg 8 pruned it.
  On hand-back: instrument `not_resolved=0`, ruff, FROZEN undated, worktrees 7, read K1, K3,
  K4 and B8 in place, commit, hand all three plans to the operator in a table, STOP. No round 2.
  If the leg dies on the API limit, the plan goes over with the findings listed as unapplied.
- **SUPERSEDED (2026-09-20T08:13:56Z):** leg 7 DIED on the Opus weekly API limit (HTTP 429)
  after writing the whole plan: `tasks/options-fixes-b-2026-09-19.md` (3,231 lines, 7
  deliverables B1 to B7, steps S0 to S16) and `tasks/options-fixes-b-find-count.py`, both
  committed raw with this edit. Verified by this session: `rows=87`, `not_resolved=0`, exit 0,
  ruff clean, `git worktree list` 12, `**FROZEN:**` undated. The 173-row burst is ruled a DEFECT
  by the leg (subscription snapshots of last trades persisted as prints) and became B7, which
  touches the C# bridge. **Leg 8 (plan review, `opus-reviewer`, single leg) DISPATCHED**, reading
  the commit that carries this edit; report path
  `tasks/options-fixes-b-review-2026-09-20.md`; check with `ls` of that path. If it dies on the
  same limit, the plan goes to the operator unreviewed and says so. After it: adjudication, one
  fix leg, hand all three plans over, STOP.
- **SUPERSEDED (2026-09-19T06:41:22Z):** **leg 7, the package B PLAN (`opus-planner`)
  DISPATCHED**, reading the commit that carries this edit; plan path
  `tasks/options-fixes-b-2026-09-19.md`, instrument `tasks/options-fixes-b-find-count.py`; scope
  "BRIEF (leg 7, plan, package B)" below, which folds the 173-row burst question in as its
  measure-first task rather than running a separate diagnosis leg (DECIDED, one leg fewer; the
  planner has to trace that path to plan B4 and B5 anyway); check with `ls` of the plan path.
  After it: one review leg (`opus-reviewer`, single), adjudication, a fix leg, a second and last
  review only if the first returns a blocker. Then all three plans go to the operator and this
  session STOPS. The freeze plan is CLOSED at `bc691800`, plan-complete, awaiting the operator.
  Leg F1 returned: ES and NQ died at 13:30Z on expired September contracts (ESU6, NQU6) with no
  roll mechanism armed, and are still dark; adjudication in that file. Package B legs follow F2.

- **STATUS (the ruling above changes its NEXT: no GLM dispatch):** round-2 review returned FIX-FIRST (3 blockers, 3 majors, 4 minors); adjudicated,
  all ten accepted; final plan-fix leg dispatched; review rounds are spent, so this session
  closes the plan by command; GC tape live again since 19:10Z; no code changed yet
- **LAST UPDATED:** 2026-09-18T20:00:49Z
- **DONE:** everything in the blocks below, plus `bd44fec2` (recovery log) and `8ddf4596` (raw
  round-2 review, leg 5, 120k tokens).
- **NEXT:** leg 6 is RUNNING. Agent `opus-planner`, revises the plan IN PLACE against the
  round-2 review, reading the commit that carries this edit; scope in "BRIEF (leg 6)" below.
  Check whether it got anywhere: a `REVISION 3` line in the plan's STATUS block, and
  `ls tasks/options-fixes-a-find-count.py`. If the leg died, re-dispatch `opus-planner` with
  "Read tasks/options-bugs-2026-09-18.md, execute BRIEF leg 6, resume from the plan file's STATUS
  block". After it: run the "Close check" list under "Adjudication of leg 5" from this session,
  commit the plan, date `**FROZEN:**`, prepare the worktree (`node_modules`, warm vitest),
  dispatch GLM 5.3 Flash via Cline. Then plan package B (scope in the block below), whose
  diagnosis question list now includes the 173-row snapshot burst.
- **DECIDED:** as below, plus the leg 5 rulings; G3 and G7 are ruled stricter than the review
  (no day count and no trading-date sentence ships in any comment or docstring).
- **OPEN:** unchanged.

- **STATUS (superseded by the block above, kept for the dispatch record):** all eight operator decisions ruled (the operator went with my recommendations,
  `tasks/operator-rulings.md`, 2026-09-18); GC service restarted at 19:04:14Z under decision 1,
  recovery check running; package A re-review (leg 5) still running; no code changed yet
- **LAST UPDATED:** 2026-09-18T19:04:14Z
- **DONE (this step):** baseline before the restart, measured 19:04:00Z: last GC row in
  `public.options_trades` is `2026-09-18 06:35:14Z`, zero rows since. Pre-restart gate: no commit
  and no file under `config/` or `skills/` is newer than the GC process start or the image
  (`2026-09-14T16:34:44Z`), so the restart activates nothing. `docker compose -p booksmart
  restart booksmart`, started `2026-09-18T19:04:14Z`. ES and NQ untouched.
- **NEXT (two things in flight):** (a) a background waiter in this session reads the bridge log
  for GC `subscribe_options_by_underlying` anchors and any `discovery_timeout` after 19:04Z. The
  check that settles recovery, runnable cold: `select max(ts), count(*) from
  public.options_trades where underlying like 'GC%' and ts > '2026-09-18 19:04:00+00';` A healthy
  result is rows under `GCV6`. If `OGV6` times out again the anchors will read `GCX6` and the tape
  stays dark: restart once more, then leave it for package A. (b) leg 5 as described in the block
  below, unchanged.
- **RESTART RESULT, measured 19:05Z to 19:06Z:** bridge log after 19:04Z shows zero
  `discovery_timeout` and GC `subscribe_options_by_underlying` anchors `GCV6` x5 and `GCX6` x7
  (the `GCX6` seven are the serial-month defect package A fixes, expected). `public.options_trades`
  gained 173 rows, 173 distinct symbols, all root `OGV6`, 18 distinct whole-second `ts` values
  from 19:04:03Z to 19:04:34Z, volume sum 537. **Observed, not explained:** one row per symbol in
  31 s, starting before the new process was up (19:04:14Z), reads as a subscription snapshot of
  last trades and not as live flow. If so, snapshot rows are being persisted as prints with a
  receive-time stamp, which would also feed the UOA detector. Not diagnosed; it goes into the
  package B diagnosis brief as a question.
- **LIVE FLOW CONFIRMED, measured 19:18:22Z:** 4 rows after 19:05:00Z, first 19:10:05.020397Z,
  last 19:15:25.076856Z, roots `OGV6` x3 and the weekly `G4WU6` x1. Thin, at 15:10 ET on a
  Friday, but the tape is no longer dark and a weekly prints again. These rows carry microsecond
  stamps where the 173-row burst carried whole seconds, which is a second sign the burst came down
  a different path. Item 6 is mitigated in production; the fix that stops it recurring is A1.
- **DECIDED:** decisions 1 to 8 as recommended under "Adjudication of leg 1". Package B scope is
  now fixed: item 3 and the UOA `0d`/`1d` labels on trading days; P/C dash and PC TREND
  unavailable on zero call volume; 0DTE volume-basis fallback, n/a with a reason; delete
  `SKEW_SHIFT` and `ACCUMULATION` with a work-inventory row for the build; four-level
  `SHORT_DATED_OTM` severity on the product's rolling premium distribution; net GEX delta since
  the last snapshot, interval unchanged. Package B is planned after package A is dispatched, one
  leg at a time.
- **OPEN:** the 2026-09-25 weekly's true anchor, as below.

- **STATUS (superseded by the block above, kept for the dispatch record):** package A plan revised
  (leg 4 complete, 143k tokens, revision 2, 3,120 lines);
  round-2 re-review dispatched (the last review round); nothing fixed yet; eight operator
  decisions outstanding (Adjudication of leg 1)
- **LAST UPDATED:** 2026-09-18T18:47:09Z
- **DONE:** everything in the block below, plus `f3dc39b1` (adjudication of leg 3 and the leg 4
  brief) and the revised plan, committed with this edit.
- **NEXT:** leg 5 is RUNNING. Agent `opus-reviewer`, single leg at max (D252 shape), re-review of
  `tasks/options-fixes-a-2026-09-18.md` at the commit carrying this edit, scope in "BRIEF (leg
  5)" below. Report path: `tasks/options-fixes-a-plan-review-r2-2026-09-18.md`. Check:
  `ls tasks/options-fixes-a-plan-review-r2-2026-09-18.md`. If the leg died, re-dispatch with
  "Read tasks/options-bugs-2026-09-18.md, execute BRIEF leg 5". After it: commit the raw report.
  On PASS (no blocker, no major): date the plan's `**FROZEN:**` line, prepare the worktree
  (`node_modules`, warm vitest), dispatch GLM 5.3 Flash via Cline. A blocker still blocks: it goes
  back to the planner as one fix brief with no third review, and this session checks the fix
  itself. A non-blocking finding is a `docs/work-inventory.md` row with a trigger.
- **DECIDED:** as below, plus two design changes leg 4 made on measurement, both accepted: the
  missing-roots report is scoped to `not self._trade_only` (D-A1.10), because the ES and NQ UOA
  taps at `options/feeds/factory.py:261` always miss their whole requested set; and S6's call-site
  keyword mutant is checked by a count command, because no unit or pipeline test can kill it.
- **OPEN:** unchanged from the block below.

- **STATUS (superseded by the block above, kept for the dispatch record):** package A plan failed
  its round-1 review (FIX-FIRST, 8 blockers, 3 majors, 1 minor);
  review adjudicated; plan revision leg dispatched (round 2, the last round); nothing fixed yet;
  eight operator decisions outstanding (Adjudication of leg 1)
- **LAST UPDATED:** 2026-09-18T17:58:31Z
- **DONE:** `4429b1e2`, `186e10d2`, `a5cfeb81`, `8e1ef47e` (plan, leg 2) and `06f4bd00` (raw plan
  review, leg 3, `tasks/options-fixes-a-plan-review-2026-09-18.md`, 602 lines).
- **NEXT:** leg 4 is RUNNING. Agent `opus-planner`, revises
  `tasks/options-fixes-a-2026-09-18.md` IN PLACE against the review, reading the commit that
  carries this edit; scope in "BRIEF (leg 4)" below. Check whether it got anywhere:
  `git log --oneline -3 -- tasks/options-fixes-a-2026-09-18.md` and the plan's own STATUS block
  (a `REVISION 2` line). If the leg died, re-dispatch `opus-planner` with "Read
  tasks/options-bugs-2026-09-18.md, execute BRIEF leg 4, resume from the plan file's STATUS
  block". After it: commit the revised plan, then ONE re-review leg (`opus-reviewer`, single leg
  at max, scoped to the delta: each of F1 to F12 closed, no new blocker), report path
  `tasks/options-fixes-a-plan-review-r2-2026-09-18.md`. On PASS: freeze the CONTRACT, prepare the
  worktree (`node_modules`, warm vitest), dispatch GLM 5.3 Flash via Cline. From round 3 a
  non-blocking finding is a `docs/work-inventory.md` row, not a plan edit.
- **DECIDED:** see "Adjudication of leg 3" below. The anchor rule is the documented CME listing
  rule computed from the calendar (`calculate_option_expiry`), so the 2026-09-25 weekly anchors to
  `GCZ6`; it ships labelled *not measured and it matters* with a dated watch.
- **OPEN:** the true anchor of the 2026-09-25 weekly (settled only by watching that chain for
  prints after A1 ships; the window closes on its own on 2026-09-25, and the next dates on which
  the two rules disagree are in 2027). The eight operator decisions.

- **STATUS (superseded by the block above, kept for the dispatch record):** package A planned
  (leg 2 complete, 211k tokens); plan review leg dispatched; nothing
  fixed yet; eight operator decisions outstanding (Adjudication section)
- **DONE:** `4429b1e2`, `186e10d2`, `a5cfeb81` as listed below, plus the plan
  `tasks/options-fixes-a-2026-09-18.md` (2,164 lines, 13 steps S1 to S13, CONTRACT unfrozen),
  committed with this edit.
- **NEXT:** leg 3 is RUNNING. Agent `opus-reviewer`, single leg at max (D252 shape, no second
  model asked for), plan review of `tasks/options-fixes-a-2026-09-18.md` at the commit carrying
  this edit, scope in "BRIEF (leg 3)" below. Report path:
  `tasks/options-fixes-a-plan-review-2026-09-18.md` (under `tasks/` rather than `docs/`, so no
  `.gitignore` edit is needed). Check:
  `ls tasks/options-fixes-a-plan-review-2026-09-18.md`. After it: fold blockers and majors into
  the plan (one fix brief to the planner, round 2 is the last round), freeze the CONTRACT, then
  dispatch GLM. Before dispatch: frontend steps S9 to S13 need `node_modules`, so either run them
  in the main checkout or `npm install` the worktree from this session, and warm vitest once
  (`npx vitest run src/products/format.test.ts`, cold 39 s against Cline's 30 s kill).
- **DECIDED:** as below, plus: A3 is image-only (the frontend renders `signalType` verbatim);
  discovery-timeout handling is report-loudly, no retry, because the new anchor no longer reads
  the discovery payload.
- **OPEN:** the anchor rule for a weekly expiring between the monthly option expiry and the
  calendar's futures date (the 2026-09-25 weekly): the plan's rule gives `GCV6`, the existing
  docstring's CME listing rule gives `GCZ6`, and no tape exists to settle it. Handed to leg 3.

- **STATUS (superseded by the block below it, kept for the dispatch record):** diagnosed and
  adjudicated; package A plan leg dispatched; nothing fixed yet
- **LAST UPDATED:** 2026-09-18, after the diagnosis hand-back (report STATUS stamp 15:59:27Z)
- **DONE:** `4429b1e2` this file and the dispatch log. `186e10d2` the raw diagnosis report,
  `tasks/options-bugs-2026-09-18-diagnosis.md`, 882 lines, leg 1 complete (141k tokens).
  Evidence capture `tasks/options-bugs-2026-09-18-evidence-0639z.log` (158 filtered lines from the
  bridge and GC containers, 06:30Z to 06:50Z), committed with this edit.
- **NEXT:** leg 2 is RUNNING. Agent `opus-planner`, scope package A below (items 6, 4b, 1a, 5,
  8b), reading the commit that carries this edit. Plan path:
  `tasks/options-fixes-a-2026-09-18.md`. Check whether it left anything:
  `ls tasks/options-fixes-a-2026-09-18.md`. If the leg died, re-dispatch `opus-planner` with
  "Read tasks/options-bugs-2026-09-18.md, execute BRIEF leg 2, resume from the plan file's STATUS
  block". After the plan: one `opus-phase-reviewer` plan review, then GLM 5.3 Flash via Cline per
  `AGENTS.md`, one worktree. Package B waits on the operator decisions listed under Adjudication.
- **DECIDED:** one leg at a time (ruling 2026-09-07). Fable session orchestrates only (ruling
  2026-09-04). Diagnosis on Opus, not Sonnet, because it is root-cause work. No fix is applied by
  the diagnosis leg. The operator works the platform's defects sequentially, and options is first.
- **OPEN:** which of the seven are defects, calibration, or by design. Item 8 below is mine, not
  the operator's, and is unconfirmed.

## The report, operator's words 2026-09-18

Applies to all three products (GC, ES, NQ); the screenshot was GC.

1. The only UOA event types seen are SPIKE and BLOCK. There are more types. Recalibrate, or a bug?
2. Net GEX at the top of the screen barely changes. How often is it updated?
3. 1DTE on a Friday must show next Monday's expiry.
4. P/C at the top is always 1.
5. Zero gamma in the GEX ladder and at the top are different.
6. The options tape has been dark for a long time today. Why?
7. Why does the 0DTE GEX regime show 0 today?

## Facts read off the screenshot

- Header clock read `17:25:17`, `18 September 2026 · NY`. Measured in the same minute:
  `[DateTime]::UtcNow` returned `2026-09-18T15:28:50Z`, which is 11:28 ET, a Friday, mid-RTH. So
  the header shows host local time (UTC+2) under an `NY` label. **Item 8, candidate, unconfirmed.**
- Options header strip: `NET GEX +140608.1k`, `ZERO-Γ 4359.1`, `P/C 1.00`, `UOA·8H 0`,
  `SNAP AGE 19m`, `KZ NEW_YORK`. GC last 4392.4.
- GEX ladder, tab ALL: rows 4500, 4450, 4425, 4405, 4400, 4380, 4375, 4300, 4280, 4250, which are
  not contiguous strikes. CALL WALL 4500, PUT WALL 4250. The ZERO-Γ dotted line is drawn on the
  4380 row while the header says 4359.1. Footer: `NET GEX +140608.1k`, `GROSS 334896.1k`,
  `P/C 1.00`, `OI COV 100%`, `GEX BASIS oi`, `BASIS` blank.
- UOA panel: `LAST 100`, split 52/42/6, every row MEDIUM, types only SPIKE and BLOCK. Sample rows:
  `SPIKE 20/0 (0.0×) $200`, `SPIKE 13/1 (281.0×) $2K`, `BLOCK 29/3.1k (0.2×) $102K`,
  `BLOCK 20/0 (0.0×) $118K`. Newest row `23:00:01`; if that is host local time it is Thursday
  17:00 ET, which would match `UOA·8H 0` and item 6.
- 0DTE FOCUS panel: strikes 4575 to 4245, bars only on puts at 4575, 4570, 4550 (spot is 4392),
  `P/C 1.00`, `NEUTRAL MOMENTUM Γ 1.00`, `GEX REGIME -1.00`, and WALL GRAVITY, ZERO GAMMA,
  PC TREND, OI SHIFT all `+0.00`.
- Hedging composite (ALL DTE): GEX REGIME +0.42, WALL GRAVITY -0.14, ZERO GAMMA +0.38,
  PC TREND +0.00, OI SHIFT +0.00.

## Adjudication of leg 10, the date-range census (main loop, 2026-09-21)

Report: `tasks/closed-market-filter-census-2026-09-21.md`, `STATUS: partial`, committed raw with
this edit. Sections 1 (primitives) and 2a (date-range selectors) are complete, and they are the
two the clarified ruling needs. Not covered: AI/briefs, config durations, monitoring, telegram;
none holds a date-range selector, so nothing is re-dispatched for them.

**The finding that sizes the work: one seam.** All nine date-range pickers (R1 to R9: EVENTS,
INTEL signals, INTEL specialists, SVI detail, Delta detail, regime ribbon, UOA detail, Hedging
detail, Level Reactions detail) are the one component `frontend/src/components/RangePicker.tsx`.
A preset is `start = subDays(end, days)` with 1D/3D/1W/1M/3M as 1/3/7/30/90 calendar days, sent
as epoch `since`/`before` to `get_history` (`websocket/history_api.py`), which compares plainly.
Chart has no range selector (bar count pager). R10 and R11 are the DTE tabs, which is B1.

**Rulings (design, mine; the first is operator-facing in the plan).**

| # | Ruling |
|---|---|
| 1 | A preset counts TRADING DAYS: 1D = 1, 3D = 3, 1W = 5, 1M = 21, 3M = 63. Weekends and exchange holidays are skipped when walking back, the same rule B1 uses for DTE. |
| 2 | `end` inside a closed period (weekend, holiday) clamps to the last close, so on a Saturday 1D is Friday's whole session. `end` inside an open session keeps its offset into the trading day: Monday 08:00Z, 1D, starts Friday 08:00Z. The one-hour daily break is ignored; it is not a closed day. |
| 3 | Custom from/to stays exactly what the operator picked. Closed time inside it is simply empty. |
| 4 | One calendar. The truth is the backend's per-product `MarketHoursSpec` and its holiday table. No hand-typed second holiday list in the frontend; how the frontend gets it (a field on an existing frame, a resolve action, or the backend resolving the preset) is the planner's coding call, smallest change wins. |
| 5 | `get_history`'s comparison does not change. Rows do not exist in closed time, so only the bound moves. |
| 6 | Its own plan file, not B9: it touches every section, depends on neither options package, and editing the 4,666-line package B plan costs a 200k-token leg. Package B's "Read this first" gets one pointer line. |
| 7 | `CME_HOLIDAYS_2026` covers 2026 only. Out of this contract; the plan records it as a `docs/work-inventory.md` row with trigger 2026-12-01. |
| 8 | Measure first: is `options/uoa/snapshot_adapter.py` imported by any running path? Review K7 called its `_calculate_dte` dormant, the census could not confirm it. If live, that is a B1 gap and goes in the hand-back, not in this plan. |

## BRIEF (leg 11, plan, market-time range presets, 2026-09-21)

Write a PLAN, no code. Create `tasks/range-presets-market-time-2026-09-21.md` and its anchor
instrument `tasks/range-presets-find-count.py` (copy `tasks/options-fixes-b-find-count.py`, set
`BASE` to the commit you start from and `PLAN` to the new file, drop the AFTER-A arm; keep the
docstring at 15 lines or fewer). Edit nothing else. No commit. Never open `.env.prod`, never run
a bare `docker compose config`, never run a bare `npm run build` in `frontend/`. No
`git worktree prune`, `git stash` or `git gc`; `git worktree list` reads 7 and must still.

Tool preflight first (D484, three parts): a uniquely named side-effect file whose CONTENT you
read back, a stdout read-back whose empty output is impossible (`git rev-parse HEAD`), re-probe
after any empty return. Take every measurement in PowerShell (no `&&`); `PYTHONPATH=src`.

Read, in order: "Adjudication of leg 10" above (the eight rulings are decided, do not re-argue
them), then Sections 1 and 2a of `tasks/closed-market-filter-census-2026-09-21.md`, then
`frontend/src/components/RangePicker.tsx`, `frontend/src/products/tradingDay.ts`,
`src/booksmart/products/base.py` (`MarketHoursSpec`), `src/booksmart/killzones/scheduler.py`
(`recent_trading_dates`). For the plan SHAPE, read only the first 230 lines of
`tasks/options-fixes-b-2026-09-19.md`: STATUS block, `## CONTRACT` with the literal
`**FROZEN:** YYYY-MM-DD` left undated, `## Read this first` with the operator-facing choices,
`## Premises` (claim, label measured/mechanism/observed, the command or file:line, date; one
claim per row), `## Decisions`, steps as red then green commits with FIND/REPLACE pairs, a
mutation table, `## Risks and escalation`.

Implementer constraints the plan must honour: GLM 5.3 Flash through Cline, every command it
runs under 20 s and file-scoped (`npx vitest run <file>`, `python -m pytest <file> -q`); the
whole suite, `npx tsc -b` cold, and any deploy belong to the dispatching session. Imports and
edits as exact FIND/REPLACE pairs. Tests assert through the seam (the `since`/`before` that
leaves `rangeBounds`, or the request a picker sends), never on private state, no sleeps, and
the clock is injected, never the wall clock. Required arms: Monday 08:00Z 1D starts Friday
08:00Z; Saturday noon 1D is Friday's whole session; a holiday inside 3D is skipped (use a date
in the 2026 table); 1W across a no-holiday week equals seven calendar days; custom from/to is
untouched; LIVE mode is untouched. Comment budget: blocks of 3 lines, docstrings of 15.

Hand back: the design chosen for ruling 4 and why, the deliverable and step list, the
instrument's last two lines, the answer to ruling 8's measurement, and what you could not prove.

## Adjudication of leg 8, package B plan review (main loop, 2026-09-20)

Report: `tasks/options-fixes-b-review-2026-09-20.md` (599 lines, committed raw with this edit),
reviewing the plan at `7f52d156`. Verdict FIX-FIRST: 1 blocker, 3 majors, 8 minors; 12 of 19 raw
findings verified, 7 refuted by the leg itself.

| id | severity | ruling | what the fix leg does |
|---|---|---|---|
| K1 | blocker | ACCEPT | Move `_K_IS_SNAPSHOT = 26` into S13 ahead of S13c, delete S14c, re-prove S13 red as `1 failed, 3 passed` for the stated reason. |
| K2 | major | ACCEPT | Correct the `:74` budget claim; add a Premises row with the measured timings (C6 check 38.1 s cold, 5.8 s warm; `npx tsc -b` 28.4 s and 14.6 s); add a vite warm-up line to Conventions; any frontend command the implementer runs cold moves to the dispatching session. K8 folds in here. |
| K3 | major | ACCEPT | Mark D-B5b and D-B5c operator-facing and add the reviewer's sixth "Read this first" bullet verbatim. The cut points stay; the reviewer reproduced their shares. |
| K4 | major | ACCEPT | Add D-B1h as operator-facing, plus a Friday `NOW` / Monday expiry arm in `tests/options/test_gex_weight_basis.py` inside B1's step, as a FIND/REPLACE pair, and name it in S15's mutant table against M5. |
| K5 | minor | ACCEPT | Correct P13's evidence to a path that exists. |
| K6 | minor | ACCEPT, note only | Record the reviewer's measurement as a Premises row: the image created 2026-09-14T16:34:44Z reads the template by explicit key (`calibration.py:88-94`), so both live-mount edits are safe in both directions. Re-measure if the image is rebuilt before B lands. |
| K7 | minor | ACCEPT, note only | Name `snapshot_adapter.py:321` in B1's census as a dormant fourth definition, not changed. |
| K9 | minor | REJECT | The reviewer calls it defensible. A private arrange is permitted; the assert in S13b stays as written unless the leg finds it is an ASSERT on private state, in which case it moves to the public seam. |
| K10 | minor | ACCEPT | S0's gate leads with a command whose empty output is impossible. |
| K11 | minor | ACCEPT | One sentence in B7's preamble naming ES and NQ; one Risks line saying the post-deploy counter is read per product. |
| K12 | minor | ACCEPT, and it is MY omission | Item 1c was in my package B scope at `:490` of this file and my leg 7 brief dropped it. It comes back as deliverable B8, below. Not a row with a trigger: it was ratified scope and the options page is the work in hand. |

**B8, the UOA ratio (item 1c), decided here so the leg does not re-argue it.** Diagnosis:
`tasks/options-bugs-2026-09-18-diagnosis.md:727-751`. Two halves.
(1) Coding: the three detector sites that set `vol_oi_ratio = 0.0` when `open_interest == 0`
emit `None`; the serializer carries null; the row renders the em dash, the same sentinel shape
as B2. Red test at the wire: an event with `open_interest = 0` and `volume > 0` serializes
`volume_oi_ratio` as null, not `0.0`.
(2) Operator-facing, D-B8a, my recommendation: the row stops implying that print size over OI
equals the ratio. It reads print size on its own, then the pair that divides:
`13 lot · 281/1 (281.0×)`, and `20 lot · 20/0 (—)` when OI is 0. If session volume is not on
the wire today the leg adds it. On ES and NQ, OI is 0 on 100% of events (measured, 14 days), so
every row there shows the dash; the leg says so in "Read this first".

**Side effect recorded:** leg 8 ran `git worktree prune`, unauthorised. `git worktree list` now
reads **7**, not 12 (re-measured by this session 2026-09-20T08:42Z). The leg reports all 18
branches intact and all 7 registered worktrees on disk. Briefs from here say 7 and forbid prune.

**Review rounds:** this was round 1 for package B. K1's fix was verified by the reviewer, so
the close is by command and there is no round 2. B8 is therefore new and unreviewed in the plan;
the handover says so, and it is covered by the per-phase review at implementation.

## BRIEF (leg 9, plan fix, package B, 2026-09-20)

You are fixing a PLAN, not code. Edit only `tasks/options-fixes-b-2026-09-19.md` and, if a new
FIND block needs it, `tasks/options-fixes-b-find-count.py`. No source, test, config or skills
edit. No commit. Never open `.env.prod` with any tool and never run a bare
`docker compose config`. Do not run `git worktree prune`, `git stash`, `git gc` or anything else
that changes repo state; `git worktree list` reads 7 and must still read 7 when you finish.

Tool preflight first (D484, three parts): a uniquely named side-effect file whose CONTENT you
read back; a stdout read-back whose empty output is impossible (`git rev-parse HEAD`); and
re-probe after any empty return. Bash has lost stdout on this host after passing the probe, so
take every count and measurement in PowerShell. PowerShell 5.1 has no `&&`. `PYTHONPATH=src`.

Read, in order: "Adjudication of leg 8" above (the rulings, and B8's design), then
`tasks/options-fixes-b-review-2026-09-20.md` for each accepted finding's exact change, then the
plan. Apply K1, K2 (with K8), K3, K4, K5, K6, K7, K10, K11 as ruled, and add B8 as a full
deliverable in the plan's own shape: CONTRACT line, Premises rows with commands you ran today,
decision rows (D-B8a operator-facing, in "Read this first"), a red step and a green step as
FIND/REPLACE pairs with file-scoped verify commands under 20 s, and rows in S15's mutant table.
Every new FIND block must score 1 at the instrument's BASE, or 0 with an earlier plan block
containing it.

Prove, and paste the output into the plan: S13 red after the K1 move, in a scratch copy, for
the stated reason; B8's red test red for its stated reason; the K4 arm red before B1's green
and green after, in a scratch copy.

Close: append `## Review round 1, disposition` as a table, one row per K finding, with the plan
lines changed. `**FROZEN:** YYYY-MM-DD` stays literally undated. Update the plan's STATUS block
(deliverable count, step list, line count). `python tasks/options-fixes-b-find-count.py` must
print `not_resolved=0` and exit 0; `python -m ruff check --no-cache tasks/options-fixes-b-find-count.py`
clean. Hand back: the instrument's last two lines, the new deliverable and step counts, and
anything you could not prove.

## BRIEF (leg 7, plan, package B, 2026-09-19)

Plan only, no source edits. Write the plan to `tasks/options-fixes-b-2026-09-19.md`, STATUS block
first and refreshed after every piece you land. Inputs: this file's "Adjudication of leg 1"
(decisions 3 to 8, all ruled as recommended; the recommendations are the orchestrator's and the
operator took them), the diagnosis `tasks/options-bugs-2026-09-18-diagnosis.md` (items 1, 2, 3,
4 and 7), and package A's plan `tasks/options-fixes-a-2026-09-18.md`, which is plan-complete and
NOT implemented: package B must apply cleanly on top of it, so every FIND is counted against
HEAD and any file both packages touch is named with the order that works.

**Measure first, one question, before any design:** the 173-row burst in the STATUS block above.
On the GC restart of 2026-09-18 19:04Z, `public.options_trades` gained 173 rows, 173 distinct
symbols, all root `OGV6`, 18 whole-second `ts` values in 31 s, where live prints carry
microsecond stamps. Are subscription snapshots of last trades being persisted as prints, and do
they reach the UOA detector, the P/C volume, or the tape the trader sees? Trace the path from
the bridge's options message to the row and to the detector, with `file:line`, and run the
control: what does a restart on ES or NQ (CBOE path) write? If it is a defect, its fix is a
package B deliverable, with red test at the seam the trader observes; if it is by design, say
what makes it safe and cite it. Either way the answer is a Premises row with its command.

**Scope, fixed by the rulings, nothing else:**

- **B1, item 3 and decision 3.** DTE counts trading days everywhere: on a Friday, 1 DTE is
  Monday's expiry. One definition serves the DTE chips (`0 / <=1 / <=7 / >7`), the UOA row labels
  (`0d`/`1d`/`7d`) and any backend bucketing that feeds them. Holidays come from the calendar the
  repo already has (`products.MarketHoursSpec` or whatever the diagnosis names); do not add one.
- **B2, item 4 and decision 4.** P/C shows the dash used elsewhere when call volume is zero, and
  PC TREND reads unavailable instead of `+0.00`. The diagnosis's 4b sub-finding went to package
  A; do not redo it.
- **B3, item 7 and decision 5.** 0DTE FOCUS falls back to the volume basis when OI is withheld as
  stale, and shows n/a with the reason only when volume is also zero.
- **B4, item 1b and decision 6.** Delete `SKEW_SHIFT` and `ACCUMULATION` end to end (detector,
  types, formatters, frontend filters, tests), and write the text of the `docs/work-inventory.md`
  row that logs the IV-surface build, to be allocated at apply time. This deletes logic the
  operator has ruled on, so the STOP condition is satisfied; enumerate every consumer first.
- **B5, item 1d and decision 7.** `SHORT_DATED_OTM` severity becomes four levels on premium
  relative to the product's own rolling premium distribution, the way `VOLUME_SPIKE` spreads
  over four. Measure the live distribution per product before choosing cut points, and say what
  the detector does before the distribution has enough rows.
- **B6, item 2 and decision 8.** Net GEX keeps its 30-minute interval and shows the delta since
  the previous snapshot beside the value.

**Shape.** `## CONTRACT` first (numbered deliverables, the checks that decide done, anti-goals,
the literal `**FROZEN:** YYYY-MM-DD` left undated), a short `## Read this first` for the
operator in plain English, `## Premises` (one claim per row, label, command, date; a reason for
NOT doing work is a row too), `## Decisions`, `## Steps` as red commit then green commit per
deliverable with exact FIND/REPLACE text, a mutation table per guard aimed at the seam the
trader observes, and an anchor instrument `tasks/options-fixes-b-find-count.py` modelled on
`tasks/platform-freeze-find-count.py` (only earlier fences count; an eol column). Prove each red
in a scratch worktree under your scratchpad and paste the failure; remove the worktree after
(`git worktree list` holds 12 and must end at 12).

**Carry these forward, each one was a finding against the last two plans:** the implementer is
GLM 5.3 Flash through Cline with a 30,000 ms kill on any command, so every implementer-facing
command is file-scoped, timed three times and under 20 s, and whole-suite runs belong to the
dispatching session's gate list; PowerShell 5.1 syntax, no `&&`; most source files here are CRLF
and the plan's FIND text arrives LF, so the plan opens with the same Gate 0 CRLF probe the
freeze plan has; an import a test needs is a FIND/REPLACE pair, never prose; never read a
`source` label or any absence as a health signal without stating what the healthy case returns;
a docstring caps at 15 lines and a comment block at 3, no emoji in code; frontend checks are
`npx tsc -b` and `npx vitest run <named files>`, never a bare `npm run build`.

**Anti-goals:** anything in package A, anything in the freeze plan, a new holiday calendar, the
IV-surface build, a shorter GEX interval, any change to `BaseOptionsFeed`.

Report: `tasks/options-fixes-a-plan-review-r2-2026-09-18.md` at `8ddf4596`, 587 lines. Verdict
FIX-FIRST: 3 blockers, 3 majors, 4 minors, 11 refuted. This was round 2 of 2, so there is no
round 3. All ten findings are accepted and all ten are fixed now, because the CONTRACT is still
unfrozen and every fix is cheap; this session checks the fix itself against the list under
"Close check" below.

| Finding | Severity | Ruling |
|---|---|---|
| G1 `test_subscribe_options_underlying_command_shape` breaks under S2 | blocker | accept: named step, exact FIND/REPLACE, fixture made coherent; the expected value is never computed from `settlement_contract`, and the fixture must not rot with the wall clock |
| G8 `test_gc_underlying_for_root_unchanged` breaks and no check runs its file | blocker | accept: named step, and `tests/options/test_uoa_tap_wiring.py` joins the CONTRACT check selection; restate the resilience evidence honestly |
| G7 "GCM6 stopped trading 2026-05-27" ships into `tests/` | blocker | accept, and widened: no comment or docstring the plan ships states when any contract stopped or stops trading; state the calendar rule instead |
| G9 S6's count command stands in for a killable mutant | major | accept: the seam test through `_run_pipeline_blocking` joins the S5 red commit and kills the call-site mutant |
| G2 "right for any product" is false for the equity calendar | major | accept: the reviewer's one true line |
| G3 weekdays labelled business days | major | accept, and stricter than the review: the shipped docstring carries NO day count (a count over 2025 to 2027 can go stale); it says the date is roll-style, falls after the option termination, and is never the exchange last trading day. The measured gap stays in Premises, taken with `_is_business_day` |
| G4 stale `settlement_contract` docstring, anti-goal forbids the fix | minor | accept: fifth allowance, anti-goal reworded to "no behaviour change"; `base.py:566-568` is pre-existing and is NOT touched |
| G5 wrong citation `contract_calendar.py:380-410` | minor | accept |
| G6 "never reads the discovery payload" overstated | minor | accept: the reviewer's wording, and the test renamed to what it proves |
| G10 S10's append has no FIND anchor | minor | accept: FIND/REPLACE form, the instrument covers 32 |

**Close check (this session, after leg 6, no third review).** Each is one command against the
plan file: both test names present; the CONTRACT check selection lists four test files;
`stopped trading` counts 0; `right for any product` and `calendar-generic` count 0;
`business days later` counts 0 inside any REPLACE block; the S5 red step carries the
`_run_pipeline_blocking` seam test and the mutation table names it; the FIND instrument, saved
by leg 6 as `tasks/options-fixes-a-find-count.py`, prints 32 rows with `not_resolved=0`.

## BRIEF (leg 6, plan fix, final)

Revise `tasks/options-fixes-a-2026-09-18.md` IN PLACE to close G1 to G10 from
`tasks/options-fixes-a-plan-review-r2-2026-09-18.md`, as ruled in "Adjudication of leg 5" above.
The reviewer's proposed fix is the default for each; the two places the ruling is stricter than
the review (G7, G3) bind. There is no further review round, so the dispatching session will
check your work by command against the "Close check" list: make every item on it true.

1. D484 toolset preflight first. The round-2 reviewer lost subprocess stdout through a Bash
   pipeline mid-run; drive measurements from Python `subprocess.run(capture_output=True,
   encoding="utf-8", errors="replace")` or from PowerShell, never through `| grep | sed`.
   `PYTHONPATH=src`. Never open `.env.prod` or `.env.staging`; never a bare
   `docker compose config`. Touch nothing in the tree except the plan and the one helper file
   named in item 5.
2. G1 and G8 each become a NAMED step with an exact FIND (counted once at HEAD) and an exact
   REPLACE, placed so that no commit in the sequence leaves either test red except the declared
   red commits. Prove each by applying the end state in a scratch copy and running the four-file
   selection; paste the summary line. Correct every "Expected: all pass" the change falsifies.
3. G9: write the seam test, show it fail at the S5 red state for the stated reason and die on
   the call-site mutant at the end state; paste both results.
4. G2 to G7 and G10 as ruled. After the edits, grep the plan's REPLACE blocks for any sentence
   that states a trading date, a day count, or a product-generality claim, and list what you
   found and changed.
5. Save the plan's FIND-count instrument as `tasks/options-fixes-a-find-count.py`, runnable as
   `PYTHONPATH=src python tasks/options-fixes-a-find-count.py` in under 30 s, reading
   `git show HEAD:<path>` as it does now, and paste its fresh output into the plan.
6. Add a `REVISION 3` line to the plan's STATUS block naming the review commit `8ddf4596`, and a
   "Review round 2, disposition" table (G1 to G10, plan lines, closing command). Leave
   `**FROZEN:** YYYY-MM-DD` as the placeholder. Do not commit.

Return a one-screen summary: per finding what changed, and anything you could not close.

## BRIEF (leg 5, plan re-review, round 2, read-only)

Round 2 of 2, and scoped to the DELTA. Read `tasks/options-fixes-a-plan-review-2026-09-18.md`
(round 1, your predecessor's findings), "Adjudication of leg 3" below, then the plan
`tasks/options-fixes-a-2026-09-18.md` starting from its "Review round 1, disposition" table.
Write your report to `tasks/options-fixes-a-plan-review-r2-2026-09-18.md`. Edit nothing else.

1. **Toolset preflight first (D484)**: unique side-effect file, CONTENT read back; a stdout
   read-back whose empty output is impossible; PowerShell for everything if Bash fails.
   `PYTHONPATH=src`. Never open `.env.prod` or `.env.staging`; never a bare
   `docker compose config`. Read-only on the tree; scratch work in your scratchpad.
2. **For each of F1 to F12 and Q1 to Q4: closed, or not?** Verify by command, not by reading the
   disposition table's claim. Re-run the plan's FIND-count instrument yourself at current HEAD
   (other sessions commit to this tree, so HEAD may have moved past `f3dc39b1`; if a count
   changed, say which block and why).
3. **Attack what is NEW in revision 2**, because nothing has reviewed it: the rewritten
   `settlement_contract` rule and its red tests (does each test fail for its stated reason against
   HEAD, and does each named mutant die by the named test); D-A1.10's `not self._trade_only` scope
   (is `_trade_only` a real attribute with that meaning, and can the GC primary feed ever carry
   it); the planner's claim that the ES and NQ taps miss their whole requested set; the
   replacement S13 mutant (`Africa/Cairo`); S6's count-command substitute for a mutant; and the
   planner's self-correction that the two calendar functions sit 2 to 3 business days apart.
4. **Implementer fitness.** The implementer is GLM 5.3 Flash through Cline: every command under
   30 s, every FIND unique with an exact REPLACE, no conditional instruction, red test committed
   before green.
5. **Verdict**: PASS (no blocker and no major), or FIX-FIRST. Severity per finding, `file:line`
   against the plan, the command that established it, and the fix. Mark refuted candidates as
   refuted with the command. This is the last review round, so say plainly which findings must be
   fixed before dispatch and which can be a work-inventory row.

## Adjudication of leg 3 (main loop, 2026-09-18)

Report: `tasks/options-fixes-a-plan-review-2026-09-18.md` at `06f4bd00`. Verdict FIX-FIRST. All
twelve verified findings are accepted; none is disputed. The seven refutations (R1 to R7) stand
as the reviewer wrote them.

| Finding | Severity | Ruling |
|---|---|---|
| F1 false "GCQ6 trades until 2026-07-29" written into source | blocker | accept: `expiry_date` is a roll-style date, never call it a last trading day |
| F2 Premises row merges two claims, cites a scratchpad script | blocker | accept: split the row, evidence is a command in the tree |
| F3 rule boundary is an artefact; 16-case check cannot discriminate | blocker | accept, and it decides the rule (below) |
| F4 semantic change was not required | major | accept: change the input source only |
| F5 `>` vs `>=` unpinned | blocker | accept: pin the boundary with an on-the-day case |
| F6 mutation row 4 is an equivalent mutant for GC | blocker | accept: replace it with a killable mutant |
| F7 mutation row 5 names the wrong test | major | accept |
| F8 stale docstring in a surviving anchor test | minor | accept, fold in (same file, same step) |
| F9 S4a FIND matches 4 sites, no REPLACE block | blocker | accept: unique FIND and exact REPLACE |
| F10 S8a FIND matches 0 times at HEAD | blocker | accept: re-anchor on module-level text |
| F11 S12 `finally` sets `TZ` to the string `undefined` | blocker | accept: capture and restore the resolved zone |
| F12 Premises row names `_missing_monthly_roots` | major | accept: one name, `_missing_roots` |

**The anchor rule, decided (a coding decision, mine).** Keep the semantics the docstring at
`nats_options_feed.py:269-274` already states and change only where the monthly expiries come
from: an option on root R expiring on date E anchors to the first contract in
`calendar.contract_months` whose `calculate_option_expiry` is **on or after** E. That one rule
covers the weeklies and the serial monthlies (`OGX6` expiring 2026-10-27 anchors to `GCZ6`, and
`OGV6` expiring 2026-09-24 anchors to `GCV6`), it never reads the discovery payload, and it is
the instrument the repo has validated against two ingested monthly chains
(`contract_calendar.py:561-564`). Consequence: the 2026-09-25 weekly anchors to `GCZ6`. That one
case is *not measured and it matters*; the cost of being wrong is one chain with quotes and no
prints for at most a week.

**Open questions.** Q1 becomes a named follow-up in the plan with the date 2026-09-25. Q2 is a
check this session owns after the S12 fix lands (one full `npx vitest run`). Q3 needs a premise
row from the planner before S4 ships. Q4: the S3 fixture takes a relative date, by the plan's own
D-A1.2 reasoning.

## BRIEF (leg 4, plan revision, round 2)

You are revising an existing plan, not writing a new one. Read, in this order:
`tasks/options-fixes-a-plan-review-2026-09-18.md` (the review, whole),
`tasks/options-fixes-a-2026-09-18.md` (the plan), and "Adjudication of leg 3" above. Edit the
plan IN PLACE. Touch no source, test, config or migration file.

1. **Toolset preflight first (D484).** A uniquely named side-effect file in your scratchpad,
   checked by reading its CONTENT back; a stdout read-back whose empty output is impossible
   (`git rev-parse HEAD`); if either fails in Bash, use PowerShell for everything. Container
   execs from PowerShell only. `PYTHONPATH=src` on every Python command. Never open `.env.prod`
   or `.env.staging`, and never run a bare `docker compose config`.
2. **Close every finding F1 to F12** as ruled in the table above. For each, the fix the review
   proposes is the default; depart from it only with a stated reason.
3. **Rewrite A1 on the decided rule.** `settlement_contract` walks `calendar.contract_months` and
   returns the first contract whose `calculate_option_expiry` is on or after the option's expiry.
   Re-derive the plan's expiry-to-underlying table with a command kept in the tree or quoted in
   full in the plan (not a scratchpad path), and include the rows 2026-07-29, 2026-09-24,
   2026-09-25, 2026-09-28 and 2026-10-27. The red tests must pin: the boundary (an option
   expiring ON a monthly option expiry anchors to that month, F5), the 2026-09-25 case
   (`GCZ6`), a serial monthly (`OGX6` to `GCZ6`), and independence from the discovery payload
   (a missing monthly root changes no anchor). State the input-source change and the absence of
   a semantic change separately (F4). No sentence in any source comment or docstring may call
   `expiry_date` a last trading day (F1).
4. **Premises.** One claim per row, one label per row, evidence a command or `file:line`. Add the
   row "the 2026-09-25 weekly settles into GCZ6" labelled *not measured and it matters*, and a
   named follow-up: after A1 is live, watch that chain for a print or an OI row through one US
   session; the window closes 2026-09-25. Add the Q3 row: measure whether
   `_candidate_option_contracts()` minus the returned roots is normally empty on the ES and NQ
   UOA taps built at `options/feeds/factory.py:261`. If it is not, scope the missing-roots
   warning and status branch so they cannot fire as a recurring false alarm there, and say how.
5. **Mutation table.** Every row names a mutant at the seam the user observes, the test that
   must fail, and why that mutant is not equivalent (F6, F7).
6. **Implementer-facing text.** Every FIND block must match exactly once at HEAD; prove it with a
   count command per block and put the count in the plan (F9, F10). Every FIND has an exact
   REPLACE. No conditional instructions. No command over 30 s. S3's fixture takes a relative
   date (Q4). S12 restores the time zone it captured from
   `Intl.DateTimeFormat().resolvedOptions().timeZone` (F11), and the plan lists one full
   `npx vitest run` as a check owned by the dispatching session (Q2).
7. **Leave the CONTRACT unfrozen.** Add a `REVISION 2` line to the plan's STATUS block naming
   the review commit `06f4bd00`, and a short "Review round 1, disposition" table mapping each of
   F1 to F12 and Q1 to Q4 to the plan lines that close it, so the re-review can check the delta
   without re-reading 2,000 lines. Update that STATUS block as you go.

Return: a one-screen summary (what changed per finding, anything you could not close and why).
Do not commit; the dispatching session commits.

## Adjudication of leg 1 (main loop, 2026-09-18)

I read the whole report and re-read three load-bearing sites myself
(`nats_options_feed.py:276-291`, `engine.py:1089-1122`, and the captured bridge log). Verdicts
stand as the leg gave them, with one sharpening and one new hypothesis, both on item 6.

| # | Verdict | Cause in one line | Products | Package |
|---|---|---|---|---|
| 6 | defect | GC weeklies anchor off whatever monthlies discovery returned; OGV6 was missing, so all eleven near weeklies subscribed under `GCX6` and prints and OI stopped at 06:35:14Z | GC | A |
| 4b | defect, not reported | every bucket's hedging is computed without `oi_shift` (`engine.py:1120`) and those buckets are what the page shows; the 0.15-weighted OI SHIFT term is 0.0 on all 840 rows | all | A |
| 1a | defect | `serializers.py:604` maps `SHORT_DATED_OTM` to `SPIKE`; 56% of GC events and every ES and NQ event is that hidden type | all | A |
| 5 | defect, render only | `LadderBars.tsx:88-94` places the marker on a linear price axis over ordinal rows; same value as the header | all | A |
| 8b | latent defect | `products/format.ts:61-64` `fmtTs` pins no time zone; every other stamp on the page pins one | all | A |
| 8 | refuted | the clock is CAT by design (D20) and `· NY` is the killzone; my candidate was a misreading | - | - |
| 2 | by design | `PIPELINE_INTERVAL_SEC = 30*60`; GC 30 min, ES 20 min, NQ RTH only; 44 distinct values in 44 GC snapshots | all | B, optional |
| 4 | defect | `engine.py:598` returns 1.0 when call volume is 0; `pc_ratio = 1` iff call volume 0 on 840 rows; GC 193 of 382 | GC | B |
| 7 | defect, design gap | GEX is computed on OI the expiration ledger already withholds as stale; a one-sided residue saturates to -1.00 | GC today, gap on all | B |
| 3 | defect | calendar-day DTE `== 1` asks for a Saturday; 0 of 166 Friday snapshots carry `1dte` | all | B |
| 1b, 1c, 1d | defects | `SKEW_SHIFT` is constructed nowhere and `ACCUMULATION` is unreachable; the ratio shown is session volume over OI beside a print size, and 0.0 when OI is 0; `SHORT_DATED_OTM` severity is two-valued on a $150k gate | all | B |

**Item 6, sharpened (measured, evidence log line 8):** the bridge logged
`rithmic.discovery_timeout` for `option_contract: OGV6` at `2026-09-18T06:38:52Z`, 30 s after its
`symbol_search_request` at 06:38:22Z and about two minutes after the bridge cold start at
06:36:33Z. ES and NQ discovery timed out in the same window and still published partial payloads.
So the chain is: a cold-start discovery times out per root, the timed-out root is dropped from the
payload without failing it, and the Python anchor then substitutes the next monthly silently. The
fix has to cover both halves: the anchor must not depend on discovery completeness, and a
timed-out root must be retried or made loud.

**Item 6, new hypothesis, NOT measured:** `"GC" + root[2:]` may be wrong for serial months. By the
CME listing rule as I remember it, a serial-month gold option (Nov, `OGX6`) exercises into the next
cycle-month future (`GCZ6`), not into `GCX6`. The docstring's probe pinned only a cycle month
(`OGQ6` to `GCQ6`). On 09-17 the feed held 18 subscriptions under `GCX6` beside 19 under `GCV6`;
whether the `GCX6` ones delivered prints is one query (trades by expiry against subscribed
underlying). The planner measures this before locking the anchor rule.

**Decisions that come back to the operator (package B, plus one label in A):**

1. Item 6 now: restart the GC service to re-run discovery, or wait for the next scheduled
   discovery. Recommendation: restart; the bridge has been warm for nine hours, so the cold-start
   timeout should not recur, and waiting leaves GC prints, P/C and UOA dark for the rest of RTH.
2. Item 1a: the label for `SHORT_DATED_OTM`. Recommendation: `OTM`.
3. Item 3: the operator's requirement already rules that 1DTE means the next trading-day expiry.
   Open: do the UOA `0d/1d/7d` row labels and the `0 / ≤1 / ≤7 / >7` chips move to trading days
   too. Recommendation: yes, one definition everywhere.
4. Item 4: what P/C shows when call volume is zero. Recommendation: the dash used elsewhere, and
   PC TREND marked unavailable instead of +0.00.
5. Item 7: what 0DTE FOCUS shows when the OI is withheld as stale. Recommendation: fall back to
   the volume basis, and show n/a with the reason only when volume is also zero.
6. Item 1b: delete `SKEW_SHIFT` and `ACCUMULATION`, or build the IV-surface input. Recommendation:
   delete now, log the build as a work-inventory row.
7. Item 1d: a real severity ladder for `SHORT_DATED_OTM`, and on what axis. Recommendation:
   premium relative to the product's own rolling premium distribution, the way `VOLUME_SPIKE`
   already spreads over four levels.
8. Item 2: keep 30 min and show the delta since the last snapshot, or shorten the interval.
   Recommendation: keep it; the value is live, only sampled.

## BRIEF (leg 2, plan, package A)

Plan only, no source edits. Write the plan to `tasks/options-fixes-a-2026-09-18.md` with your
standard STATUS block first and refresh it as you go. Inputs: this file's Adjudication section and
the full report `tasks/options-bugs-2026-09-18-diagnosis.md` (items 6, 4 for the 4b sub-finding,
1, 5 and 8). Run the D484 three-part toolset preflight before trusting Bash.

**Scope, five deliverables, nothing else:**

- **A1, item 6.** GC weekly anchoring must not depend on which monthlies the current discovery
  payload happened to return, and a root whose discovery timed out must be retried or reported
  loudly rather than dropped. Measure first: (i) the serial-month hypothesis above, with trades by
  expiry against the underlying each was subscribed under on 09-16 and 09-17; (ii) where the
  timeout lives (bridge `CommandListener`, 30 s) and whether the Python side can see that a
  requested root is missing from the payload; (iii) whether a scheduled re-discovery exists and
  when it runs, because the leg's "about 22:00Z" carries no command. Prefer a Python-side fix;
  a bridge change is allowed if it is the right place, but no protobuf shape changes.
- **A2, item 4b.** The `all` bucket's hedging that reaches `OPTIONS_LADDER` must carry the same
  `oi_shift` term as the composite persisted to `public.hedging_pressure`. Decide between passing
  `oi_shift` into `_compute_bucket...` for `all` and shipping the real composite; check every
  reader of bucket hedging first (signals, specialists, Telegram, the top-bar hedging pressure).
- **A3, item 1a.** `SHORT_DATED_OTM` gets its own wire value and frontend label. The label text is
  one constant; use `OTM` as the working value, the operator may change it.
- **A4, item 5.** The zero-gamma marker in `LadderBars.tsx` is placed on the rows' ordinal axis by
  interpolating between the bracketing rows, clamped when out of range.
- **A5, item 8b.** `fmtTs` pins `Africa/Harare`, with a `process.env.TZ` arm like
  `SignalBoard.test.tsx:216-219`.

**Plan requirements (`AGENTS.md` binds):** a `## CONTRACT` block (deliverables, checks that decide
done, anti-goals) left unfrozen for the operator's session to freeze; a `## Premises` table, one
claim per row, labelled, each with its command or `file:line` and date; red test committed before
green for every deliverable, asserted at the seam the user observes (the published
`rithmic.command` payload, the serialized `OPTIONS_LADDER` and UOA payloads, the computed marker y,
the rendered time text); the mutation each test must kill. The implementer is GLM 5.3 Flash
through Cline: every step carries the exact text to find and its replacement, and no command it
runs may exceed 30 s, so file-scoped pytest and vitest only. The full suite, `npx tsc -b`, ruff
with `--no-cache`, and any deploy stay with the dispatching session. No emoji in code, comment
budget 3/15/50%, commit-message hook rules. State the deploy shape at the end: A1 and A2 need an
image rebuild, A3 needs both image and frontend, A4 and A5 are frontend only, and the frontend
ships only through `scripts/deploy.ps1`.

**Anti-goals:** package B items (P/C sentinel, 0DTE stale OI, 1DTE, UOA ratio and severity,
unreachable types, pipeline interval); any change to `BaseOptionsFeed`; any edit under `config/`
or `skills/`; any restart or deploy.

## BRIEF (leg 3, plan review, read-only)

Adversarial review of the PLAN `tasks/options-fixes-a-2026-09-18.md` before any code exists.
Findings only, no edits to the plan or to anything else. Write your report FIRST, with a STATUS
block, to `tasks/options-fixes-a-plan-review-2026-09-18.md`, and append each finding the moment it
is confirmed. Run the D484 three-part toolset preflight before trusting Bash. SELECT-only SQL, no
restarts, never open or render `.env.prod`. Do not spawn subagents. State the review shape in the
report: single leg, Opus at max, D252.

Spend depth where the risk is: A1 first (live subscription path), then A2 (what the page shows
against what the signal path uses), then the rest.

1. **A1, the anchor rule, the one open premise.** The plan locks "first `contract_months` contract
   whose calendar last-trade date is strictly after the option expiry" (its table near line 362).
   The repo calendar's dates (GCV6 2026-09-28, GCZ6 2026-11-25) are about a month earlier than the
   exchange's real last trading day, so they are roll-style dates, and the rule's behaviour hangs
   on them. The existing docstring at `nats_options_feed.py:269-274` states a different rule: a
   weekly settles into the underlying of the first monthly OG expiry on or after its own expiry.
   The two rules disagree on exactly one live case, the weekly expiring 2026-09-25 (after OGV6's
   09-24 expiry, before the calendar's 09-28): plan says `GCV6`, docstring rule says `GCZ6`. No
   tape settles it, because that weekly was subscribed under `GCX6` and got nothing. Try to settle
   it by measurement: the discovery payload on `rithmic.options.discovered.*` carries an
   informational per-instrument `underlying` from Rithmic's reference data; the bridge's
   `symbol_search` responses may log it; and past months have the same window (a weekly between a
   monthly option expiry and the calendar date) if any exists in `public.options_trades` or
   `booksmart_data.oi_daily` history. If it cannot be measured, say which rule is safer and why,
   and whether the monthly OG expiry can be computed from the calendar so the docstring rule
   survives without reading discovery.
2. **A1, the rest.** Does the published `rithmic.command` red test (S1c) fail today for the stated
   reason and would it catch a regression that returns quotes but no prints? Is "report loudly, no
   retry" actually loud: who reads `current_options_status`, does a missing root reach monitoring
   or Telegram, and what does the new branch do on the ES and NQ UOA taps built at
   `options/feeds/factory.py:261`?
3. **A2.** Every reader of bucket hedging: confirm nothing on the signal, specialist or Telegram
   path changes value, and that `dict(all_hedging)` closes the `json.dumps` cycle the plan names.
4. **All steps, implementer-facing.** The implementer is GLM 5.3 Flash via Cline with a 30 s kill
   per command. For every step: does the find text match the file at HEAD byte for byte and
   exactly once, is the verify command file-scoped and under 30 s, is red committed before green,
   and does the named mutation kill the named test at the seam the user observes? Flag any step
   that leaves the implementer a decision.
5. **Premises table.** One claim per row, label honest, evidence a command or `file:line` and not
   a citation to another document. A load-bearing claim missing from the table is a blocker.
6. **Anti-goals and STOP conditions.** No `BaseOptionsFeed` change, no `config/` or `skills/`
   edit, nothing from package B.

Verdict vocabulary: PASS means no blocker and no major. State the cull (raw findings, verified,
refuted). Final message: verdict, then blockers and majors one line each.

## BRIEF (leg 1, diagnosis, read-only)

You are diagnosing seven operator-reported defects on the OPTIONS page of the BookSmart dashboard.
`AGENTS.md` is loaded for you; its premise traps bind, and these matter most here: the DB command
and the three-schema trap (ask `information_schema` which schema owns a table), container execs
from PowerShell and never the Bash tool, `docker logs --tail 200` first and check the newest
stamp, never open or render `.env.prod` (no `docker compose config`), `PYTHONPATH=src`, and the
host clock being UTC+2. GC options come from Rithmic through the bridge; ES and NQ come from the
delayed CBOE feed, and NQ is `rth_only=True`.

**Toolset preflight first (D484, three parts):** a uniquely named side-effect file in your
scratchpad whose CONTENT you read back, an impossible-empty stdout check (`git rev-parse HEAD`),
and re-probe after any empty return. If Bash fails either half, use PowerShell for everything.

**Write the report incrementally.** Your FIRST write is
`tasks/options-bugs-2026-09-18-diagnosis.md` with a STATUS block (items done, item in progress,
next command). Append each item's finding the moment it is confirmed and refresh STATUS after
each. Your final message is a courtesy; the file is the deliverable. If your context is getting
heavy, finish the current item, update STATUS and return; a follow-up leg resumes from the file.

**Hard limits.** Read-only. No edit under `src/`, `config/`, `skills/`, `frontend/`, `scripts/`
or `deploy/`. No restart, recreate, deploy or build. SELECT-only SQL. Do not fix anything; the fix
is planned and dispatched separately. Do not spawn subagents.

**Method.** Follow the `diagnose` skill for each item: Phase 0 is one grep over `tasks/` and
`docs/` for the symptom's own identifier, Phase 1 is a command run and its output pasted before
any theory, then ranked falsifiable hypotheses and a control. An absence is not a finding: for any
"nothing arrived" claim, state what the healthy case returns for the same query
(`PYTHONPATH=src python scripts/tape_coverage.py --days 7` exists for bar presence; options need
their own control, e.g. the same query over a day the operator did not complain about). Label
every claim **measured**, **mechanism** or **observed**. Check each item on all three products,
not only GC. Read the "Facts read off the screenshot" section above before starting.

**Order (time-sensitive first):**

- **Item 6, options tape dark.** Identify which frontend panel is the "options tape" and its
  full data path (feed, detector, NATS or event bus, persistence, WebSocket message, component).
  Measure today's flow per product against the previous three trading days: rows per hour in the
  relevant tables, newest row per product, the options feed's own log events, and the bridge's
  options subscription state for GC. Find when it stopped and why. Note that GC weekly roots roll
  and that a Friday is where an expiry-root or subscription refresh defect would show.
- **Item 7, 0DTE GEX regime.** Trace the 0DTE FOCUS composite from computation to render. Why is
  GEX REGIME -1.00 with every other component 0.00, why do only far-OTM-looking put strikes carry
  bars with spot at 4392, and what does the 0DTE bucket contain today (which expiry, how many
  strikes, OI present or zero)? Same-day expiries carry prior-day OI, and `GEX BASIS oi` is
  displayed, so test whether an OI-basis calculation on a fresh or expiring chain yields zero.
- **Item 2, net GEX cadence.** Where net GEX is computed, on what trigger or interval, per
  product; the measured cadence and the count of distinct values over the last 24 h from whatever
  is persisted; how the header receives it (push or poll, which message). Say whether "barely
  changes" is cadence, an OI basis that only moves once a day, a stale snapshot (`SNAP AGE 19m`),
  or a defect.
- **Item 4, P/C always 1.00.** Trace the header and footer P/C to its source field. Measure its
  stored history per product. Find why it is 1.00: a default or fallback, a ratio of two equal or
  empty things, a clamp, or a formatter. PC TREND and OI SHIFT both reading +0.00 in both
  composites is probably the same cause; confirm or refute.
- **Item 5, zero gamma mismatch.** Trace both the header ZERO-Γ value and the ladder's ZERO-Γ
  marker. Different computation, different DTE bucket, different snapshot, or a rendering defect
  where the marker snaps to a row in a non-contiguous strike list (4359.1 is nearer the 4375 row
  than the 4380 row it is drawn on)?
- **Item 1, UOA types.** Enumerate every UOA alert type the code defines and each one's trigger
  condition and thresholds, per product config. Count alerts by type and product over the last 14
  days. For each type that never fires, decide between: threshold out of reach of the live
  distribution (measure how close the data comes), a dead or unreachable code path, or a missing
  input (for example a type needing trade-level prints, sweeps or OI change that the delayed CBOE
  chain or the Rithmic BBO stream cannot supply). Also judge whether the displayed ratios are sane:
  `20/0 (0.0×)` and `13/1 (281.0×)` suggest volume over a zero or near-zero OI, and every row being
  MEDIUM suggests the severity ladder is not discriminating either.
- **Item 3, 1DTE on Friday.** Find where DTE is computed and bucketed, backend and frontend.
  Calendar days or trading days? What does the 1DTE tab contain on a Friday now? The requirement:
  on a Friday, 1DTE shows the next Monday expiry, meaning the next trading-day expiry, so check
  whether `products.MarketHoursSpec` or an existing exchange calendar already gives the holiday
  handling (next Monday a holiday means Tuesday). State every site that would need to change,
  including the UOA `DTE` filter chips (`0`, `≤1`, `≤7`, `>7`) and the `0d`/`1d`/`7d` row labels.
- **Item 8, candidate.** The header clock shows host local time labelled `NY`. Confirm or refute
  in one look at the component; if the UOA row times are also local rather than NY, say so.

**Report shape, per item:** the symptom; a verdict of defect, calibration, by design, or data;
root cause with `file:line` and the identifier; evidence as command plus pasted output; hypotheses
ruled out and how; the control; which products it applies to; the exact proposed change; and the
red test that would pin it, with the assertion that must fail, written at the seam the user
observes. Where a fix is a decision about what the trader should see rather than a coding call,
say so and give the options.

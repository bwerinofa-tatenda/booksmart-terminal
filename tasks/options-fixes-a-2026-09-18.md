# Options page, package A fix plan (2026-09-18)

```
STATUS: implemented and verified on its branch (priority row 4). S1 to S13 are committed on
  `options-fixes`, with one test fix of mine on top; every CONTRACT check and the full Python
  suite pass. The branch waits for package B and then the second batch's review and deploy. The
  CONTRACT is FROZEN 2026-09-26
LAST UPDATED: 2026-09-27T09:50:16Z, the two promised rows settled. Before that, 01:41:29Z at
  the full suite's result
DONE:
  - plan revision 3 closed at `8e2ce1af`; the DOWNSTREAM line at `793a64ca`
  - worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-options-fixes`, branch
    `options-fixes` cut at `0f0f5e04`; `npm ci` in its `frontend/` (383 packages); vitest warmed
  - baselines there: the four-file selection 121 passed; `tests/e2e/test_uoa_contract.py` 9
    passed; S1's selector `5 passed, 75 deselected`; S6's four files 41 passed
  - the FIND-count instrument at `0f0f5e04`: `rows=35`, `not_resolved=0`, exit 0
  - the S1 to S8 leg (dispatched 23:43:15Z, log `scratchpad\oa-leg.log`) ended 23:55:09Z, exit 0,
    every count as planned, tree clean: S1 `741199c8`, S2 `ac834edf`, S3 `c89eae79`, S4
    `1fdf9a48`, S5 `596b5878`, S6 `bb4636d2`, S7 `5e91742c`, S8 `4b483e47`; the CONTRACT's
    four-file selection `130 passed`. It reported two things: test_hygiene refused S3's
    `assert feed._missing_roots == []` and the leg added a one-line `# hygiene:` reason above it;
    and S5b's FIND text is not the file's last assertion, so the two new tests sit mid-file under
    the `#68` banner
  - the S9 to S13 leg (dispatched 2026-09-26T23:58:10Z on Space Bunny, log
    `scratchpad\oa-leg2.log`, last written 00:01:26Z) committed all five as planned: S9
    `1f4b06fa`, S10 `8e016676`, S11 `32530a1b`, S12 `916594fa`, S13 `ebb1c243`
  - the mutation tables, the session's: S2 (4 mutants), S4 (5), S6 (3) and S8 (3) at `4b483e47`
    in the detached worktree `booksmart-oa-mut` (`scratchpad\oa-mutants-2.txt`), and S11 (4) and
    S13 (3) at `ebb1c243` (`scratchpad\oa-fe-mutants.txt`). All 22 KILLED by their named tests,
    every file restored. Each red commit run alone failed with exactly its named tests: S1 `4
    failed, 5 passed, 75 deselected`, S3 `2 failed, 84 deselected`, S5 `2 failed, 12 passed`, S7
    `1 failed, 9 passed`, S10 `3 failed | 11 passed`, S12 `1 failed | 12 passed`
  - `1f898b90`, mine: the S3 tap test asserted on the feed's private `_missing_roots` behind the
    leg's `# hygiene:` pragma. It now asserts through the log, and a two-site mutant only the new
    assertion can see (`scratchpad\oa_tap_probe.py`) is KILLED
  - the CONTRACT checks at `1f898b90`: the four-file selection `130 passed`; ruff clean; `npx tsc
    -b` exit 0; the two vitest files `14 passed` and `13 passed`; the session's whole
    `npx vitest run` `200 passed` files and `2702 passed` tests (`scratchpad\oa-vitest.log`).
    Resilience: the only removed assert, expect or test-name lines in the diff from `0f0f5e04` are
    the anti-goals' allowances (the fmtTs shape assertion and its test name, replaced by S12; the
    S2e `underlying` assertion, base `test_rithmic_feed.py:1064`; the A1.2b rename, base `:613`),
    S2f moves the one OGQ6 date (base `test_uoa_tap_wiring.py:334`), and the six assertions at
    base `test_rithmic_feed.py:560-620` are present verbatim at `1f898b90`
  - the session's full Python suite at `1f898b90` (01:35:26Z to 01:40:43Z): `8417 passed, 1
    skipped, 26 deselected`, exit 0 (`scratchpad\oa-full-suite.txt`); the mutation worktree
    `booksmart-oa-mut` is removed
  - the two `docs/work-inventory.md` rows this plan promised, settled at package B's close
    (2026-09-27): D-A1.10's is **DE-81** (`4ab3be94`). D-A3.4's is not written, because its
    exposure is gone: package B's `78398e71` moved both mocks to the wire vocabulary,
    `['SPIKE', 'BLOCK', 'OTM']` (`services/mock/history.ts:549`, `mock/fixtures/events.ts:479`)
NEXT: nothing in this package. Package B (`tasks/options-fixes-b-2026-09-19.md`) goes on the same
  branch, and its record owns what happens next
REVISION 3: revised against the round-2 review
  `tasks/options-fixes-a-plan-review-r2-2026-09-18.md` (verdict FIX-FIRST, 3 blockers, 3 majors,
  4 minors, 11 refuted), raw report committed at `8ddf4596`, adjudicated in
  `tasks/options-bugs-2026-09-18.md` "Adjudication of leg 5". All ten findings G1 to G10 accepted;
  G7 and G3 are ruled STRICTER than the review. There is no round 3. The disposition table for G1
  to G10 sits directly under the round-1 one. The CONTRACT stays UNFROZEN; this revision changes
  five of its lines (the pytest selection gains a fourth file, the resilience bullet is restated,
  and three anti-goals are widened), all five listed in that table.
REVISION 3 PROGRESS (a dead leg resumes from here; each line lands only after the edit is saved):
  - G2, G6, G3, G7 corrected inside the S2 REPLACE blocks; S2e (G1) and S2f (G8) written as named
    steps with FIND/REPLACE and S2's verify widened to two files
  - G6: the "A1 design, locked" sentence bounded, the S1b test renamed to
    `..._reads_no_other_root_from_the_payload` in both places it appears
  - G5: the `get_front_month` Premises citation moved to `:308` and `:341`
  - G3: command D rewritten to print weekdays AND `_is_business_day` days, re-run and re-quoted;
    the four downstream "2, 3 and 3" restatements corrected to 1 or 2
  - CONTRACT: four-file pytest selection, resilience bullet restated, three anti-goals widened
  - G4: the fifth docstring allowance added to S2d, `base.py:566-568` recorded as not-ours
  - G9: the seam test added to S5b, S5's expected red is `2 failed, 12 passed` with both reasons
    quoted, the call-site mutant is row 3 of S6's table, the refuted "no unit mutant kills it"
    premise is corrected in place
  - G10: S10's append anchored on the file's last test
  - the instrument is saved at `tasks/options-fixes-a-find-count.py`; this file's duplicate copy of
    its source is deleted, and the section now points at the file
  - the "Review round 2, disposition" table is written, with the five CONTRACT edits and the
    REPLACE-block sweep recorded under it; the round-1 F1 row is superseded in place, because it
    quoted the day count G3 refuted
  - DONE: the instrument output is pasted; close-check counts re-run green; nothing committed
REVISION 2: revised against the round-1 review
  `tasks/options-fixes-a-plan-review-2026-09-18.md` (verdict FIX-FIRST, 8 blockers, 3 majors, 1
  minor), raw report committed at `06f4bd00`, adjudicated in
  `tasks/options-bugs-2026-09-18.md` "Adjudication of leg 3". The disposition table for F1 to F12
  and Q1 to Q4 sits directly under the CONTRACT block. The CONTRACT stays UNFROZEN; this revision
  does not change its words.
REVISION 2 LAST UPDATED: on disk now - "A1 design, locked" rewritten on the decided rule; the stale `G5WN6`
  working note corrected; the 11-row simulation table rewritten with a `discriminates?` column;
  the A1 Premises table rewritten with commands A, B and C quoted in full plus the Q1 follow-up
  and the Q3 rows; D-A1.1, D-A1.2 and D-A1.3 revised and D-A1.10 added; CONTRACT deliverable 1
  reworded to the decided rule (the block is UNFROZEN, so this is allowed, and it is listed in the
  disposition table); S1 and S2 rewritten (three red tests with measured first-failing cases, the
  `settlement_contract` body on the decided rule, the fourth docstring F8 asked for, and the S2
  mutation table with a "why it is not equivalent" column); S3 rewritten (relative-dated fixture
  plus the second red test `test_trade_only_tap_never_reports_missing_roots`); S4a, S4b and S4c
  rewritten (unique three-line FIND, the `not self._trade_only` scope, the inert-by-construction
  note on the status branch, and a five-row mutation table with no conditional rows); S6, S8, S9,
  S11, S12 and S13 rewritten (S8a re-anchored at column 0, S9 given one whole-block FIND instead of
  the brace trick and its either-is-acceptable clause, S12 restoring the resolved zone, and every
  mutation table carrying a "why it is not equivalent" column with no conditional rows); the
  "Review round 1, disposition" table added directly under the CONTRACT; commands D and E added to
  Premises A1, and the false "one business day apart by construction" claim corrected there with
  its measurement; the "futures LTD" shorthand defined once and the two prose sentences that gave a
  date under that label re-worded (F1, wider than the review asked); and, last, the "FIND-block
  uniqueness, counted at HEAD" section S4a and S8a cite, with its instrument and 31-row output.
ROUND-2 MEASUREMENTS ALREADY BANKED (do not re-derive these if this leg dies):
  - Three-rule anchor table, 14 dates: decided and revision 1 disagree on **2026-09-25 only**
    (GCZ6 vs GCV6). Futures-LTD-on-or-after additionally breaks 2026-07-29 (GCQ6, refuted by the
    measured healthy `G5WN6`) and 2026-09-28. Command quoted in full under Premises A1.
  - F5: the `>=` -> `>` mutant dies at 2026-07-28 (`OGQ6` -> `GCQ6`) and at 2026-09-24
    (`OGV6` -> `GCV6`). Both are on-the-day cases.
  - F6: the old row-4 mutant (`month + 1`) is still EQUIVALENT under the decided rule, because
    `calculate_option_expiry(M)` always lands in month M-1, so the first iteration is unreachable
    for GC. Replacement killable mutant: `calculate_option_expiry` -> `calculate_expiry` (the
    futures LTD), killed by the 2026-09-25 case alone.
  - F7: the front-month mutant SURVIVES `..._weekly_past_monthly_boundary` (the test revision 1
    named) and kills `..._monthly_uses_settlement_contract` and
    `..._weekly_back_half_of_monthly_window`.
  - Q3 is MEASURED and the answer is bad: on the persisted 2026-09-18 chains,
    `_candidate_option_contracts()` minus the returned roots is `['ESU6','ESV6']` on the ES tap
    (0 of 2,160 instruments) and `['NQU6','NQV6']` on the NQ tap (0 of 826). GC's is `['OGV6']`,
    which is the real defect. So the S4 warning and status branch MUST be scoped, and the scope is
    `not self._trade_only`.
REVISION 1 STATUS (kept, superseded by the lines above): complete. Risks / escalation was the last
  section on disk. The file held, in order: CONTRACT (unfrozen), Working notes, Premises (six
  sub-tables plus two added while writing Steps and Risks), Decisions (D-A1.1 to D-A5.3 plus
  D-A1.5 and D-A4.5), Steps S1 to S13, and Risks / escalation.
TOOLS: Bash and PowerShell both answered the D484 three-part probe at 2026-09-18 (side-effect
  file `probe-opusplan-k7m2q.txt` content read back; `git rev-parse HEAD` -> a5cfeb814c2c...;
  `wc -l AGENTS.md` -> 1054 in Bash, 1055 lines via PowerShell Get-Content). Container execs go
  through PowerShell per AGENTS.md. Re-probed PowerShell while writing Steps: `(Get-Content
  <plan>).Count` -> 657 and `git rev-parse --short HEAD` -> a5cfeb81, both non-empty. Re-probed
  Bash at the close of revision 2 with the two impossible-empty checks: `git rev-parse HEAD` ->
  f3dc39b1361914ef5eb54634d27d7604617721ca and `wc -l` on this file -> 3103, both non-empty, so the
  counts quoted in "FIND-block uniqueness" were read from a live shell.
DECIDED:
  - A1 anchor rule, REVISED in round 2 and now the operator's ruling: **on-or-after over
    `calculate_option_expiry`**, calendar-derived, implemented as
    `GCOptionSymbology.settlement_contract`, with `_underlying_for_root` collapsed to one
    delegating body. Revision 1's strictly-after-futures-LTD rule is SUPERSEDED (F3). The
    serial-month hypothesis is unaffected and stays CONFIRMED by open interest.
  - A1 second half: report loudly, do NOT add a retry. Three reasons recorded below. Round 2 adds
    D-A1.10: the report is scoped to `not self._trade_only` so it cannot fire on the ES/NQ taps.
  - A2: pass the already-computed composite into `_compute_buckets` as `all_hedging` and reuse a
    `dict()` copy of it for the `all` bucket. Reader census done; no signal path is affected.
  - A3: one-line map change to `"OTM"` in `_UOA_SIGNAL_TYPE_MAP`, which serves both the live and
    the history wire path. No frontend code change: the label is the wire value, measured.
  - A4: extract an exported pure `zeroGammaY()` from `LadderBars.tsx` and place the marker by
    interpolating the ORDINAL row axis, clamped. Measured 27 px / 26.6 points of error live.
  - A5: pin `timeZone: 'Africa/Harare'` in `fmtTs`. Nine consumers inherit the drift today.
  - The CONTRACT block ships UNFROZEN. The orchestrating session dates it after review.
  - (2026-09-26, dispatch) The implementer is Space Bunny through opencode Zen at max effort, the
    operator's ruling for the priority list (`tasks/operator-rulings.md`, `4d058712`), so a leg's
    command may run 120 s. S1 to S8 are one leg and S9 to S13 a second, both in the worktree.
    Every mutation table is the session's, run after the leg, never the leg's. The commit
    messages are files in the worktree root, `oa-msg-s1.txt` to `oa-msg-s8.txt`.
OPEN: nothing about the design; no blocker. The three dispatching-session items below are
  RESOLVED (2026-09-26): 1 in the worktree after `npm ci`, 2 warmed, 3 frozen at dispatch.
  The original text:
  1. Decide where S9 to S13 run. A fresh worktree has no `frontend/node_modules`, and `npm install`
     is minutes against a 30 s per-command ceiling, so those five steps stall with nothing to show.
     Run them in the main checkout, or install into the worktree first.
  2. Warm the vitest cache with one run from `frontend/` before dispatch. Cold measured 39 s, warm
     2.5 s.
  3. Freeze the CONTRACT block by dating its `**FROZEN:**` line after review, before the first
     implementation commit.
DOWNSTREAM (2026-09-24): A1 changes GC's root anchoring, which feeds the options regime and walls.
  `tasks/options-reversal-2026-09-24.md` Phase 2 restarts its session count at this package's
  deploy, so record the deploy time in that file's STATUS.
```

## CONTRACT

**FROZEN:** 2026-09-26

### Deliverables

1. **A1 (item 6) — GC option roots anchor to the calendar, and a missing monthly root is
   reported.** `_underlying_for_root` returns the first contract in the product calendar's
   `contract_months` cycle whose `calculate_option_expiry` is on or after the option expiry,
   computed from the calendar alone and never from `_expiry_by_root`. A chain subscribe whose
   requested monthly roots are absent from the discovery payload logs a WARNING naming them and
   makes `current_options_status` report degraded, on feeds where `trade_only` is False.
2. **A2 (item 4b) — the `all` bucket's hedging carries the composite's `oi_shift`.** The hedging
   dict the `all` bucket publishes on `OPTIONS_LADDER`, persists in `bucket_metrics` and shows the
   specialists carries the same `oi_shift_score` as the composite persisted to
   `public.hedging_pressure`. The four other buckets are unchanged.
3. **A3 (item 1a) — `SHORT_DATED_OTM` gets its own wire value.** `_UOA_SIGNAL_TYPE_MAP` maps it to
   `"OTM"` instead of colliding with `VOLUME_SPIKE`'s `"SPIKE"`, on both the live and the history
   UOA paths.
4. **A4 (item 5) — the zero-gamma marker sits on the ladder's ordinal row axis.** Its y is
   interpolated between the two rows bracketing the zero-gamma price and clamped to the end rows
   when the price sits outside them.
5. **A5 (item 8b) — `fmtTs` pins `Africa/Harare`**, like every other time surface in the app.

### Checks that decide done

- Every deliverable has its failing test committed **alone and first**, so the red state is in git
  history, and the test asserts at the seam the user observes: the published `rithmic.command`
  payload (A1), the serialized `OPTIONS_LADDER` payload and the persisted `bucket_metrics` (A2),
  the serialized UOA payload (A3), the computed marker y (A4), the rendered time text (A5).
- `PYTHONPATH=src python -m pytest tests/options/test_rithmic_feed.py tests/options/test_gex_buckets.py tests/e2e/test_uoa_contract.py tests/options/test_uoa_tap_wiring.py -q` passes.
- `node node_modules/vitest/vitest.mjs run src/products/format.test.ts src/components/micro/micro.test.tsx` passes, run from `frontend/`.
- `npx tsc -b` passes, run from `frontend/`.
- `python -m ruff check --no-cache src tests` passes.
- Each mutation named in Steps, applied to the finished fix, makes the named test fail, and is
  reverted.
- The six pre-existing assertions in `tests/options/test_rithmic_feed.py:560-620` are unchanged in
  the diff, and **the only two assertions A1 edits anywhere are the two named in Steps S2e and
  S2f**, each of which asserted a value the decided rule makes wrong. Every other pre-existing
  assertion in the four test files above survives A1 untouched. That is the resilience evidence for
  A1, stated as what it is: a partial one, because two assertions did move and a check that hid
  them would be worth nothing.
- **Owned by the dispatching session, not by the implementer:** one full `npx vitest run` from
  `frontend/`, after S13 lands, passes. The implementer never runs it. Cold it measured 39 s and
  warm 2.5 s, and the implementer's per-command kill is 30 s, so handing it over is handing over a
  command that can only report a timeout. This is the check that closes the round-1 review's Q2:
  `fmtTs` has nine consumers and the file-scoped runs in S13 reach two of them, so only a whole-suite
  run can say whether pinning the zone moved a rendered string somewhere else.

### Anti-goals

- No package B item: P/C sentinel, 0DTE stale OI, 1DTE, UOA ratio and severity, unreachable
  signal types, pipeline interval.
- No change to `BaseFeed` or `BaseOptionsFeed`, and no **behaviour** change to
  `EquityIndexOptionSymbology`. Its `settlement_contract` docstring is corrected, and nothing else
  in that class is touched.
- No Rithmic protobuf shape change and no Python Rithmic path.
- No edit under `config/`, `skills/`, `deploy/`, or any `.env*` file.
- No restart, build, deploy, or `npm run build`.
- No retry of a timed-out discovery root, and no new scheduled re-discovery job.
- No `oi_shift` term for the `0dte`, `1dte`, `weekly` or `monthly` buckets.
- No frontend source change for A3 and no update to the mock fixtures' signal-type vocabulary.
- No `hourCycle` option added to `fmtTs`, and no change to the other eleven pinned time sites.
- No edit to an existing `assert` or `expect` line, except three, each named in a step and each
  because the decided rule makes the value it asserts wrong: the `fmtTs` shape-only assertion Step
  A5.2 replaces, the `underlying` assertion Step S2e replaces, and the `OGQ6` date assertion Step
  S2f replaces. (One until round 2; the other two are review findings G1 and G8.)
- No rename of an existing test and no rewording of an existing docstring, except the one rename
  and five docstrings named in Step A1.2b. (Three until round 1's F8 made it four; the fifth is
  `EquityIndexOptionSymbology.settlement_contract`'s, which review finding G4 named, and it is the
  one allowance that is not in `tests/options/test_rithmic_feed.py`.)
- The six assertions in `tests/options/test_rithmic_feed.py:560-620` do not move.

## Review round 1, disposition

Round-1 report: `tasks/options-fixes-a-plan-review-2026-09-18.md`, committed at `06f4bd00`. Verdict
FIX-FIRST, 8 blockers, 3 majors, 1 minor, all twelve accepted and none disputed. Rulings:
`tasks/options-bugs-2026-09-18.md:105-140`. Sections are named rather than line numbers, because
line numbers move with every edit to this file.

| # | finding | closed in | what changed |
|---|---|---|---|
| F1 | a measurably false "GCQ6 trades until 2026-07-29" written into production source | S2a docstring; S1b `..._weekly_ignores_the_discovered_monthlies` docstring; the shorthand note under "A1: the rule simulated against every measured case" | both date sentences are gone. No source comment or docstring in this plan calls `expiry_date` a last trading day; the S2a docstring now says `calculate_expiry` is a roll-style date landing after the option termination, and the test docstring names it `GCV6`'s own `expiry_date`. ⚠️ **Superseded in round 3, and the old wording is kept here so the change is legible:** this row read "landing 1 to 3 business days later", which G3 measured to be a weekday count wearing a business-day name and G7 then ruled out of shipped text entirely. No REPLACE block quantifies the gap any more; the measured figure lives once, under "Corrections to the notes above, re-measured while building the Premises table". The same mislabel in this plan's OWN prose was fixed too, wider than the review asked: the two sentences that gave dates as a "futures LTD" now name `calculate_expiry`, and the note defines the shorthand once for the three places it survives as a name or a quotation |
| F2 | a Premises row merged two claims and cited a scratchpad script | Premises "A1, item 6"; commands A to E | split into one-claim rows. The three scratchpad citations became command E, quoted in full with its output. Commands A, B, C, D and E are all in the document, none behind a path |
| F3 | the rule's boundary was an artefact and the 16-case check could not discriminate | "A1 design, locked"; "A1: the rule simulated against every measured case" | rule replaced with on-or-after over `calculate_option_expiry`. The superseded rule is kept visible with F3's reason. The simulation is now 11 rows with a `discriminates?` column, and the three-rule table names the two rows that carry the argument |
| F4 | the semantic change was not required | "A1 design, locked", final two paragraphs | the input source changes, the semantics do not. Stated as two separate paragraphs, with the shipped docstring at `nats_options_feed.py:269-271` as the evidence that the on/after weekly rule was already the intent |
| F5 | `>` against `>=` was unpinned | S1b test 1; S2 mutation table row 1 | the boundary is an option expiring ON a monthly OG termination. Measured: the mutant dies at 2026-07-28 (`OGQ6`) and 2026-09-24 (`OGV6`), both already in the suite |
| F6 | mutation row 4 was an equivalent mutant for GC | S2 mutation table, plus two Premises rows | the `month + 1` mutant is re-measured EQUIVALENT under the decided rule and REMOVED, with the mechanism recorded (`calculate_option_expiry(M)` always lands in month M-1). Replaced by `calculate_option_expiry` to `calculate_expiry`, measured `KILLED_BY=['N5']` |
| F7 | mutation row 5 named the wrong test | S2 mutation table | measured: the `get_front_month` mutant SURVIVES `..._weekly_past_monthly_boundary`. The row now names `..._monthly_uses_settlement_contract` and `..._weekly_back_half_of_monthly_window` |
| F8 | a stale docstring in a surviving anchor test | S2d, fourth docstring; CONTRACT anti-goal | the anti-goal moved from three docstrings to four, which is a CONTRACT edit made while the block is unfrozen |
| F9 | the S4a FIND matched four sites and had no REPLACE | S4a; "FIND-block uniqueness, counted at HEAD" | a three-line FIND with an exact REPLACE, counted at 1 |
| F10 | the S8a FIND matched zero sites at HEAD | S8a; "FIND-block uniqueness, counted at HEAD" | re-anchored at column 0, where the map actually sits (`serializers.py:599-606`), counted at 1 |
| F11 | the S12 `finally` set `TZ` to the string `"undefined"` | S12 | captures and restores `Intl.DateTimeFormat().resolvedOptions().timeZone`. The defect is measured in the node run quoted in that step: restoring the old way leaves the worker in `Etc/Unknown` |
| F12 | a Premises row named a field `_missing_monthly_roots` | Premises "A1, item 6"; S4a, S4b, S4c | one name everywhere, `_missing_roots`. `rg _missing_monthly_roots` over this file returns nothing |
| Q1 | does the 2026-09-25 weekly really settle into `GCZ6`? | Premises "A1, item 6", the row labelled *not measured and it matters*; follow-up F-A1-Q1 | named follow-up owned by the dispatching session, window closes 2026-09-25, with the refuting query written out |
| Q2 | does pinning the zone move a rendered string anywhere else? | CONTRACT, "Checks that decide done", last bullet | one full `npx vitest run` from `frontend/`, owned by the dispatching session, never handed to the implementer |
| Q3 | is the missing-roots set normally empty on the ES and NQ UOA taps? | Premises "A1, item 6", four rows; D-A1.10; S4b; S4c | measured NON-empty on both, and it is the whole requested set. The warning and the status branch are scoped to `not self._trade_only`, with their own red test and their own mutation row |
| Q4 | should the S3 fixture take a relative date? | S3 | yes, and it does |

**Two CONTRACT edits were made in this revision, both while the block is UNFROZEN and both listed
here so the freeze reviewer can see them.** Deliverable 1 changed from "whose last trade date is
strictly after the option expiry" to "whose `calculate_option_expiry` is on or after the option
expiry ... on feeds where `trade_only` is False" (F3 and Q3). The docstring anti-goal changed from
three to four (F8). One check was ADDED, the full `npx vitest run` owned by the dispatching session
(Q2). Nothing was removed.

## Review round 2, disposition

Round-2 report: `tasks/options-fixes-a-plan-review-r2-2026-09-18.md`, committed at `8ddf4596`.
Verdict **FIX-FIRST**, which that report defines as not passing, since its PASS is no blocker and no
major: 3 blockers, 3 majors, 4 minors, culled from 21 candidates with 11 refuted. All ten accepted,
none disputed, and **G7 and G3 are ruled STRICTER than the review asked**. Rulings: `tasks/options-bugs-2026-09-18.md`,
"Adjudication of leg 5". **There is no round 3.** Steps and sections are named rather than line
numbers, because line numbers move with every edit above them; the index under the table is a
convenience taken at revision 3 and is not the address.

| # | finding | closed in | what changed | closing command, measured |
|---|---|---|---|---|
| G1 | BLOCKER. S2 green breaks `TestOptionsCommandPayloads::test_subscribe_options_underlying_command_shape` (`tests/options/test_rithmic_feed.py:1044-1073`) while S2's Verify says "Expected: all pass" | new step **S2e**; S2 Verify; the S2 commit-table row and the warning paragraph under it; CONTRACT check selection; CONTRACT assert anti-goal | the test pairs a hardcoded `expected_underlying = "GCQ6"` with a relative `now() + 54 days` expiry, so **no literal answer can be written at all**: the assertion becomes a property, `cmd["underlying"][:2] == "GC"` with the month letter in `GJMQVZ`, and its message names the expiry that produced the answer. The review's option (b), a fixed past expiry carrying the literal `GCQ6`, is REFUTED here and the reason is recorded in Premises: `_filter_discovered_options` drops `dte < 0` (`nats_options_feed.py:1016-1085`), so the step's own `assert len(sub_cmds) == 1` would fail instead. The repair sits INSIDE the S2 green commit, measured green at HEAD and at S1 red, so no commit in the sequence leaves this test red | `python -m pytest tests/options/test_rithmic_feed.py tests/options/test_gex_buckets.py tests/e2e/test_uoa_contract.py tests/options/test_uoa_tap_wiring.py -q` at the applied end state: **`130 passed in 4.57s`** |
| G8 | BLOCKER. `test_gc_underlying_for_root_unchanged` (`tests/options/test_uoa_tap_wiring.py:330-342`) goes red at the end state **with every declared check green** | new step **S2f**; CONTRACT check selection, which gains the fourth file; CONTRACT resilience bullet; the S2 commit-table row | the fixture expiry moves from `datetime(2026, 8, 25, 17, 30)` to `datetime(2026, 7, 28, 17, 30)`, which is `OGQ6`'s own termination, so the test keeps its `_unchanged` name honestly: GC's answer for an option expiring ON the monthly termination is still `GCQ6`, and the case now pins the inclusive boundary instead of a value the decided rule moves. Its `# Monthly OG embed slice.` comment, which the decided rule makes false, is restated. `tests/options/test_uoa_tap_wiring.py` joins the CONTRACT selection, so no later step can break that file invisibly again | the same four-file run, which now contains the file: **`130 passed in 4.57s`** |
| G7 | BLOCKER, **ruled stricter**. A second unmeasured contract-lifecycle claim ships into `tests/`, inside the fix for F1 | S2a docstring; the four S2d docstrings; the round-1 F1 row, superseded in place; the sweep recorded below | the ruling is wider than the finding: **no REPLACE block in this plan may state a trading date, a day count, or a product-generality claim.** Every day-count sentence is out of shipped text; the docstrings name the mechanism and stop, and the measured gap lives once, in this plan's own notes, where it is a record rather than something that ships | the block-scoped sweep below. The three phrases the close check names at `tasks/options-bugs-2026-09-18.md:220` count **0** across this whole file, and the day-count phrase counts **0** inside any REPLACE block. They are quoted there and deliberately not re-quoted here, because a document that spells the string it forbids cannot pass a count of it |
| G3 | MAJOR, **ruled stricter**. The round-2 self-correction counts weekdays and calls them business days | command D, rewritten and re-run; the four restatements downstream of it; two Premises rows corrected; one new Premises row recording the error itself | command D now prints `cal_days`, `weekdays` **and** `bus_days`, the last from the calendar's own `_is_business_day`, so the holiday calendar answers rather than a weekday filter. Measured: the gap is **1 business day on 9 of the 12 GC cycle months of 2026 and 2027 and 2 on the other three**, never 3. The "2, 3 and 3" restatements are corrected to 1 or 2 | command D, quoted with its fresh output under "Corrections to the notes above, re-measured while building the Premises table" |
| G9 | MAJOR. S6d substitutes a source-count for a mutation, on a premise that is measurably false | S5b, which gains the seam test; S5's Verify and its Expected; S6's mutation table, row 3; the Premises row that carried the false premise | the seam test `test_pipeline_hands_the_composite_to_the_all_bucket` runs the real `_run_pipeline_blocking` and asserts at the two seams a user observes, the `OPTIONS_LADDER` wire payload and the persisted `bucket_metrics`, so deleting the keyword at the call site is caught by a test rather than by a `grep -c`. The count is kept beside it as a cheap cross-check, with what a disagreement between the two would mean. The review's own claim that the new test "belongs in the red commit, where it fails with the same `TypeError`" is **refuted by measurement** and both failure reasons are quoted | S5 red state: **`2 failed, 12 passed in 4.59s`**, the two for different reasons. Call-site mutant at the end state: **`1 failed, 13 passed in 3.90s`**, killing only the new test |
| G2 | MAJOR. The comment S2b ships is false, and it invites exactly the wrong reuse | S2b, second REPLACE | the comment now says what the module-level instance is for and nothing more: only the GC calendar implements `calculate_option_expiry`, and the fallback exists for a bare `NatsOptionsFeed()` in tests, which has no symbology. It no longer reads as a product-generic default that another product may lean on | the sweep: no generality word survives in any REPLACE block |
| G4 | MINOR. A stale docstring survives, and the CONTRACT forbids the only fix | S2d, fifth block; CONTRACT docstring anti-goal; CONTRACT `EquityIndexOptionSymbology` anti-goal | `EquityIndexOptionSymbology.settlement_contract` (`src/booksmart/products/base.py:443-462`) said it is discovered via `getattr`, which is the call shape S2c deletes; it now says `_underlying_for_root` calls it directly and has required it since D-A1.1. The docstring anti-goal moves from four to five and the class anti-goal narrows to "no **behaviour** change", both CONTRACT edits made while unfrozen. ⚠️ `base.py:566-568` carries the same stale `getattr` sentence in a **different** class and is deliberately left alone: pre-existing text no step here edits | `scripts/comment_budget.py:146` counts only ADDED lines inside a region, so replacing three lines inside an existing docstring cannot reach the 15-line cap |
| G5 | MINOR. One Premises citation does not resolve, and the code it quotes exists nowhere | Premises, "A1, item 6" | the `get_front_month` citation moves to `contract_calendar.py:308` for the definition and `:341` for the roll condition, which is `if as_of < contract.first_notice_date:`. The plan's three other `:380-382` citations were re-checked and are correct: that is `contract_for_symbol` raising on a month outside the cycle | `Read` of `src/booksmart/core/contract_calendar.py` at both anchors |
| G6 | MINOR. "Never reads the discovery payload" is overstated at the wire seam | "A1 design, locked"; the S1b test name, in both places it appears | the sentence is bounded to `_underlying_for_root`, which is the only surface the rule governs; the discovery payload's `underlying` is still read at the wire seam and that is unchanged. The test is renamed `..._reads_no_other_root_from_the_payload`, which is what it actually pins | the name appears in the step and in its Verify, and nowhere else |
| G10 | MINOR. One edit is not a FIND/REPLACE, so the plan's own uniqueness instrument cannot see it | S10 | the unanchored append becomes a FIND/REPLACE anchored on the file's last test, `LadderBars tolerates empty rows` through its closing `});`, so it is counted like every other block instead of being invisible to the check | the instrument in "FIND-block uniqueness, counted at HEAD", where S10 now carries two rows |

**Five CONTRACT edits were made in this revision, all while the block is UNFROZEN and all listed
here so the freeze reviewer can see them.** The pytest selection gained a fourth file,
`tests/options/test_uoa_tap_wiring.py` (G8). The resilience bullet now claims both that the six
assertions at `tests/options/test_rithmic_feed.py:560-620` do not move **and** that the only two
assertions A1 edits anywhere are the two named in S2e and S2f; the old bullet was a partial claim,
because two assertions did move and a resilience check that hides them is worth nothing (G1, G8).
The assert anti-goal now names three exceptions rather than one. The docstring anti-goal moved from
four to five (G4). The `EquityIndexOptionSymbology` anti-goal narrowed from "untouched" to "no
**behaviour** change", because S2d edits its docstring (G4). **Nothing was removed.**

**Every REPLACE block was swept for a trading date, a day count and a product-generality claim
(G7's ruling).** The instrument is the FIND counter with `REPLACE` substituted for `FIND`, so it is
block-scoped and prose outside a REPLACE cannot score; it ran over the **36** REPLACE blocks in this
file and greps each body for an ISO date, an `N days` count, a `days later/after/before` phrase, a
last-trade phrase, and the generality words (*any product*, *every product*, *all products*,
*generic*, *product-agnostic*, and the hyphenated *calendar* + *generic* compound). It lives in the
leg's scratchpad
rather than in the tree, because the brief permits exactly one new file there and that is the FIND
counter. Both instruments key on the bare uppercase token in the paragraph above a fence, which is
why the two headings here are written hyphenated.

**Result: 11 lines matched, and none of them is a claim the ruling forbids.** Every hit is either a
dated measurement this plan took and quotes with the command that produced it, or the F1/G7
correction itself. By step: S1c carries two (`2026-09-25` as the case that discriminates, and
`On 2026-09-18 the bridge`, the defect stated as a property); S2a carries two (`OGQ6` terminating
`2026-07-28`, which is `calculate_option_expiry` output, and the sentence saying `calculate_expiry`
is **not** the exchange last trading day, which is what F1 asked for); S2d carries three (the
`2026-06-04` weekly, the `2026-06-30` first notice, and the `2026-07-28` termination, all three
calendar outputs pinned by commands A, D and E); S3 and S4 carry one each, both `Measured
2026-09-18` on a live or persisted chain; S7 carries the A3 measurement window, `30 days of
public.uoa_events`; S13 carries the node run's own `2026-09-10T00:26:40Z` output.

**What the sweep proves is what is NOT there**, and that is the half the close check reads. The
three phrases it names at `tasks/options-bugs-2026-09-18.md:220` each count **0** across this whole
file: the last-trade phrase F1 removed from the S2a docstring, the product-generality phrase G2
removed from the S2b comment, and the compound that called the GC calendar rule product-neutral.
They are cited rather than re-quoted, because a document that spells a string it forbids cannot pass
a count of that string, and the check is run by command. The day-count phrase counts **0** inside
any REPLACE block. It survives exactly **twice** in this document's own prose, at the superseded
round-1 F1 row and at the correction that superseded it, and both are deliberate: a record of a
refuted quantity is not a claim that ships.

## Working notes

Established (each with its citation) and ruled out, as the investigation proceeds.

- Scope is the five package-A deliverables A1..A5 in `tasks/options-bugs-2026-09-18.md:121-141`.
  Anti-goals at `:155-157`.
- Diagnosis read: item 6 at `tasks/options-bugs-2026-09-18-diagnosis.md:55-181`, item 4/4b at
  `:372-486`, item 5 at `:585-663`, item 1 at `:666-804`, item 8 at `:807-861`.

### A1 findings so far

- `_underlying_for_root` is `src/booksmart/options/feeds/nats_options_feed.py:260-291`. GC takes
  the bottom branch because `GCOptionSymbology` (`src/booksmart/products/base.py:199-305`) defines
  no `settlement_contract`; only `EquityIndexOptionSymbology` does (`base.py:443`).
- The bridge swallows a per-root discovery timeout and publishes a payload with that root simply
  absent: `services/rithmic-bridge/src/Nats/CommandListener.cs:379-400` catches `TimeoutException`
  per `optionContract`, logs `rithmic.discovery_timeout`, and falls through to publish `merged`.
  The payload (`:440-456`) carries no list of requested or failed roots. So the Python side cannot
  currently tell a complete payload from a partial one.
- The bridge's own `underlying` field on each discovered instrument is **not** authoritative:
  `services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs:735-740` says it is the
  `"GC" + root[2:]` slice, "correct for 4-char monthly OG roots only and meaningless for 5-char
  weekly roots", and "informational". RULED OUT as a source of truth for the anchor.
- Python's own discovery timeout is 150 s (`nats_options_feed.py:71`) and did not fire; the bridge
  answered inside it with a partial payload, so `_chain_needs_retry`
  (`nats_options_feed.py:1381-1390`) reads first-hand + non-empty and the retry loop stands down.
  RULED OUT: "the existing retry loop would have caught this".
- The payload-free primitive already exists: `GCContractCalendar.calculate_option_expiry`
  (`src/booksmart/core/contract_calendar.py:547-587`) returns the OG termination date for any
  month code including serials, and `GCOptionSymbology.candidate_monthly_contracts`
  (`products/base.py:273-305`) already walks calendar months with it to seed discovery.
- Today's persisted chain `D:\booksmart-data\options_chains\GCZ6_COMEX.json`, saved
  2026-09-18T06:39:10Z, holds 1,084 instruments over 12 roots and **no `OGV6`**; the only 4-char
  root is `OGX6` (expiration 20261027).

### A1: the serial-month hypothesis is CONFIRMED (this was the open measurement)

The Adjudication's unmeasured hypothesis was that `"GC" + root[2:]` is wrong for serial months.
It is, and the instrument that settles it is **open interest, not trades**: OI is published per
strike on the same `_CHAIN_UPDATE_BITS` as trades whether or not the strike trades, so it removes
the "far-dated chains are illiquid" confound that makes a trade count unreadable.

- `booksmart_data.oi_daily`, `underlying='GC'`, every expiry from 2026-09-15 forward:
  09-15 (357 rows), 09-16 (233), 09-17 (237), 09-18 (184), 09-21 (192), 09-22 (146), 09-23 (130),
  09-24 (3,693). **Nothing at all for 09-25, 09-28, 09-29, 09-30, 10-01, 10-02 or 10-27.**
  2026-09-24 is exactly `OGV6`'s termination, which is where the anchor flips `GCV6` -> `GCX6`.
  All of those later expiries were discovered and subscribed: the evidence log's own
  `subscribe_options_underlying` lines carry `expiration_date` 20260925, 20260928, 20260929,
  20260930, 20261001, 20261002 and 20261027, all `underlying=GCX6`
  (`tasks/options-bugs-2026-09-18-evidence-0639z.log` lines 69-99).
- Monthly roots over all history: OI exists for `OGQ6` (1,242 rows) and `OGV6` (3,693) only, both
  **cycle** months. `OGU6` (Sept, serial) was the near monthly chain from 2026-08-24 and has zero
  OI rows and zero trades ever; `OGX6` (Nov, serial) is in the payload today with 160 strikes and
  has zero of both.
- A DTE cut is ruled out as the explanation: `OGV6` first OI observation is 2026-07-17, 69 days
  before its expiry, and the weeklies' OI starts about 10-14 days out, matching
  `weekly_max_days_to_expiry: 14`. Expiry 09-28 entered that window on 09-14 and still has zero.
- The repo already treats a non-cycle month as not a contract:
  `ContractCalendar.contract_for_symbol` (`core/contract_calendar.py:380-382`) raises
  `ValueError("names a month GC does not deliver")` for any month outside
  `GCContractCalendar.GC_CONTRACT_MONTHS = (2, 4, 6, 8, 10, 12)` (`:498`). `"GC" + root[2:]`
  fabricates `GCX6` / `GCU6`, which the product's own calendar refuses.
- ES and NQ are the working control and they show the shape of the right rule: today's evidence
  log sends `underlying=ESZ6` / `NQZ6` for **every** expiration from 20260918 to 20261002, that is
  always a cycle contract, via `EquityIndexOptionSymbology.settlement_contract`
  (`products/base.py:443-463`), and both products are healthy today.
- RULED OUT by measurement: **anchoring on the futures last trade date with an on-or-after
  comparator.** `G5WN6` expires 2026-07-29, which is exactly `calculate_expiry("Q", 2026)`, and it
  was healthy (360 OI rows, 32,263 trades). Pre-2026-08-24 the candidate walk could only emit
  cycle-month OG codes, so its anchor was `OGV6` -> `GCV6`, not `GCQ6`. That rule returns `GCQ6`,
  so it is refuted. The decided rule returns `GCV6` and survives.
  ⚠️ **This bullet read "an on-or-after rule would have sent GCQ6 and is refuted" in revision 1,
  full stop, and that phrasing is what let revision 1 lock the wrong comparator.** The refuted rule
  is on-or-after over the FUTURES last trade date. The decided rule is on-or-after over the OPTION
  termination date (`calculate_option_expiry("Q", 2026)` is 2026-07-28, one business day earlier),
  so 2026-07-29 falls past it and the walk moves on to `GCV6`. Both dates and both anchors are in
  the three-rule table under "A1 design, locked".

### A1: the "~22:00Z re-discovery self-heals it" premise is REFUTED

The brief flagged this as carrying no command (`tasks/options-bugs-2026-09-18.md:128-129`); the
diagnosis asserts it three times (`-diagnosis.md:158`, `:163`, `:881`). It is false.

- `grep -n "add_cron_job\|add_interval_job" src/booksmart/main.py` returns 25 registrations and
  **not one re-runs options discovery**. The jobs near that hour are `reset_svi_session` and
  `reset_delta_session` (21:00/22:00), `record_uoa_daily_volumes` (:05), `record_options_eod_oi`
  (:12, `main.py:4540-4541`) and `run_roll_gate` (:15, `main.py:179-180`).
- `record_options_eod_oi` is the closest candidate by name and does not discover: grepping its
  body for `subscribe_chain|_do_subscribe|discover` exits 1 (no match). It writes EOD open
  interest.
- `run_roll_gate` is a volume-crossover gate, not a clock-driven rediscovery
  (`main.py:169-180`), and its options hook returns early when the contract does not change:
  `_on_options_contract_roll` is `if old == new: return` (`main.py:2880-2888`). GC is already on
  `GCZ6`, so the gate is a no-op for weeks.
- The real re-discovery triggers, all of them: process start (`main.py:6055`), bridge restart
  (`main.py:2867-2870`), contract roll (`main.py:2890`), spot drift past half the strike band
  (`_spot_recalibration_loop`, `nats_options_feed.py:1327-1366`, 60 s tick, threshold
  `strike_band_dollars * 0.5` = $100 today), and `_discovery_retry_loop`, which stands down here.
- Consequence for the plan: without the fix the bad anchor persists until a restart or a $100
  move. The fix must not lean on a self-heal, and A1's second half is what makes the state
  visible.

### A1 design, locked (REVISED in round 2 - read this, not the superseded rule below it)

**The rule.** An option on root R expiring on date E anchors to the first contract in
`calendar.contract_months` whose **`calculate_option_expiry` is on or after E**. Calendar-derived,
so it never depends on which monthlies came back: the only payload value it reads is the expiring
instrument's own expiration. Ruled by the operator in `tasks/options-bugs-2026-09-18.md:126-135`.

⚠️ **Read that boundary precisely, because round 2 found the plan overstating it (G6).** `E` itself
comes out of the discovery payload at all three production call sites - `nats_options_feed.py:332`
then `:338`, `:430` then `:438`, `:959` then `:967`, each `expiry = self._expiry_by_root.get(root)`,
seeded by `_populate_expiry_map`. That is correct and intended: an instrument's own expiration is
what the exchange published for it. What the old rule additionally read, and what this one does not,
is every OTHER root's entry, which is a property of the bridge's last search rather than of the
listing calendar. The S1b test is named for the half it can pin.

Worked, so the walk is unambiguous. `OGX6` expires 2026-10-27. October (`V`) is a cycle month and
`calculate_option_expiry("V", 2026)` is 2026-09-24, which is before E, so it is skipped. November
is not in `contract_months` at all, so it is skipped without a date being computed. December (`Z`)
gives 2026-11-24, which is on or after E, so the anchor is `GCZ6`.

**SUPERSEDED, revision 1: "first cycle contract whose FUTURES last trade date is strictly after
E".** Kept visible rather than deleted, because a later reader who only sees the comparator will
re-propose it. Review finding F3 is why it cannot stand: `calculate_expiry` (3rd-to-last business
day of the prior month) and `calculate_option_expiry` (OG termination, 4th-to-last with a Friday
and pre-holiday walk-back) sit **one business day apart on most cycle months**, so the strict `>`
was a comparator compensating for the wrong input, and revision 1's 16-case table could not tell
the two rules apart - every case it listed agreed under both.

⚠️ **"One business day apart by construction" is what this paragraph said until round 2, and it is
FALSE, measured. It is corrected here rather than quietly, because it was carried as a Premises row
labelled `mechanism`.** The walk-back moves the option date further when the 4th-to-last business
day is a Friday or sits before a holiday, and then the gap opens. Over the twelve cycle months of
2026 and 2027 it is one business day on nine of them and two on `V6`, `J7` and `Z7`. Command D
under Premises A1 is the measurement. This matters directly: `V6` is the very month the 2026-09-25
case sits in, so the one place the two rules disagree is also the place where the "by construction"
claim was furthest from true.

⚠️ **Round 2 corrected the CORRECTION, which is why the numbers here are 2 and not 2, 3 and 3
(G3).** Revision 2 counted `weekday() < 5` and called the answer business days. `J7`'s extra day is
2027-03-26, Good Friday, and `Z7`'s is 2027-11-25, Thanksgiving; the calendar's own
`_is_business_day` excludes both. So the gap is **1 or 2 business days** on every cycle month
measured, never 3. Nothing downstream turns on the size, and after this revision no shipped comment
or docstring states it at all.

**The two rules disagree on exactly one date in the whole window, and that date is now pinned.**
Measured with the command quoted under Premises A1 below:

| option expiry | DECIDED (option-termination, on-or-after) | revision 1 (futures-LTD, strictly-after) | futures-LTD, on-or-after |
|---|---|---|---|
| 2026-06-04 | GCQ6 | GCQ6 | GCQ6 |
| 2026-07-02 | GCQ6 | GCQ6 | GCQ6 |
| 2026-07-28 (`OGQ6` termination) | GCQ6 | GCQ6 | GCQ6 |
| **2026-07-29** (`G5WN6`) | **GCV6** | GCV6 | **GCQ6** |
| 2026-08-07 | GCV6 | GCV6 | GCV6 |
| 2026-08-25 | GCV6 | GCV6 | GCV6 |
| 2026-09-18 | GCV6 | GCV6 | GCV6 |
| 2026-09-23 | GCV6 | GCV6 | GCV6 |
| 2026-09-24 (`OGV6` termination) | GCV6 | GCV6 | GCV6 |
| **2026-09-25** (weekly) | **GCZ6** | **GCV6** | GCV6 |
| 2026-09-28 | GCZ6 | GCZ6 | **GCV6** |
| 2026-10-01 | GCZ6 | GCZ6 | GCZ6 |
| 2026-10-02 | GCZ6 | GCZ6 | GCZ6 |
| 2026-10-27 (`OGX6`) | GCZ6 | GCZ6 | GCZ6 |

Two rows carry the whole argument and nothing else in the table does.

- **2026-07-29 kills the third column by measurement.** `G5WN6` expired that day and was healthy:
  360 OI rows and 32,263 trades, so its anchor was correct, and pre-2026-08-24 the candidate walk
  could only emit cycle-month OG codes, which makes that anchor `GCV6`. The third rule returns
  `GCQ6`. The decided rule returns `GCV6`. **This is what the old working note meant when it said
  "an on-or-after rule is refuted": on-or-after applied to the FUTURES last trade date. It says
  nothing about the decided rule, which is on-or-after applied to the OPTION termination date.**
  The old note is corrected in place below.
- **2026-09-25 is the only row where the decided rule and revision 1 differ**, and no measurement
  exists for it. That is Q1: it is a Premises row labelled *not measured and it matters*, with a
  named follow-up dated 2026-09-25.

Reproduces every healthy case measured (OGV6 -> GCV6, OGQ6 -> GCQ6, weeklies 09-18..09-23 -> GCV6,
G5WN6 -> GCV6) and corrects the broken ones (OGX6 -> GCZ6, and every weekly from 2026-09-25 on ->
GCZ6).

**What changes, split into the two claims it actually contains (F4).**

1. **The input source changes, and that is the fix.** Today the weekly branch reads
   `self._expiry_by_root`, the map seeded from the discovery payload
   (`nats_options_feed.py:284-288`), and the monthly branch reads the root's own characters
   (`"GC" + root[2:]`, `:283`). After the fix both read `calendar.calculate_option_expiry`. That
   removes the payload dependency, which is the defect: a monthly root the bridge never answered
   for silently moves every weekly's anchor.
2. **The semantics do NOT change, and no contract is being redefined.** The shipped docstring
   already states the rule as "the first monthly OG expiry **on/after** their own expiry (CME
   listing rule)" (`nats_options_feed.py:269-271`). On-or-after is what is there now and what
   ships. Revision 1 proposed changing it to strictly-after; that proposal is withdrawn. The
   monthly branch's `"GC" + root[2:]` is not a semantic rule at all, it is a string slice, and it
   is the thing that fabricates `GCX6` for a serial month the calendar refuses
   (`core/contract_calendar.py:380-382`).

**Where it goes.** `GCOptionSymbology.settlement_contract(root, expiry, calendar)` in
`src/booksmart/products/base.py`, the same hook `EquityIndexOptionSymbology` already implements
(`base.py:443-463`). `_underlying_for_root` then collapses to a single delegating body, so there
is ONE implementation of the rule rather than a hook plus a fallback that disagree.

- Safe by construction: production always has a symbology.
  `src/booksmart/products/gc.py:81` passes `symbology=GCOptionSymbology()`, and
  `src/booksmart/options/feeds/factory.py:125` is
  `symbology=getattr(options_spec, "symbology", None) or GCOptionSymbology()`. The `None` case is
  bare test construction only, and the collapsed body defaults to `GCOptionSymbology()` for it.
- No new import cycle: `nats_options_feed.py:19` already does
  `from ...products.gc import GC`, so `products.base` is loaded transitively today.
- RULED OUT: putting the rule in `nats_options_feed`. That leaves GC's rule in the feed and ES/NQ's
  in the symbology, which is the split that produced this bug.

**Second half: report loudly, do not retry.** The brief allows either
(`tasks/options-bugs-2026-09-18.md:124`). Three reasons, each a not-doing-work claim that gets its
own Premises row:

1. Once the anchor is calendar-derived, a monthly root missing from the payload costs only that
   monthly chain. Every weekly keeps its correct anchor, so the blast radius is no longer the
   whole tape and the case for an automatic retry weakens accordingly.
2. A retry keyed on a missing monthly is unbounded by construction. `_discovery_retry_loop` runs
   `while self._connected` and exits only when `_chain_needs_retry()` is False
   (`nats_options_feed.py:1381-1390`), so a candidate month that is simply not listed would re-run
   a 70-110 s bridge search every 300 s for the whole session.
3. The existing retry already covers the two failure shapes it was built for, empty payload and
   cached payload; today's is neither, which is why it stood down.

**"Loudly" means two sites**, both cheap and both already-existing patterns:
- A WARNING in `_do_subscribe_chain` naming the requested monthly roots absent from the payload.
  Computed as `_candidate_option_contracts()` minus `_expiry_by_root`; the map is seeded on both
  the first-hand and the cached path inside `_discover_listed_options`
  (`nats_options_feed.py:1294` and `:1300`), so it is populated by the time the caller sees
  `discovered`.
- A degraded reason in `current_options_status` (`nats_options_feed.py:507-548`), appended as the
  last branch before `return True, ""`, so it is the weakest degradation and cannot mask a worse
  one. That ladder reaches monitoring and the WebSocket through `_publish_status` ->
  `_status_callback`, wired at `main.py:2874`.

### A2 findings: the divergence is real, and it is measured in production

The mechanism is two lines apart. `_run_pipeline_blocking` computes the composite WITH `oi_shift`
(`src/booksmart/options/engine.py:1293`), then `_compute_buckets` recomputes the `all` bucket's
hedging from the **identical** snapshot object WITHOUT it (`:1109-1120`); `_compute_buckets`'s own
docstring says so at `:1086-1087`. The `all` snapshot is passed in and reused (`:1303` ->
`:1109-1110`), so the only difference between the two dicts is the 0.15-weighted OI-shift term
(`:940-950`).

Measured on production, 2026-09-18, over the last 2 days:

- `public.hedging_pressure` carries a nonzero `oi_shift_score` in 96 of 96 ES rows, 35 of 90 GC
  rows and 10 of 10 NQ rows.
- `booksmart_data.options_snapshots.bucket_metrics->'all'->'hedging'->>'oi_shift_score'` is
  nonzero in **0 of 96, 0 of 90 and 0 of 10**. Same window, same row counts.
- Joined on `s.fetched_at = h.timestamp` for GC, all 90 rows pair: the largest
  `|composite.score - all.score|` is **0.0471**, and the **`direction` word disagrees on 2 of the
  90**. So this is not only a component being zero; the label the ladder renders contradicts the
  label the signal path reads, twice in 90 cycles.

**Reader census, which the brief asked for first. Nothing in the signal, specialist or Telegram
path reads the `all` bucket.** The four readers of `hedging["buckets"]`:

| reader | `file:line` | reads | affected |
|---|---|---|---|
| LLM prompt bucket block | `ai/prompt_builder.py:1851-1870` | every bucket, `score` + `direction` | YES |
| OPTIONS_LADDER | `websocket/serializers.py:969-987` | every bucket via `_ladder_bucket_hedging` | YES |
| 0DTE context view | `ai/context_engine.py:490-498` | `buckets["0dte"]` only | no |
| persisted `bucket_metrics` | `options/engine.py:353` | whole dict as JSON | value only |

The signal path reads the TOP-LEVEL composite, which is already correct:
`ai/mech_dimensions.py:760`, `ai/specialists/adapters.py:191` and `:581` all take
`ctx["hedging_pressure"]`, set from `get_latest_hedging_pressure()` at `context_engine.py:230`.
So A2 cannot move a signal; it corrects what the model is told and what the ladder renders.

The prompt case is the sharper one: `prompt_builder.py` emits the composite as
`<hedging_pressure>` and then the buckets as `<hedging_pressure_buckets>`, whose own note calls
`all` "the master view". Today those two blocks give the model two different scores for the same
view.

**Decision: ship the real composite (pass it in), not a second `oi_shift` computation.** Both
candidates in the brief produce an equal number, so the tie is broken on structure and cost:

- Passing the composite makes the two the same value by construction, so they cannot drift again.
  Recomputing leaves two call sites that must be kept equal by convention, which is what failed.
- It deletes a whole `_compute_hedging_pressure` call per cycle, exactly as `all_snapshot` already
  deletes a `_calculate_from_chain` call. Same pattern, one parameter over.
- RULED OUT: giving `0dte` / `1dte` / `weekly` / `monthly` the term too. `get_oi_shift_inputs`
  filters on `spot +/- band` and **not on expiration** (`options/repository.py:209-239`), so the
  OI-shift statistic is a whole-chain quantity. It is correct for `all` and would be a
  misattribution on any expiry subset. This keeps A2 inside the brief's wording as well.

**The shallow copy is load-bearing, not tidiness.** The caller assigns
`hedging["buckets"] = buckets` at `engine.py:1306`, immediately after `_compute_buckets` returns.
Sharing the object would make `buckets["all"]["hedging"] is hedging` and the structure
self-referential. The WS seam happens to survive that (`"buckets"` is in
`_HEDGING_NON_COMPONENT_KEYS`, `websocket/serializers.py:905-917`), but
`_build_snapshot_data` persists the whole `buckets` dict as JSON (`engine.py:353`) and a cycle
raises there. So the fix copies with `dict(...)`, and a test pins it.

### A3 findings: the collision hides 39% of what the SPIKE chip shows

`_UOA_SIGNAL_TYPE_MAP` (`src/booksmart/websocket/serializers.py:601-606`) sends both
`VOLUME_SPIKE` and `SHORT_DATED_OTM` to the single wire value `SPIKE`. One map serves **both**
wire paths: the live serializer (`serializers.py:626-628`) and the history normalizer, which
imports it (`websocket/history_api.py:67` and `:554`). So one line fixes both.

Measured on production, `public.uoa_events`, last 30 days:

| backend signal_type | rows | wire value today |
|---|---|---|
| VOLUME_SPIKE | 31,501 | SPIKE |
| SHORT_DATED_OTM | 20,159 | SPIKE |
| BLOCK_TRADE | 2,685 | BLOCK |
| SKEW_SHIFT | 0 | (UNUSUAL_RATIO, never emitted) |

`SHORT_DATED_OTM` is 37.1% of all UOA output and **39.0% of everything the `SPIKE` chip
currently renders**. It is the second-largest detector by volume, not a corner case.

**The frontend needs no code change, and that is a measured claim rather than an assumption.**
`signal_type` is typed `string` (`frontend/src/types/events.ts:300`), parsed verbatim
(`features/options/optionsLogic.ts:115`), rendered verbatim (`features/options/UoaFeed.tsx:54`,
`<span className="uoa-sig">{row.signalType}</span>`), and styled by one class with no per-value
branch (`features/options/options.css:68`). There is no label map and no union to widen, so the
wire value IS the label. `ACCUMULATION`, which the serializer comment names as a frontend value,
appears **nowhere** in `frontend/src`.

**The change that actually gates this is a test, and it is already there.**
`tests/e2e/test_uoa_contract.py:233-248` pins `valid_frontend = {"BLOCK", "SPIKE",
"UNUSUAL_RATIO", "ACCUMULATION"}` and asserts every map value is in it, so the fix cannot land
until that set is updated. The file declares `pytestmark = pytest.mark.small` at `:23`, so it runs
in the default `-m "not large"` selection despite living under `tests/e2e/` and the implementer
can verify it file-scoped.

- Decision: write the set as `{"BLOCK", "SPIKE", "UNUSUAL_RATIO", "OTM"}`, dropping
  `ACCUMULATION`. That line has to change either way, and keeping a token no producer emits and no
  consumer names would leave a false claim on a line being edited. Recorded here so the removal is
  deliberate rather than silent.
- RULED OUT, with a row in Premises: updating the mock vocabulary
  (`frontend/src/services/mock/fixtures/events.ts:479`, `services/mock/history.ts:549`,
  `fixtures/degraded.ts:71`, and five assertions in
  `features/options/optionsHistory.test.tsx`). Those name the MOCK's generated vocabulary, not the
  wire contract; the wire contract's guard is the e2e test above, which does change. Touching them
  is four files and five assertions for a dev-only chip, outside the brief's A3 wording. It goes
  to `docs/work-inventory.md` with a trigger instead.

### A1: the rule simulated against every measured case (REVISED in round 2)

⚠️ **This section carried a "CORRECTION" paragraph and an 11-row table in revision 1, both written
against the superseded strictly-after futures-LTD rule, and review finding F3 is that the table
could not discriminate: every row in it agreed under both candidate rules, so `ALL MATCH: True`
measured nothing.** Both are replaced here. The one row that did discriminate, 2026-09-25, was in
the old table with the answer `GCV6`; under the decided rule it is **`GCZ6`**. The old correction
paragraph, which existed only to argue that 2026-09-25 goes to `GCV6`, is therefore wrong in its
conclusion and is deleted rather than kept, because leaving a paragraph on disk that argues for the
superseded answer is exactly what would get re-implemented. Its underlying observation survives and
is worth keeping: **for GCV6 the OG option termination (2026-09-24) and `calculate_expiry`
(2026-09-28) are four days apart, and collapsing them is the mistake this whole finding is about.**

⚠️ **Wherever this plan says "futures LTD" it means the value `calculate_expiry` returns, which is a
roll-style date and not the exchange last trading day.** That shorthand is revision 1's, and F1 is
the same mislabel having reached production source. It survives here only in three places that are
names or quotations and so must not be rewritten: the candidate rule names (`futures-LTD
strictly-after`, `futures-LTD-on-or-after`), the `ltd_onafter` column of command A, and the mutant
label inside command B's quoted script and its output. It is defined here once so that no row of
this plan is read as a claim about the COMEX calendar. The measured relationship between the two
functions is the Premises row marked CORRECTED, and it is 1 or 2 business days rather than a
constant.

The rule needs no new primitive and no new import: `src/booksmart/products/base.py:17` already
imports `NUM_TO_MONTH_CODE` and `ContractCalendar`, and `core/contract_calendar.py` imports
nothing from `products/`, so there is no cycle. ⚠️ **`get_front_month` is the WRONG seed and must
not be used to walk from:** it liquidity-rolls at first notice, so `get_front_month(2026-07-02)` is
`GCV6` while the correct anchor for a 2026-07-02 option is `GCQ6`. Walk the delivery cycle with
`get_contract(NUM_TO_MONTH_CODE[m], year)` instead.

**Every case, under the decided rule.** `today` is what `_underlying_for_root` answers at HEAD;
`rule` is what it answers after S1/S2. Derived by command A in Premises A1, except the `today`
column, which is the live probe recorded in the Premises rows above it.

| case | expiry | today | decided rule | verdict | discriminates? |
|---|---|---|---|---|---|
| `OGQ6` (existing test, both arms) | 06-04, 07-28 | GCQ6 | GCQ6 | unchanged | **yes**: the `>=` boundary (N1) |
| `G1RM6` (existing test) | 2026-06-04 | GCQ6 | GCQ6 | unchanged | no |
| `G1RN6` (existing test) | 2026-07-02 | GCQ6 | GCQ6 | unchanged | **yes**: kills the `get_front_month` mutant (N2) |
| `G1MQ6` (existing test) | 2026-08-07 | GCV6 | GCV6 | unchanged | no, and revision 1 named it for a mutant it SURVIVES (F7) |
| `G1RM6`, no monthlies (existing test) | 2026-06-04 | GCQ6 | GCQ6 | unchanged | **yes**: payload independence |
| `G5WN6` live, healthy | 2026-07-29 | GCV6 | GCV6 | unchanged | **yes**: refutes futures-LTD-on-or-after |
| weeklies live, healthy | 09-18..09-23 | GCV6 | GCV6 | unchanged | no |
| `OGV6` live, healthy | 2026-09-24 | GCV6 | GCV6 | unchanged | **yes**: the `>=` boundary (N6) |
| weekly, zero OI | **2026-09-25** | GCX6 | **GCZ6** | FIXED | **yes**: the only row separating the decided rule from revision 1 (N5) |
| weeklies, zero OI | 09-28..10-02 | GCX6 | **GCZ6** | FIXED | no |
| `OGX6`, zero OI | 2026-10-27 | GCX6 | **GCZ6** | FIXED | **yes**: the serial monthly (N4) |

🔑 **All six existing assertions in `tests/options/test_rithmic_feed.py:560-620` still pass**, so
the behaviour change is confined to serial-month roots and to weeklies past a monthly OG
termination, which no existing test covers. That is the resilience axis satisfied: the rule is a
restructuring for every case the suite already pins. It is a check in the CONTRACT, not a hope.

GC cycle `calculate_expiry` dates used, from the repo's own calendar: GCM6 2026-05-27, GCQ6
2026-07-29, GCV6 2026-09-28, GCZ6 2026-11-25, GCG7 2027-01-27. Roll-style dates, per the note
above, and none of them is an exchange last trading day.

### A4 findings: the marker is 27 px out on the live ladder

Rows are drawn on an **ordinal** axis, one slot per row regardless of strike spacing:
`const y = i * rowH + rowH / 2` (`frontend/src/components/micro/LadderBars.tsx:65`, with
`rowH = H / sorted.length` at `:53`). The zero-gamma marker is placed on a **linear price** axis:
`const yz = ((hi - ann.zeroGamma) / span) * (H - rowH) + rowH / 2` (`:94`). The two agree only
when the strikes are evenly spaced, and the GEX ladder is a top-N-by-GEX subset, so they never are.

Measured on the latest GC snapshot in `booksmart_data.options_snapshots`, 2026-09-18. Strikes
descending 4500, 4450, 4425, 4405, 4400, 4390, 4375, 4300, 4280, 4250; `zero_gamma`
4363.41025881302; `height={220}` from `features/options/modules/GexLadderModule.tsx:64`, so
`rowH = 22`:

- current formula: **119.18 px**
- ordinal formula: **146.40 px** (between row 6, strike 4375, and row 7, strike 4300, at fraction
  0.1545)
- row centres: 11, 33, 55, 77, 99, **121**, 143, 165, 187, 209

So the line is drawn within 1.8 px of row 5's centre, whose strike is **4390**, while zero gamma is
**4363.4**. The trader reads the flip level 26.6 points too high, and the error is 12.4% of the
module's height.

**Design: extract the y as an exported pure function and test that, because the brief names "the
computed marker y" as the seam.** A canvas assertion can only say "something was drawn"; the
existing `micro.test.tsx:87-99` does exactly that and cannot see this defect. The function is
total (handles n = 0 and duplicate strikes) and clamps to the end rows, so its result is always in
`[rowH/2, H - rowH/2]`. That makes the old `if (yz >= 0 && yz <= H)` guard at `:95` provably dead,
and it is removed with the path it guarded rather than left behind.

### A5 findings: `fmtTs` is the one formatter that never got the pin

`fmtTs` is `new Date(...).toLocaleTimeString('en-GB', { hour12: false })` with no `timeZone`
(`frontend/src/products/format.ts:61-64`), so it renders in the **viewer's** zone. Every other
time surface in the app pins `Africa/Harare`: `features/chart/engine/axes.ts:188` (`AXIS_TZ`),
`features/intel/SignalBoard.tsx:69` and `:90`, `features/intel/format.ts:3`, `shell/Clocks.tsx:26`
and `:33`.

The codebase already knows: `features/intel/SignalBoard.tsx:88` carries the comment "bare `fmtTs`
follows the host TZ", and defines a local CAT formatter to work around it. `fmtTs` has nine
consumers (`features/flow/detail/DeltaDetail.tsx:86`, `SviDetail.tsx:60` and `:71`,
`features/intel/GatedAttempts.tsx:38`, `PlacementSection.tsx:134`,
`intel/specialists/CycleTimeline.tsx:227-228`, `features/options/detail/HedgingDetail.tsx:52`,
`features/options/UoaFeed.tsx:47`, `features/orderflow/TapeList.tsx:80`), all of which inherit the
drift.

- The existing test is the weak kind this replaces: `products/format.test.ts:79-82` asserts only
  the shape, `/^\d{2}:\d{2}:\d{2}$/`, with the comment "exact value is TZ-dependent". After the
  pin the value is no longer TZ-dependent and can be asserted.
- `process.env.TZ` reassignment works here: `features/intel/SignalBoard.test.tsx:215-235` uses it
  and passes today.
- Pinning makes `features/chart/markerCardContent.test.ts` MORE consistent, not less: its header
  at `:22-39` already formats expected stamps through `Africa/Harare` and says a host-following
  card "agrees with the axis here and disagrees for every other viewer".
- Test constant: `1_789_000_000` (the repo's own idiom in `SignalBoard.test.tsx:159`) renders
  `02:26:40` in `Africa/Harare` and `20:26:40` in `America/New_York`, measured on node v25.4.0.
  Chosen away from midnight so no ICU `24:00:00` variation can reach the assertion.
- RULED OUT: adding `hourCycle: 'h23'`. Measured on node v25.4.0, `en-GB` with `hour12: false`
  already renders midnight as `00:00:00`, and none of the six existing pinned sites sets it, so
  adding it here would make this one site differ for no behaviour gain.

### Verification commands, timed, because the implementer's limit is 30 s

Measured 2026-09-18 on this host:

| command | wall | note |
|---|---|---|
| `PYTHONPATH=src python -m pytest tests/options/test_gex_buckets.py tests/e2e/test_uoa_contract.py -q` | 13 s | 21 passed |
| `npx vitest run src/products/format.test.ts` (COLD) | **39 s** | over the limit; 18.5 s of it is jsdom env setup |
| `npx vitest run src/products/format.test.ts` (warm) | 3 s | |
| `node node_modules/vitest/vitest.mjs run src/products/format.test.ts` (warm) | 2 s | |
| `node node_modules/vitest/vitest.mjs run src/components/micro/micro.test.tsx` (warm) | 3 s | |

🔑 **The cold vitest run exceeds the 30 s limit, so the dispatching session must run one vitest
command to warm the cache BEFORE dispatching.** With the cache warm every form fits easily. This
is the only measured collision with the implementer's ceiling.

### Corrections to the notes above, re-measured while building the Premises table

1. The A5 note says "nine consumers". It then lists **ten** call sites across **eight** components.
   Ten is right: `HedgingDetail.tsx:52`, `TapeList.tsx:80`, `SviDetail.tsx:60` and `:71`,
   `DeltaDetail.tsx:86`, `UoaFeed.tsx:47`, `GatedAttempts.tsx:38`, `PlacementSection.tsx:134`,
   `CycleTimeline.tsx:227` and `:228`.
2. The A1 note's row counts for `booksmart_data.oi_daily` came from a window that is not the one
   re-run today, so the numbers differ while the finding does not. Re-measured over six days and
   scoped to GC, the SET of expiries carrying open interest is identical to what the note claims:
   2026-09-15, 09-16, 09-17, 09-18, 09-21, 09-22, 09-23, 09-24 and **nothing after 09-24**. The
   row counts on that window are 96, 68, 100, 73, 118, 85, 83 and 456.
   ⚠️ **And a trap worth recording, because I walked into it: `oi_daily.underlying` holds the
   PRODUCT (`GC`, `ES`, `NQ`), not the futures contract.** An unscoped query over that table pools
   all three products and returns 30 healthy-looking expiries, which reads as a refutation of the
   finding. Scope on `underlying='GC'`.

## Premises

Every load-bearing claim, one claim per row. Evidence is the command with its output or the
`file:line` read during this run, never a citation to another document.

### A1, item 6: the anchor

| claim | label | evidence | when |
|---|---|---|---|
| GC open interest exists for option expiries 2026-09-15 to 2026-09-24 and for no expiry after 09-24 | measured | `psql -c "select expiration::date, count(*), sum(open_interest) from booksmart_data.oi_daily where underlying='GC' and observation_date >= current_date - 6 group by 1 order by 1;"` → 8 rows, 09-15 to 09-24, counts 96/68/100/73/118/85/83/456 | 2026-09-18 |
| That absence is not a table-wide gap: ES carries 28-29 distinct expiries and NQ 27 on the same observation dates | measured | `psql -c "select observation_date, underlying, count(*), count(distinct expiration::date) from booksmart_data.oi_daily where observation_date >= current_date - 6 group by 1,2 order by 1,2;"` → ES 28/29/29/28, NQ 27/27/27/27, GC 7/6/5 | 2026-09-18 |
| GC option trades over seven days come only from September (`U6`) weekly roots and `OGV6`; no `V6`-lettered weekly root and no `OGX6` appears | measured | `psql -c "select substring(symbol from '^[A-Z0-9]+') as root, count(*), max(ts) from public.options_trades where underlying='GC' and ts >= now() - interval '7 days' group by 1 order by 1;"` → G2MU6, G3MU6, G3RU6, G3TU6, G3WU6, G4TU6, G4WU6, OG2U6, OG3U6, OGV6 | 2026-09-18 |
| Today `_underlying_for_root` answers `GCX6` for a weekly expiring 2026-10-01 when `_expiry_by_root` holds OGV6 (09-24) and OGX6 (10-27) | measured | command E below → `G1WV6 (2026, 10, 1) -> GCX6` | 2026-09-18 |
| Today `_underlying_for_root` answers `GCX6` for root `OGX6` | measured | command E below → `OGX6 (2026, 10, 27) -> GCX6` | 2026-09-18 |
| Today `_underlying_for_root` answers `GCU6` for root `OGU6` | measured | command E below → `OGU6 (2026, 8, 25) -> GCU6` | 2026-09-18 |
| Today `_underlying_for_root` answers `GCV6` for a weekly expiring 2026-09-18 and for `OGV6` at 2026-09-24, so the healthy half is healthy | measured | command E below → both `GCV6` | 2026-09-18 |
| `GCU6` and `GCX6` name no contract: GC delivery months are Feb/Apr/Jun/Aug/Oct/Dec | mechanism | `src/booksmart/core/contract_calendar.py:498`, `GC_CONTRACT_MONTHS = (2, 4, 6, 8, 10, 12)` | 2026-09-18 |
| The decided rule returns GCQ6 at 2026-07-28, GCV6 at 2026-07-29 and 2026-09-24, and GCZ6 at 2026-09-25, 2026-09-28 and 2026-10-27 | measured | command A below, column `decided` | 2026-09-18 |
| The decided rule and revision 1's futures-LTD strictly-after rule return the same contract on 13 of those 14 dates | measured | command A below, columns `decided` and `rev1_ltd_after` | 2026-09-18 |
| The one date they differ on is 2026-09-25: decided GCZ6, revision 1 GCV6 | measured | command A below, row `2026-09-25` | 2026-09-18 |
| Anchoring on the futures LTD with an on-or-after comparator returns GCQ6 for an option expiring 2026-07-29 | measured | command A below, column `ltd_onafter`, row `2026-07-29` | 2026-09-18 |
| That result is refuted, because `G5WN6` expired 2026-07-29 and was healthy (360 OI rows, 32,263 trades), and the pre-2026-08-24 candidate walk could only anchor it to `GCV6` | measured | the OI and trade counts in the "serial-month hypothesis" working note above, from `booksmart_data.oi_daily` and `public.options_trades` | 2026-09-18 |
| `calculate_expiry` is one business day after `calculate_option_expiry` on 9 of the 12 GC cycle months of 2026 and 2027 | measured | command D below, column `bus_days`, taken with the calendar's own `_is_business_day` | 2026-09-18 |
| On the other three (`V6`, `J7`, `Z7`) the gap is 2 business days, because the walk-back moved the option date further | measured | command D below, rows `V6`, `J7`, `Z7`, column `bus_days` | 2026-09-18 |
| Revision 2 recorded that gap as 2, 3 and 3, which is a WEEKDAY count and not a business-day count | measured | command D below prints both columns: `J7` is `weekdays 3, bus_days 2` (2027-03-26 is Good Friday) and `Z7` is `weekdays 3, bus_days 2` (2027-11-25 is Thanksgiving) | 2026-09-18 |
| So the two are never equal and `calculate_expiry` is never earlier, which is why the strict `>` of revision 1 could hide the wrong input | measured | command D below, every `bus_days` is at least 1 | 2026-09-18 |
| The shipped docstring records the December 2026 pair as 2026-11-24 and 2026-11-25 | mechanism | `src/booksmart/core/contract_calendar.py:554-559`: "for the December 2026 contract the two are 2026-11-24 and 2026-11-25, so the futures rule is one business day wrong as a substitute" | 2026-09-18 |
| ⚠️ **CORRECTED in round 2.** Revision 1 carried one row here claiming the two are "one business day apart" generally, labelled `mechanism` off that December-only docstring. That is an inference from a single month, not a mechanism, and it is false for `V6` - the month the whole 2026-09-25 question sits in | measured | command D below, row `V6`: `2026-09-24  2026-09-28  bus_days 2` | 2026-09-18 |
| The shipped docstring already states the weekly rule as the first monthly OG expiry ON/AFTER the option's own expiry, so the decided rule changes the input source and not the semantics | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:269-271` | 2026-09-18 |
| Today's weekly branch reads the discovery payload rather than the calendar, which is the defect | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:284-288` iterates `self._expiry_by_root`, seeded from discovery at `:1294` and `:1300` | 2026-09-18 |
| Today's monthly branch is a string slice, not a rule | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:283`, `return "GC" + root[2:]` | 2026-09-18 |
| `calculate_option_expiry` reproduces both monthly chains the system has ingested | mechanism | `src/booksmart/core/contract_calendar.py:561-564` records OGQ6 2026-07-28 and OGV6 2026-09-24, the second having walked back off Friday 09-25 | 2026-09-18 |
| **The 2026-09-25 weekly settles into GCZ6** | **not measured and it matters** | no instrument with expiry 2026-09-25 has an OI row or a trade (the OI census above stops at 09-24), so nothing on the tape distinguishes GCZ6 from GCV6 for it; follow-up named below this table | 2026-09-18 |
| The `>=` to `>` mutant changes the answer at 2026-07-28 and at 2026-09-24, and at no other named case | measured | command B below → `comparator >= -> > KILLED_BY=['N1', 'N6']` | 2026-09-18 |
| The `month + 1` mutant changes no answer at all under the decided rule, so it is EQUIVALENT and cannot be used | measured | command B below → `start at month + 1 KILLED_BY=NOTHING (EQUIVALENT)` | 2026-09-18 |
| It is equivalent because `calculate_option_expiry(M)` always lands in the month before M, so for a GC option the walk's first iteration can never be the answer | mechanism | `src/booksmart/core/contract_calendar.py:577`, `last_day = date(year, contract_month, 1) - timedelta(days=1)`, and the termination is then counted back from that | 2026-09-18 |
| The `calculate_option_expiry` to `calculate_expiry` mutant changes the answer at 2026-09-25 and nowhere else in the named set | measured | command B below → `... KILLED_BY=['N5']` | 2026-09-18 |
| The `get_front_month(expiry)` mutant SURVIVES the 2026-08-07 case, which is the test revision 1 named for it | measured | command B below → `body -> get_front_month(expiry) KILLED_BY=['N1', 'N2', 'N6']`, and N3 is 2026-08-07 | 2026-09-18 |
| `get_front_month` is not usable as the rule: it rolls at first notice, about a month before last trade date | mechanism | `src/booksmart/core/contract_calendar.py:308` is `def get_front_month`, and its roll condition at `:341` is `if as_of < contract.first_notice_date:`, so it returns the first contract whose first notice has not arrived. Command B's N2 row is the consequence (a 2026-07-02 weekly wants GCQ6 and `get_front_month` answers GCV6) | 2026-09-18 |
| A bare `NatsOptionsFeed()` has `_symbology is None`, so a fix placed only on `GCOptionSymbology` would not reach the test feed | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:95`, the constructor default is `symbology=None` | 2026-09-18 |
| `products/base.py` already imports what the rule needs, and `core/contract_calendar.py` imports nothing from `products/`, so there is no new import and no cycle | mechanism | `src/booksmart/products/base.py:17`; `rg "^from|^import" src/booksmart/core/contract_calendar.py` names no `products` module | 2026-09-18 |
| `nats_options_feed.py` already reaches `products` at import time, so importing `GCOptionSymbology` adds no edge | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:19`, `from ...products.gc import GC`, and `src/booksmart/products/gc.py:30` imports `GCOptionSymbology` | 2026-09-18 |
| Exactly two symbologies exist and both will carry `settlement_contract` after the change, so the `getattr` fallback at `:276` becomes dead | mechanism | `src/booksmart/products/base.py:199` and `:308`; the union at `:569` names only those two | 2026-09-18 |
| Discovery's timeout path is not silent: it logs a WARNING, serves the cached chain and re-populates `_expiry_by_root` from it | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:1274-1295` | 2026-09-18 |
| **NOT doing a retry** is safe because after A1a no anchor depends on what discovery returned, so a missing root costs that root's strikes and cannot mis-anchor another root | mechanism | the rule reads only `expiry` and `calendar.contract_months`; `_expiry_by_root` is not referenced by the new body | 2026-09-18 |
| **NOT doing a retry** is also the smaller change because `_discovery_retry_loop` already exists and stands down by design once a chain came back | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:1381-1390` (`_chain_needs_retry`) and `:890-896` | 2026-09-18 |
| **NOT resetting `_missing_roots` on disconnect** is safe because `current_options_status` returns on `not self._connected` before it could be read | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:508-509` | 2026-09-18 |
| On the ES UOA tap, `_candidate_option_contracts()` minus the roots in the discovery payload is `['ESU6', 'ESV6']`, that is the whole of the requested set | measured | command C below → `ES ... requested=['ESU6','ESV6'] ... MISSING=['ESU6','ESV6']`, `count[ESU6]=0`, `count[ESV6]=0` over 2,160 instruments | 2026-09-18 |
| On the NQ UOA tap the same quantity is `['NQU6', 'NQV6']`, again the whole requested set | measured | command C below → `NQ ... MISSING=['NQU6','NQV6']`, both counts 0 over 826 instruments | 2026-09-18 |
| On GC the same quantity is `['OGV6']`, which is the defect A1.4 exists to report | measured | command C below → `GC ... MISSING=['OGV6']`, `count[OGV6]=0`, `count[OGX6]=160` over 1,084 instruments | 2026-09-18 |
| So an unscoped missing-roots warning and status branch would fire permanently on ES and NQ | measured | the three rows above: the ES and NQ sets are non-empty and contain every requested root, on the only chains either tap has persisted | 2026-09-18 |
| `trade_only` is True on exactly the ES and NQ UOA taps and nowhere else | mechanism | `src/booksmart/options/feeds/factory.py:273` is the only `trade_only=True` in `src/`, inside `create_uoa_tap_feed`, and `src/booksmart/main.py:3033-3037` calls it only when the options arm is a `CboeIndexOptionsSpec` with a `uoa_source`, which is ES and NQ | 2026-09-18 |
| `_trade_only` is already the predicate this codebase uses to mean "this feed is a tap, not the analytics chain" | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:970` skips `_sync_symbol_subscriptions` on it, and `:201` names it "Trade-only tap (D236)" | 2026-09-18 |
| **NOT diagnosing why the ES/NQ bridge reply carries no monthly-rooted instrument** is correct for this package, because A1's deliverable is GC's anchor and the missing-roots report, and the ES/NQ tap discovery is package B's subject | mechanism | the CONTRACT's anti-goals list "No package B item", and no deliverable names the ES or NQ tap | 2026-09-18 |

**Command A** (the anchor derivation; re-derives the three-rule table under "A1 design, locked").
Runs in about 2 s. Quoted in full so it needs no scratchpad file:

```powershell
$env:PYTHONPATH="src"; @'
from datetime import date
from booksmart.core.contract_calendar import NUM_TO_MONTH_CODE
from booksmart.products.gc import GC

cal = GC.calendar

def walk(expiry, rule):
    y, m = expiry.year, expiry.month
    for _ in range(24):
        code = NUM_TO_MONTH_CODE[m]
        if m in cal.contract_months and rule(code, y, expiry):
            return cal.get_contract(code, y).symbol
        m += 1
        if m > 12:
            m, y = 1, y + 1
    return "?"

decided = lambda c, y, e: cal.calculate_option_expiry(c, y) >= e
superseded = lambda c, y, e: cal.calculate_expiry(c, y) > e
naive = lambda c, y, e: cal.calculate_expiry(c, y) >= e

rows = ["2026-06-04", "2026-07-02", "2026-07-28", "2026-07-29", "2026-08-07",
        "2026-08-25", "2026-09-18", "2026-09-23", "2026-09-24", "2026-09-25",
        "2026-09-28", "2026-10-01", "2026-10-02", "2026-10-27"]
print("expiry      decided  rev1_ltd_after  ltd_onafter")
for s in rows:
    e = date.fromisoformat(s)
    print(f"{s}  {walk(e, decided)}     {walk(e, superseded)}           {walk(e, naive)}")
'@ | python -
```

Output on 2026-09-18 at `f3dc39b1`:

```
expiry      decided  rev1_ltd_after  ltd_onafter
2026-06-04  GCQ6     GCQ6           GCQ6
2026-07-02  GCQ6     GCQ6           GCQ6
2026-07-28  GCQ6     GCQ6           GCQ6
2026-07-29  GCV6     GCV6           GCQ6
2026-08-07  GCV6     GCV6           GCV6
2026-08-25  GCV6     GCV6           GCV6
2026-09-18  GCV6     GCV6           GCV6
2026-09-23  GCV6     GCV6           GCV6
2026-09-24  GCV6     GCV6           GCV6
2026-09-25  GCZ6     GCV6           GCV6
2026-09-28  GCZ6     GCZ6           GCV6
2026-10-01  GCZ6     GCZ6           GCZ6
2026-10-02  GCZ6     GCZ6           GCZ6
2026-10-27  GCZ6     GCZ6           GCZ6
```

**Command B** (mutant discrimination; it is what makes every A1 mutation row falsifiable before
the code is written). Same preamble as command A, so only the differing half is repeated:

```powershell
$env:PYTHONPATH="src"; @'
from datetime import date
from booksmart.core.contract_calendar import NUM_TO_MONTH_CODE
from booksmart.products.gc import GC

cal = GC.calendar

def walk(expiry, hit, start=0):
    y, m = expiry.year, expiry.month
    first = True
    for _ in range(24):
        code = NUM_TO_MONTH_CODE[m]
        if not (first and start) and m in cal.contract_months and hit(code, y, expiry):
            return cal.get_contract(code, y).symbol
        first = False
        m += 1
        if m > 12:
            m, y = 1, y + 1
    return "?"

BASE = lambda c, y, e: cal.calculate_option_expiry(c, y) >= e
MUTANTS = {
    "comparator >= -> >": (lambda c, y, e: cal.calculate_option_expiry(c, y) > e, 0),
    "start at month + 1": (BASE, 1),
    "calculate_option_expiry -> calculate_expiry (futures LTD)":
        (lambda c, y, e: cal.calculate_expiry(c, y) >= e, 0),
}

CASES = {
    "N1 monthly_uses_settlement_contract  OGQ6 @2026-07-28": "2026-07-28",
    "N2 weekly_back_half_of_monthly_window @2026-07-02": "2026-07-02",
    "N3 weekly_past_monthly_boundary      @2026-08-07": "2026-08-07",
    "N4 serial monthly OGX6               @2026-10-27": "2026-10-27",
    "N5 weekly one day past OGV6          @2026-09-25": "2026-09-25",
    "N6 monthly boundary OGV6             @2026-09-24": "2026-09-24",
}

for name, (hit, start) in MUTANTS.items():
    killed = []
    for case, s in CASES.items():
        e = date.fromisoformat(s)
        if walk(e, hit, start) != walk(e, BASE):
            killed.append(case.split()[0])
    print(f"{name:58s} KILLED_BY={killed or 'NOTHING (EQUIVALENT)'}")

fm = lambda e: cal.get_front_month(e).symbol
killed = [c.split()[0] for c, s in CASES.items()
          if fm(date.fromisoformat(s)) != walk(date.fromisoformat(s), BASE)]
print(f"{'body -> get_front_month(expiry)':58s} KILLED_BY={killed}")
'@ | python -
```

Output on 2026-09-18 at `f3dc39b1`:

```
comparator >= -> >                                         KILLED_BY=['N1', 'N6']
start at month + 1                                         KILLED_BY=NOTHING (EQUIVALENT)
calculate_option_expiry -> calculate_expiry (futures LTD)  KILLED_BY=['N5']
body -> get_front_month(expiry)                            KILLED_BY=['N1', 'N2', 'N6']
```

**Command C** (Q3: the missing-roots set on each product's own persisted discovery payload). Reads
three JSON files written by the running feeds at 06:38-06:39Z on 2026-09-18 and nothing live, so it
is re-runnable and takes about 3 s:

```powershell
$env:PYTHONPATH="src"; @'
import json
from collections import Counter
from datetime import date
from pathlib import Path

from booksmart.products.es import ES
from booksmart.products.gc import GC
from booksmart.products.nq import NQ

def root_of(symbol):
    return symbol.split(" ", 1)[0] if " " in symbol else symbol[:4]

cases = [
    ("GC", GC, Path(r"D:\booksmart-data\options_chains\GCZ6_COMEX.json")),
    ("ES", ES, Path(r"D:\booksmart-data\es\options_chains\ESU6_CME.json")),
    ("NQ", NQ, Path(r"D:\booksmart-data\nq\options_chains\NQU6_CME.json")),
]
print(f"TODAY={date.today()}")
for name, spec, path in cases:
    uoa = getattr(spec.options, "uoa_source", None) or spec.options
    requested = uoa.symbology.candidate_monthly_contracts(spec.calendar, date.today())
    instruments = json.loads(path.read_text(encoding="utf-8"))["instruments"]
    roots = Counter(root_of(str(i.get("symbol", ""))) for i in instruments)
    missing = [r for r in requested if r not in roots]
    print(f"\n=== {name} instruments={len(instruments)} requested={requested}")
    print(f"  top_roots={roots.most_common(6)}")
    print(f"  MISSING={missing}")
    for r in requested:
        print(f"    count[{r}]={roots.get(r, 0)}")
'@ | python -
```

Output on 2026-09-18 at `f3dc39b1`, abridged to the three `MISSING` lines and their counts:

```
TODAY=2026-09-18
=== GC instruments=1084 requested=['OGV6', 'OGX6']
  top_roots=[('OGX6', 160), ('OG3U6', 160), ('G3MU6', 160), ('G4TU6', 160), ('G4WU6', 160), ('0OGX6', 80)]
  MISSING=['OGV6']
    count[OGV6]=0
    count[OGX6]=160
=== ES instruments=2160 requested=['ESU6', 'ESV6']
  top_roots=[('EW3U6', 240), ('EW4U6', 240), ('E3AU6', 240), ('E4BU6', 240), ('E4CU6', 240), ('E4DU6', 240)]
  MISSING=['ESU6', 'ESV6']
    count[ESU6]=0
    count[ESV6]=0
=== NQ instruments=826 requested=['NQU6', 'NQV6']
  top_roots=[('QN3U6', 544), ('QN4U6', 186), ('QN1V6', 96)]
  MISSING=['NQU6', 'NQV6']
    count[NQU6]=0
    count[NQV6]=0
```

**Command D** (the gap between the option termination and the calendar's futures date, per cycle
month). This is the command that refuted revision 1's "one business day apart by construction", so
it is quoted rather than summarised. Runs in under a second:

⚠️ **Revised in round 2 (G3): the old form counted WEEKDAYS and printed them in a column headed
`bus_days`.** Both columns are printed now, because the difference is the finding. The calendar's
own `_is_business_day` (`contract_calendar.py:155`) knows the exchange holidays and `weekday() < 5`
does not, so the two disagree on `J7` (2027-03-26 is Good Friday) and on `Z7` (2027-11-25 is
Thanksgiving). Revision 2's docstring said "1 to 3 business days later" off the weekday column; the
true range over these two years is **1 to 2**, and per the ruling no day count ships in a docstring
at all, because a range measured over 2026 and 2027 is not a fact about the calendar rule.

```
PYTHONPATH=src python -c "
from datetime import timedelta
from booksmart.products.gc import GC
from booksmart.core.contract_calendar import NUM_TO_MONTH_CODE
cal = GC.calendar
print('code  opt_term    fut_expiry  cal_days  weekdays  bus_days')
for y in (2026, 2027):
    for m in cal.contract_months:
        c = NUM_TO_MONTH_CODE[m]
        o = cal.calculate_option_expiry(c, y)
        f = cal.calculate_expiry(c, y)
        days = [o + timedelta(days=i) for i in range(1, (f - o).days + 1)]
        wd = sum(1 for d in days if d.weekday() < 5)
        bus = sum(1 for d in days if cal._is_business_day(d))
        print(f'{c}{y%10}    {o}  {f}  {(f-o).days:>8}  {wd:>8}  {bus:>8}')
"
```

```
code  opt_term    fut_expiry  cal_days  weekdays  bus_days
G6    2026-01-27  2026-01-28         1         1         1
J6    2026-03-26  2026-03-27         1         1         1
M6    2026-05-26  2026-05-27         1         1         1
Q6    2026-07-28  2026-07-29         1         1         1
V6    2026-09-24  2026-09-28         4         2         2
Z6    2026-11-24  2026-11-25         1         1         1
G7    2027-01-26  2027-01-27         1         1         1
J7    2027-03-24  2027-03-29         5         3         2
M7    2027-05-25  2027-05-26         1         1         1
Q7    2027-07-27  2027-07-28         1         1         1
V7    2027-09-27  2027-09-28         1         1         1
Z7    2027-11-23  2027-11-26         3         3         2
```

**What survives from it, and it is only this:** `calculate_expiry` lands strictly after
`calculate_option_expiry` on every cycle month measured, so it is a later, roll-style date and never
the option termination. The size of the gap is calendar trivia and is not load-bearing anywhere.

**Command E** (today's pre-fix anchors, the red state A1 exists to change). Replaces revision 1's
citation of a scratchpad script, which is review finding F2. Runs in about 2 s:

```
PYTHONPATH=src python -c "
from datetime import datetime, timezone
from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed
f = NatsOptionsFeed()
f._expiry_by_root['OGV6'] = datetime(2026, 9, 24, tzinfo=timezone.utc)
f._expiry_by_root['OGX6'] = datetime(2026, 10, 27, tzinfo=timezone.utc)
for root, d in [('G1WV6', (2026, 10, 1)), ('OGX6', (2026, 10, 27)),
                ('OGU6', (2026, 8, 25)), ('G1WV6', (2026, 9, 18)),
                ('OGV6', (2026, 9, 24))]:
    print(root, d, '->', f._underlying_for_root(root, datetime(*d, tzinfo=timezone.utc)))
"
```

```
G1WV6 (2026, 10, 1) -> GCX6
OGX6 (2026, 10, 27) -> GCX6
OGU6 (2026, 8, 25) -> GCU6
G1WV6 (2026, 9, 18) -> GCV6
OGV6 (2026, 9, 24) -> GCV6
```

`GCX6` and `GCU6` name no contract at all, which is the whole of A1: `contract_for_symbol` refuses
a non-cycle month (`src/booksmart/core/contract_calendar.py:380-382`), so the subscription goes out
on a symbol the bridge can match nothing against.

**Follow-up F-A1-Q1, owner: the dispatching session, window closes 2026-09-25.** After A1 is live,
watch the GC chain whose expiry is 2026-09-25 through one US session and record whether it takes a
print in `public.options_trades` or an OI row in `booksmart_data.oi_daily`. A print or an OI row
under `underlying='GC'` for that expiry confirms the chain is real and the anchor reaches it; a
silent session says the anchor is pointing the subscription at a contract that chain never settles
into, and the rule flips back to strictly-after for weeklies. The cost of being wrong is one chain
with quotes and no prints for at most a week. Refuting query:

```
select expiration::date, count(*), max(observation_date)
from booksmart_data.oi_daily
where underlying = 'GC' and expiration::date = date '2026-09-25'
group by 1;
```

**Consequence for S4, and it is a design change round 2 forces: the missing-roots warning and the
degraded status branch are computed only when `not self._trade_only`.** Without that scope both
fire on every ES and NQ discovery cycle forever, because neither tap's payload has ever carried a
monthly-rooted instrument, so the branch would report both products degraded permanently and the
warning would repeat on every re-discovery. The gate is one predicate, it is the flag this codebase
already uses to mean "tap, not analytics chain", and it is pinned by its own test and its own
mutation row in S4.

### A2, item 4b: the `all` bucket's `oi_shift`

| claim | label | evidence | when |
|---|---|---|---|
| On 90 paired GC rows over two days the composite carries a nonzero `oi_shift_score` on 36 and the persisted `all` bucket on 0 | measured | `psql` join of `public.hedging_pressure` and `booksmart_data.options_snapshots` within 2 s → `GC | 90 | 36 | 0 | 0.0471` | 2026-09-18 |
| On those same 90 rows the largest `score` gap is 0.0471 | measured | same query, `max_score_gap` column | 2026-09-18 |
| On those same 90 rows the `direction` word disagrees on 2 | measured | same join selecting `count(*) filter (where c.direction <> b.bucket_dir)` → `90 | 2` | 2026-09-18 |
| `_compute_buckets` computes every bucket's hedging with no `oi_shift`, which is the mechanism | mechanism | `src/booksmart/options/engine.py:1120`, `"hedging": self._compute_hedging_pressure(snapshot),` | 2026-09-18 |
| The pipeline mutates the composite after the buckets are built, so the `all` bucket must hold a COPY | mechanism | `src/booksmart/options/engine.py:1306`, `hedging["buckets"] = buckets` | 2026-09-18 |
| Without the copy the persisted `bucket_metrics` is self-referential and fails to serialize | measured | scratchpad `a2_probe2.py` → `PERSIST no-copy: json.dumps raised -> Circular reference detected` | 2026-09-18 |
| The `OPTIONS_LADDER` payload is NOT circular even without the copy, because `_ladder_bucket_hedging` rebuilds a fresh dict, so a wire-only assertion cannot kill that mutant | measured | same probe → `wire json len: 2991` with the no-copy graph in place | 2026-09-18 |
| No serializer change is needed: unknown hedging keys pass through as `components` | mechanism | `src/booksmart/websocket/serializers.py:905-951`, `_HEDGING_NON_COMPONENT_KEYS` does not name `oi_shift_score` | 2026-09-18 |
| Only two readers consume a bucket's hedging dict, and neither is the signal path | mechanism | `src/booksmart/ai/prompt_builder.py:1849-1870` (`<hedging_pressure_buckets>`) and `src/booksmart/websocket/serializers.py:986`; the specialists' directional read is the top-level composite block immediately above `:1849` | 2026-09-18 |
| **NOT giving the term to `0dte`, `1dte`, `weekly` and `monthly`** is correct because the OI-shift inputs are filtered by a spot band only and carry no expiration filter, so the same number would be attributed to four disjoint expiry views | mechanism | `src/booksmart/options/repository.py:209-239`, `get_oi_shift_inputs(self, spot, band=100.0)` filters `spot +/- band` and nothing else | 2026-09-18 |
| Red-test literals: with the OI maps in Step A2.1 the composite is `oi_shift_score` 0.3799 and `score` 0.182, while the bare call is 0.0 and 0.125 | measured | scratchpad `a2_probe.py` → those four values | 2026-09-18 |

### A3, item 1a: the `SHORT_DATED_OTM` collision

| claim | label | evidence | when |
|---|---|---|---|
| Over 30 days `public.uoa_events` holds VOLUME_SPIKE 31,574, SHORT_DATED_OTM 20,159 and BLOCK_TRADE 2,696, and no SKEW_SHIFT row at all | measured | `psql -c "select signal_type, count(*), round(100.0*count(*)/sum(count(*)) over (), 1) from public.uoa_events where ts >= now() - interval '30 days' group by 1 order by 2 desc;"` → 58.0% / 37.0% / 5.0%, three rows | 2026-09-18 |
| SHORT_DATED_OTM is 39.0% of what the SPIKE chip renders | measured | arithmetic on the same query: 20159 / (31574 + 20159) = 0.3897 | 2026-09-18 |
| One map serves both wire paths, so one line fixes both | mechanism | `src/booksmart/websocket/serializers.py:601-606` and `src/booksmart/websocket/history_api.py:67` and `:554` | 2026-09-18 |
| **NO frontend source change is needed**: the value is typed `string`, rendered verbatim into one CSS class, with no per-value branch | mechanism | `frontend/src/types/events.ts:258` and `:300`; `frontend/src/features/options/optionsLogic.ts:92` and `:115`; `frontend/src/features/options/UoaFeed.tsx:54` | 2026-09-18 |
| The gate that must move is a `small` test that runs in the default selection | mechanism | `tests/e2e/test_uoa_contract.py:23` (`pytestmark = pytest.mark.small`) and `:237` (`valid_frontend = {"BLOCK", "SPIKE", "UNUSUAL_RATIO", "ACCUMULATION"}`) | 2026-09-18 |
| **NOT updating the mock vocabulary** leaves no test red: the two assertions naming the three-value set score the MOCK's generated values, which this change does not touch | mechanism | `frontend/src/features/options/optionsHistory.test.tsx:82` and `:92` assert over rows from `frontend/src/services/mock/history.ts:549`, whose generator list is unchanged | 2026-09-18 |

### A4, item 5: the zero-gamma marker

| claim | label | evidence | when |
|---|---|---|---|
| Rows are drawn on an ordinal axis while the marker is placed on a price-linear axis | mechanism | `frontend/src/components/micro/LadderBars.tsx:65` (`const y = i * rowH + rowH / 2`) against `:94` (`const yz = ((hi - ann.zeroGamma) / span) * (H - rowH) + rowH / 2`) | 2026-09-18 |
| On the latest live GC ladder the two axes put the marker 27.2 px apart on a 220 px module | measured | `node -e` over strikes 4500/4450/4425/4405/4400/4390/4375/4300/4280/4250 with `zeroGamma` 4363.41025881302 → ordinal 146.3996574148475, current 119.1790750200882 | 2026-09-18 |
| The current position reads as strike 4390 while zero gamma is 4363.41, a 26.6-point error | measured | same run: row centres are 11, 33, 55, 77, 99, 121, ...; 119.18 is 1.82 px from the 4390 row's centre | 2026-09-18 |
| The existing LadderBars test cannot see this: it asserts only that the canvas was sized | mechanism | `frontend/src/components/micro/micro.test.tsx:87-99`, whose only assertion is `expect(canvas.width).toBe(300)` via `expectDrawn` | 2026-09-18 |
| Red-test literals: for strikes 4400/4390/4300 at height 300 and `zeroGamma` 4345, the ordinal answer is 200 and the current code gives 160 | measured | `node -e` → `ordinal 200 current 160` | 2026-09-18 |
| The clamp and degenerate arms are total and produce no NaN: above-range 50, below-range 250, exactly-on-a-row 150, fewer than two rows null, interior duplicate strikes 150 | measured | same `node -e` run | 2026-09-18 |
| **Deleting the `yz >= 0 && yz <= H` guard is safe** because the new function's range is `[rowH/2, H - rowH/2]` by construction | mechanism | every return is `centre(i)` or `centre(i) + f * rowH` with `0 <= f <= 1` and `0 <= i <= n-1` | 2026-09-18 |

### A5, item 8b: `fmtTs`

| claim | label | evidence | when |
|---|---|---|---|
| `fmtTs` is the only time formatter with no `timeZone`, so it renders in the viewer's zone | mechanism | `frontend/src/products/format.ts:63` | 2026-09-18 |
| Six application-source sites already pin `Africa/Harare` | measured | `rg -n "Africa/Harare" frontend/src` → `shell/Clocks.tsx:26` and `:33`, `features/intel/format.ts:3`, `features/chart/engine/axes.ts:188`, `features/intel/SignalBoard.tsx:69` and `:90` (the rest of the hits are test files and comments) | 2026-09-18 |
| The codebase already knows about the defect and works around it locally | mechanism | `frontend/src/features/intel/SignalBoard.tsx:88`, "bare `fmtTs` follows the host TZ", above a local CAT formatter at `:90` | 2026-09-18 |
| Ten call sites across eight components inherit the drift | measured | `rg -n "fmtTs" frontend/src` → `HedgingDetail.tsx:52`, `TapeList.tsx:80`, `SviDetail.tsx:60` and `:71`, `DeltaDetail.tsx:86`, `UoaFeed.tsx:47`, `GatedAttempts.tsx:38`, `PlacementSection.tsx:134`, `CycleTimeline.tsx:227` and `:228` | 2026-09-18 |
| The existing `fmtTs` test asserts only the shape and says why | mechanism | `frontend/src/products/format.test.ts:80-81`, "exact value is TZ-dependent, so just assert the shape" | 2026-09-18 |
| A `process.env.TZ` arm works in this vitest setup and is the repo's own pattern | mechanism | `frontend/src/features/intel/SignalBoard.test.tsx:215-239`, which passes today in the two-file run below | 2026-09-18 |
| Epoch 1,789,000,000 renders `02:26:40` in `Africa/Harare` and `20:26:40` in `America/New_York` | measured | `node -e` → those two values, node v25.4.0 | 2026-09-18 |
| **NOT adding `hourCycle: 'h23'`** costs nothing: `en-GB` with `hour12: false` already renders midnight as `00:00:00` on this ICU, and no existing pinned site sets it | measured | `node -e` on 2026-09-10T22:00:00Z in `Africa/Harare` → `00:00:00` | 2026-09-18 |
| Pinning makes the chart marker tests more consistent, not less | mechanism | `frontend/src/features/chart/markerCardContent.test.ts:26` and `:33` already format expected stamps through `Africa/Harare` | 2026-09-18 |
| TypeScript is outside the comment budget, so A4's and A5's docstrings are ungated | mechanism | `scripts/comment_budget.py:215` filters `-- "*.py"` | 2026-09-18 |

### Verification, and the implementer's 30 s ceiling

| claim | label | evidence | when |
|---|---|---|---|
| The three-file pytest selection runs in 4.5 s wall | measured | `$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py tests/options/test_gex_buckets.py tests/e2e/test_uoa_contract.py -q` → `101 passed in 2.12s`, `ELAPSED_SECONDS=4.5` | 2026-09-18 |
| The FOUR-file selection this revision moves the CONTRACT to passes at the plan's end state, in 8.3 s wall | measured | scratch copy of HEAD with every FIND/REPLACE in this plan applied; `$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py tests/options/test_gex_buckets.py tests/e2e/test_uoa_contract.py tests/options/test_uoa_tap_wiring.py -q` → `130 passed in 4.57s`, `ELAPSED_S=8.32` | 2026-09-18 |
| Neither fixture G1 and G8 name is red before S2, so the repairs belong inside the green commit | measured | same scratch harness with S1a to S1c applied only: `python -m pytest ...test_subscribe_options_underlying_command_shape ...test_gc_underlying_for_root_unchanged -q` → `2 passed in 2.73s` | 2026-09-18 |
| The S1 red state is still `4 failed, 5 passed` after the S1b test was renamed for G6 | measured | same S1 scratch copy: `python -m pytest tests/options/test_rithmic_feed.py -q -k "underlying_for_root or never_names_an_unlisted"` → `4 failed, 5 passed, 75 deselected in 2.00s`, the four named in the S1 table | 2026-09-18 |
| The two-file vitest selection runs in 2.5 s wall with a warm cache | measured | `node node_modules/vitest/vitest.mjs run src/products/format.test.ts src/components/micro/micro.test.tsx` from `frontend/` → `Test Files 2 passed (2)`, `Tests 22 passed (22)`, `ELAPSED_SECONDS=2.5` | 2026-09-18 |
| A COLD vitest run exceeds the implementer's 30 s ceiling | measured | first `npx vitest run src/products/format.test.ts` of the session took 39 s, 18.47 s of it environment setup | 2026-09-18 |
| Today the feed reports `(True, "")` after a discovery that returned nothing for a requested monthly root | measured | scratchpad `a1b_probe.py`, which drives `_do_subscribe_chain` with `_candidate_option_contracts` stubbed to `["OGQ6", "OGV6"]` and the fake returning only `OGQ6` → `status after quote: (True, '')` | 2026-09-18 |
| `_do_subscribe_chain` leaves `_awaiting_first_quote` True, so a status test must clear it and seed one quote to reach the tail of the ladder | measured | same probe → `status before quote: (False, 'Waiting for first live options quote')`, then `(True, '')` once both are arranged | 2026-09-18 |
| `_filter_discovered_options` applies no membership check against the candidate monthly list, so a serial root survives it | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:1012-1098`: put/call, product allow-list, parse, strike band, DTE, and nothing else | 2026-09-18 |
| `OGX6 C2650` and `OGU6 C2650` parse and pass the filters with `product_code` `OG`, spot 2650 and a 40-day expiry | measured | `python -c` on a bare feed → both parse; `option_products ['OG']`, `max_days_to_expiry 75`, `strike_band_dollars 200.0` | 2026-09-18 |

### Added while writing Steps and Risks

Five checks run after the Decisions section was already on disk. None of them moved a decision; two
of them moved what is written in Risks, and the fifth strengthened D-A1.3.

| claim | label | evidence | when |
|---|---|---|---|
| A serial root survives discovery end to end and the feed publishes `underlying=GCU6` for it today | measured | scratchpad `a1_serial_payload_probe.py`, driving `_do_subscribe_chain` with a fake returning `OGU6 C2650` at +54 days → `matched: 1`, `sub cmd count: 1`, `underlying: GCU6 expiration: 20261111` | 2026-09-18 |
| A feed built with no symbology takes the futures-chain fallback for its candidate roots, returning `['OGZ6', 'OGG7']` today | measured | same probe → `candidates: ['OGZ6', 'OGG7']`, against the serial-aware pair `GCOptionSymbology.candidate_monthly_contracts` produces | 2026-09-18 |
| `_compute_buckets` has exactly one production call site | measured | `Grep "_compute_buckets\(" src` → `engine.py:1066` (the def) and `engine.py:1299`; every other hit is a test | 2026-09-18 |
| `NatsOptionsFeed` has TWO production constructors, the second a per-product UOA trade tap | mechanism | `src/booksmart/options/feeds/factory.py:122` and `:261`; the second passes `calendar=calendar` and `uoa_source.symbology`, and `:270` records that nothing consumes its snapshot queue | 2026-09-18 |
| Both production constructors always pass a symbology, so `_GC_SYMBOLOGY` is a test-path fallback | mechanism | `factory.py:125` is `getattr(options_spec, "symbology", None) or GCOptionSymbology()`; `factory.py:264` is `symbology=uoa_source.symbology` | 2026-09-18 |
| `comment_budget.py` scores only the ADDED lines inside a region, so growing an existing docstring by 4 lines cannot trip the 15-line cap | mechanism | `scripts/comment_budget.py:146`, `count = sum(1 for lineno in region.lines if lineno in added)`, compared against `CAPS[region.kind]` at `:147-148` | 2026-09-18 |
| E501 is not enforced here, so none of the new lines can fail on length | mechanism | `pyproject.toml:87` sets `line-length = 100` and `:120` records E501 as declared but never enforced | 2026-09-18 |

**A reason for NOT doing work, with the same evidence bar.** Three of them:

| claim | label | evidence | when |
|---|---|---|---|
| A3 needs no frontend source change, so none is planned | mechanism | `frontend/src/features/options/optionsLogic.ts:92` types `signalType` as bare `string`; `UoaFeed.tsx:54` renders `{row.signalType}` under one CSS class with no per-value branch | 2026-09-18 |
| The four `['SPIKE', 'BLOCK', 'UNUSUAL_RATIO']` assertions in `optionsHistory.test.tsx` need no edit, so none is planned | mechanism | `optionsHistory.test.tsx:82`, `:92`, `:101`, `:132` score values produced by `services/mock/history.ts:549` and `services/mock/fixtures/events.ts:479`, which pick from their own three-value tuple and are not changed | 2026-09-18 |
| `test_all_bucket_hedging_carries_the_composite_oi_shift` cannot see the `all_hedging=hedging` keyword at `engine.py:1299`, because it calls `_compute_buckets` directly | mechanism | that test's own body in S5b, `engine._compute_buckets(chain, NOW, all_snapshot=..., all_hedging=...)` | 2026-09-18 |
| ⚠️ **REFUTED in round 2 (G9), and the row it replaces is kept visible because it was a reason for NOT doing work.** Revision 2 claimed "a pipeline-level test would not discriminate either: with no OI pair the composite and the bucket's own recomputation are the same call", labelled `mechanism` off `engine.py:869` and `:1029`. The antecedent is true and the conclusion is false: `_run_pipeline_blocking` takes `oi_shift` as a parameter, so a test supplies the pair directly and never needs a harness that has one | measured | scratch end state, 2026-09-18: deleting `all_hedging=hedging,` from the `_compute_buckets` call gives `1 failed, 13 passed in 3.90s`, failing `test_pipeline_hands_the_composite_to_the_all_bucket` on `AssertionError: OPTIONS_LADDER bucket 'all' publishes oi_shift_score=0.0 while the composite the pipeline persists carries 0.3799` | 2026-09-18 |
| The pipeline seam test is not a second copy of the helper test: at the S5 red state the two fail for different reasons | measured | same scratch copy with S1 to S5 applied and nothing after: `2 failed, 12 passed in 4.59s`, the helper test on `TypeError: OptionsEngine._compute_buckets() got an unexpected keyword argument 'all_hedging'` and the pipeline test on the `oi_shift_score=0.0` assertion | 2026-09-18 |
| The only pipeline harness available here supplies no OI pair, because the engine it builds has no repository | mechanism | `src/booksmart/options/engine.py:356-368`, `_load_oi_shift` reads `self.repository`; `tests/options/test_gex_integration.py:462-466` constructs `OptionsEngine(feed=..., config=..., greeks_sink=...)` with none | 2026-09-18 |
| So S6d is verified by an exact presence count rather than by a mutant, and this is stated in S6 rather than left as "verify by reading" | mechanism | the count command in S6's mutation section, expected output `1` | 2026-09-18 |
| **NOT adding an integration test for S6d** is the right call: asserting that `_compute_buckets` was CALLED with the keyword is a mock assertion on an internal call rather than on a seam | mechanism | the D497 rule in `AGENTS.md`, "mock only where the call is the effect"; here the effect is the published bucket, which the S5 red test already asserts | 2026-09-18 |

## Decisions

**D-A1.1 (REVISED round 2) — The anchor is the first contract in the calendar's own
`contract_months` cycle whose `calculate_option_expiry` is ON OR AFTER the option expiry.** It
reads only the expiry and the calendar, so no root's anchor can move because another root failed
to discover, which is the whole defect. **Supersedes revision 1's "whose last trade date is
strictly after the option expiry"**, on the operator's ruling at
`tasks/options-bugs-2026-09-18.md:126-135` and review finding F3: `calculate_expiry` always lands
after the same month's OG termination, by one business day on most cycle months and by two where
the walk-back fires (command D), so the strict comparator was compensating for the wrong input
rather than expressing a rule.

**D-A1.2 — Seeded by walking the delivery cycle with `get_contract`, never by `get_front_month`.**
`get_front_month` rolls at first notice, about a month before last trade date, so it answers GCV6
for a 2026-07-02 option whose real settlement is GCQ6. Unchanged by round 2.

**D-A1.3 (REVISED round 2) — On or after, not strictly after, and the comparator is not a free
choice once the input is right.** An option terminating on the same day its own monthly OG chain
terminates settles into that month: `OGQ6` terminates 2026-07-28 and settles into `GCQ6`, `OGV6`
terminates 2026-09-24 and settles into `GCV6`. A strict `>` sends both to the NEXT cycle contract
and breaks two assertions that already ship. **Supersedes revision 1's "Strictly after, not
on-or-after"**, whose stated reason - that an option cannot settle into a contract that stops
trading the same day - was an argument about the FUTURES last trade date and does not apply to a
comparison against the OPTION termination date. ⚠️ **The revision-1 text also cited
`EquityIndexOptionSymbology` at `products/base.py:451-462` as drawing the same line, and that
citation argues the opposite once read whole**: `settlement_contract` there uses the INCLUSIVE form
for monthly roots (`get_front_month(expiry - 1 day)`, whose docstring at `:446-449` says
"inclusive `>=`") and the strict form only for weekly and daily roots against a FUTURES expiry.

**D-A1.4 — It lives on `GCOptionSymbology.settlement_contract`, mirroring the equity one.** That
keeps the product grammar in the product module and leaves `_underlying_for_root` as a two-line
delegation, which is what the brief asked for.

**D-A1.5 — A bare feed falls back to a module-level `GCOptionSymbology()`, not to inline logic.**
`_symbology` defaults to `None`, and `_parse_symbol` already takes exactly this shape at
`nats_options_feed.py:119`; without it the fix would not reach any test that constructs the feed
bare, which is every test in the file.

**D-A1.6 — No prefactor commit for A1, and the reason is structural rather than a shortcut.** The
old body reads `self._expiry_by_root`, and a `settlement_contract(root, expiry, calendar)`
signature cannot see it, so no behaviour-preserving move exists: deleting that read IS the fix.
The resilience evidence is instead the CONTRACT check that the six existing assertions do not move.

**D-A1.7 — A missing monthly root is reported, not retried.** After D-A1.1 a missing root can no
longer mis-anchor anything, so the residue is one expiry's strikes; the timeout path already logs,
serves a cached chain and re-seeds the expiry map, and `_discovery_retry_loop` already exists for
the case where nothing came back at all.

**D-A1.10 (NEW, round 2) — The missing-roots report is computed only when `not self._trade_only`,
so it never fires on the ES or NQ UOA tap.** Measured: on the only discovery payloads either tap
has persisted, every requested monthly root is absent - `['ESU6','ESV6']` of 2,160 instruments and
`['NQU6','NQV6']` of 826 (command C in Premises A1). Unscoped, the warning would repeat on every
re-discovery and the status branch would report both products degraded forever, which is a
recurring false alarm rather than a signal. `_trade_only` is exactly the right predicate: it is set
only by `create_uoa_tap_feed` (`factory.py:273`, the only `trade_only=True` in `src/`), it already
means "tap, not analytics chain" at `nats_options_feed.py:970`, and the taps genuinely have no
chain-completeness contract because nothing consumes their snapshots (D236). ⚠️ **Why the ES/NQ
payload carries no monthly-rooted instrument is NOT diagnosed here and must not be diagnosed in
this package**: it is the ES/NQ tap's discovery, the CONTRACT's anti-goals exclude package B items,
and no deliverable names either tap. It goes to `docs/work-inventory.md` with a trigger.

**D-A1.8 — The degraded branch goes LAST in `current_options_status`, immediately before
`return True, ""`.** Every branch above it describes a worse state, and a partial chain must not
mask "not connected" or "waiting for first quote".

**D-A1.9 — `EquityIndexOptionSymbology` is not touched.** ES and NQ carry 27 to 29 expiries with
open interest today, which is the control that says their rule is right.

**D-A2.1 — The composite is passed into `_compute_buckets` as `all_hedging` and reused, not
recomputed.** `_compute_hedging_pressure` is not idempotent-cheap and the composite already exists
two statements earlier; recomputing it would also need the `oi_shift` pair threaded in, which is
more surface for the same answer.

**D-A2.2 — The `all` bucket holds `dict(all_hedging)`, a shallow copy.** The pipeline then does
`hedging["buckets"] = buckets`, so storing the object itself makes `bucket_metrics` self-
referential and `json.dumps` raises `Circular reference detected`; the copy is taken before that
mutation, so it never grows a `buckets` key.

**D-A2.3 — Only the `all` bucket gets the term.** `get_oi_shift_inputs` filters by a spot band and
not by expiration, so the same number applied to `0dte`, `1dte`, `weekly` and `monthly` would
attribute one whole-chain measurement to four disjoint expiry views.

**D-A2.4 — No serializer and no prompt-builder change.** Unknown hedging keys already pass through
as opaque `components`, so the term reaches both readers the moment the engine puts it there.

**D-A3.1 — The wire value is `OTM`.** It is the brief's working value, it is not already in the
frontend union, and the operator may change the string without changing anything else in this plan.

**D-A3.2 — One line in `_UOA_SIGNAL_TYPE_MAP` serves both wire paths.** `history_api.py:67`
imports the same map, so the live feed and the history replay cannot drift.

**D-A3.3 — No frontend source change.** `signal_type` is typed `string`, rendered verbatim into
one CSS class with no per-value branch, so the new value renders as its own label already.

**D-A3.4 — The mock fixtures keep their three-value vocabulary.** Their assertions score the
mock's own generated values, not the wire contract, so nothing goes red; touching four files and
five assertions for a dev-only chip is outside the brief. It gets a `docs/work-inventory.md` row
with the trigger "next time the UOA mock is regenerated".

**D-A4.1 — The marker y becomes an exported pure function, `zeroGammaY`.** The brief names "the
computed marker y" as the seam, and a canvas assertion cannot see a wrong y; the existing test
proves that by passing today.

**D-A4.2 — A4 gets a prefactor commit.** The extraction is pure arithmetic with no state, so it
can be done behaviour-preservingly and alone, touching no test file; if it forces a test edit,
that edit is the change-detector evidence.

**D-A4.3 — Out-of-range prices clamp to the end rows rather than returning null.** A zero-gamma
level above the top row is real information (the flip is above the whole ladder) and the row it
pins to is the nearest true row; the old code silently drew nothing.

**D-A4.4 — The `yz >= 0 && yz <= H` guard is deleted with the path it guarded.** The new range is
`[rowH/2, H - rowH/2]` by construction, so the guard can never be false and leaving it in would
imply a case that cannot occur.

**D-A5.1 — `fmtTs` pins `Africa/Harare`.** It is the only time surface in the app that does not,
six application-source sites already do, and `SignalBoard.tsx:88` already documents this exact
defect while working around it locally.

**D-A5.2 — No `hourCycle`.** `en-GB` with `hour12: false` already renders midnight `00:00:00` on
this ICU and no existing pinned site sets it, so adding it would make this one site differ for no
behaviour gain.

**D-A5.3 — The shape-only assertion is replaced rather than joined.** Its own comment says "exact
value is TZ-dependent", which stops being true; keeping it would leave a test that passes under
the defect it now exists to prevent.

### Decisions added while writing Steps

Both were reached while drafting the exact edits below, and both are additive. Nothing above is
reopened.

**D-A1.5 — `_candidate_option_contracts` keeps its own symbology lookup and its own no-symbology
fallback. The new `_GC_SYMBOLOGY` fallback reaches the ANCHOR only.** The two are separate
`getattr` sites (`nats_options_feed.py:276` for the anchor, `:1115` for the candidates) and they
answer different questions. Widening the fallback to the candidate walk would change which roots a
bare feed asks the bridge for: measured today, the no-symbology fallback returns `['OGZ6', 'OGG7']`
while `GCOptionSymbology.candidate_monthly_contracts` returns the serial-aware pair, so several
existing payload tests would move. That is outside A1. It is production-inert either way, because
live GC always carries `GCOptionSymbology` - its live `_expiry_by_root` holds `OGX6`, a November
serial, and the futures-chain fallback can only emit cycle letters, so it could not have produced
that root.

**D-A4.5 — `zeroGammaY` keeps a `hi === lo ? 0 : ...` guard for adjacent duplicate strikes, even
though the loop order makes that band unreachable.** The proof that it is unreachable is real (a
price equal to a duplicated strike always matches the band above it first, and the `i === 0` case
is taken by the clamp), but it is a three-step argument about loop order. Twelve characters that
make a pure numeric helper total over its declared input type is the better trade than asking the
implementer to carry that proof. This is not error handling for an impossible scenario: duplicate
strikes are a legal `readonly LadderRow[]`.

---

## Steps

Thirteen commits, in this order. Every step names the exact text to find and the exact text to put
in its place, one verification command that runs in well under 30 s, and - for a green step - the
mutation its test must kill.

**Rules that bind every step.**

- **Red before green, and the red commit is its own commit.** The failing test is committed alone
  so the red state is in git history. Do not squash a red step into its green step.
- **`PYTHONPATH=src` is mandatory** for every pytest command. Without it `booksmart` resolves to a
  different checkout and a red suite is not necessarily yours. In PowerShell: `$env:PYTHONPATH="src"`.
- **Never run the whole suite, `npx tsc -b`, or a bare `npm run build`.** The whole-suite runs
  belong to the dispatching session; a bare `npm run build` writes straight into the live
  `frontend/dist` bind mount that serves the public TLS edge.
- **Ruff after each Python commit**, uncached: `python -m ruff check --no-cache src tests`. The
  `--no-cache` is load-bearing; the cache is keyed on mtime and will report clean on a tree that is
  not.
- **The pre-commit hook will run** `ruff` on staged Python, `scripts/comment_budget.py` and
  `scripts/test_hygiene.py`. Every comment block written below is 3 lines or shorter and every
  docstring is 15 lines or shorter, so none of them trips. Do not add `--no-verify`.
- **Commit subjects** cap at 72 characters with at most 50 after the `type(scope):` prefix, no
  trailing period, no em dash, no AI attribution footer. The subjects below are already inside
  those limits; use them verbatim.
- **The vitest cache must already be warm.** A cold `npx vitest run <file>` measured 39 s on this
  host, over the 30 s ceiling; warm it is 2.5 s. The dispatching session warms it before dispatch -
  see Risks.

| # | commit | subject | files |
|---|---|---|---|
| S1 | A1.1 red | `test(options): pin the gc serial-month settlement anchor` | `tests/options/test_rithmic_feed.py` |
| S2 | A1.2 green | `fix(options): anchor gc chains on the futures calendar` | `src/booksmart/products/base.py`, `src/booksmart/options/feeds/nats_options_feed.py`, `tests/options/test_rithmic_feed.py`, `tests/options/test_uoa_tap_wiring.py` |
| S3 | A1.3 red | `test(options): pin a missing monthly root as degraded` | `tests/options/test_rithmic_feed.py` |
| S4 | A1.4 green | `fix(options): report a partial options chain as degraded` | `src/booksmart/options/feeds/nats_options_feed.py` |
| S5 | A2.1 red | `test(options): pin oi_shift on the all bucket hedging` | `tests/options/test_gex_buckets.py` |
| S6 | A2.2 green | `fix(options): reuse the composite for the all bucket` | `src/booksmart/options/engine.py` |
| S7 | A3.1 red | `test(uoa): pin short_dated_otm as its own wire value` | `tests/e2e/test_uoa_contract.py` |
| S8 | A3.2 green | `fix(uoa): give short_dated_otm the OTM wire value` | `src/booksmart/websocket/serializers.py`, `tests/e2e/test_uoa_contract.py` |
| S9 | A4.1 prefactor | `refactor(chart): extract zeroGammaY from the ladder draw` | `frontend/src/components/micro/LadderBars.tsx` |
| S10 | A4.2 red | `test(chart): pin the zero-gamma marker to the row axis` | `frontend/src/components/micro/micro.test.tsx` |
| S11 | A4.3 green | `fix(chart): place zero-gamma on the ladder row axis` | `frontend/src/components/micro/LadderBars.tsx` |
| S12 | A5.1 red | `test(chart): pin fmtTs to CAT regardless of host tz` | `frontend/src/products/format.test.ts` |
| S13 | A5.2 green | `fix(chart): pin fmtTs to Africa/Harare` | `frontend/src/products/format.ts` |

⚠️ **Why the two fixture repairs S2e and S2f sit INSIDE S2 rather than in a commit of their own.**
Both tests pass at HEAD and both pass after S1, because S1 adds tests and changes no source. They go
red at the instant S2a to S2c land, and they go green again as soon as S2e and S2f do. Splitting
them out either way breaks the rule this sequence exists to keep: putting them before S2 commits
assertions that are wrong against the code as it then stands, and putting them after S2 commits a
state where `tests/options/test_rithmic_feed.py` has two failures the plan did not declare, which is
indistinguishable from the fix being broken. So they are in the green commit, with the source change
that makes them necessary. **S1, S3, S5, S7, S10 and S12 remain the only commits that leave a test
red**, and each leaves exactly the failures its own step names.

### S1 - A1.1 red: pin the GC settlement anchor

**Three edits, all in `tests/options/test_rithmic_feed.py`.**

**S1a.** Give `_FakeNats` a settable symbol, so a serial root can be put on the wire.

FIND:

```python
        def __init__(self, expiration: str = "20260728") -> None:
            self.is_connected = True
            self.published: list[tuple[str, dict]] = []
            self.subscribed: list[str] = []
            self.expiration = expiration
```

REPLACE:

```python
        def __init__(
            self, expiration: str = "20260728", symbol: str = "OGQ6 C2650"
        ) -> None:
            self.is_connected = True
            self.published: list[tuple[str, dict]] = []
            self.subscribed: list[str] = []
            self.expiration = expiration
            self.symbol = symbol
```

FIND:

```python
                                "symbol": "OGQ6 C2650",
                                "put_call_indicator": "C",
```

REPLACE:

```python
                                "symbol": self.symbol,
                                "put_call_indicator": "C",
```

**S1b.** The two anchor-rule tests. FIND (the anchor includes the `def` line that follows, because
the four lines before it appear twice in this file):

```python
    def test_underlying_for_root_weekly_falls_back_to_front_month(self):
        """With no discovered monthlies, the calendar front month is used."""
        feed = self._make_feed()
        assert feed._expiry_by_root == {}
        underlying = feed._underlying_for_root(
            "G1RM6", datetime(2026, 6, 4, tzinfo=timezone.utc)
        )
        assert underlying == "GCQ6"

    def test_filter_weekly_rejected_beyond_weekly_cap(self):
```

REPLACE:

```python
    def test_underlying_for_root_weekly_falls_back_to_front_month(self):
        """With no discovered monthlies, the calendar front month is used."""
        feed = self._make_feed()
        assert feed._expiry_by_root == {}
        underlying = feed._underlying_for_root(
            "G1RM6", datetime(2026, 6, 4, tzinfo=timezone.utc)
        )
        assert underlying == "GCQ6"

    def test_underlying_for_root_serial_monthly_anchors_to_a_cycle_month(self):
        """A serial-month OG root settles into the next listed GC contract.

        COMEX lists gold options on Jan/Mar/May/Jul/Sep/Nov as well, and there
        is no GCU6 or GCX6 future for those to exercise into. Spelling the
        underlying from the root's own letter therefore asks the bridge for a
        contract that does not exist, and a template-105 subscription on one
        returns no trades and no open interest while the per-symbol quotes
        keep arriving (D-A1.1).

        The last two cases pass before the fix as well as after. They are the
        boundary: an option terminating on the same day as a cycle month's own
        OG chain settles into that month, which is what makes the comparator
        inclusive (D-A1.3).
        """
        feed = self._make_feed()
        cases = [
            ("OGU6", datetime(2026, 8, 25, tzinfo=timezone.utc), "GCV6"),
            ("OGX6", datetime(2026, 10, 27, tzinfo=timezone.utc), "GCZ6"),
            ("OGQ6", datetime(2026, 7, 28, tzinfo=timezone.utc), "GCQ6"),
            ("OGV6", datetime(2026, 9, 24, tzinfo=timezone.utc), "GCV6"),
        ]
        for root, expiry, expected in cases:
            got = feed._underlying_for_root(root, expiry)
            assert got == expected, (
                f"{root} expiring {expiry.date()} anchored to {got}, expected "
                f"{expected}: the first listed GC contract whose own OG chain "
                f"terminates on or after this option's expiry"
            )

    def test_underlying_for_root_weekly_ignores_the_discovered_monthlies(self):
        """A weekly anchors on the calendar, not on what discovery returned.

        The map below is this morning's live one: the September serial chain
        timed out inside the bridge, so only OGV6 and the serial OGX6 came
        back. The old rule read the letter of the nearest monthly ON or AFTER
        the weekly, which made every weekly's anchor a function of the last
        search rather than of the listing calendar.

        The 2026-09-25 case is the one date where anchoring on the monthly OG
        termination and anchoring on the calendar's futures date disagree:
        OGV6 terminates 09-24, so a 09-25 weekly is past the October chain and
        belongs to December, while GCV6's own ``expiry_date`` is 09-28. It is
        the case with no tape behind it and it is the one to watch (D-A1.1).
        """
        feed = self._make_feed()
        feed._expiry_by_root["OGV6"] = datetime(2026, 9, 24, tzinfo=timezone.utc)
        feed._expiry_by_root["OGX6"] = datetime(2026, 10, 27, tzinfo=timezone.utc)
        cases = [
            (datetime(2026, 10, 1, tzinfo=timezone.utc), "GCZ6"),
            (datetime(2026, 9, 25, tzinfo=timezone.utc), "GCZ6"),
            (datetime(2026, 9, 18, tzinfo=timezone.utc), "GCV6"),
        ]
        for expiry, expected in cases:
            got = feed._underlying_for_root("G1WV6", expiry)
            assert got == expected, (
                f"weekly expiring {expiry.date()} anchored to {got}, expected "
                f"{expected}; _expiry_by_root held {sorted(feed._expiry_by_root)}"
            )

    def test_underlying_for_root_reads_no_other_root_from_the_payload(self):
        """Deleting a monthly from the expiry map must move no anchor.

        This is the defect stated as a property. On 2026-09-18 the bridge
        answered without OGV6 and every weekly's anchor moved with it. The
        anchor still reads the expiring instrument's OWN expiration; what it
        stops reading is every OTHER root's, so the two answers below are
        equal by construction (D-A1.1).
        """
        expiries = [
            datetime(2026, 9, 18, tzinfo=timezone.utc),
            datetime(2026, 9, 25, tzinfo=timezone.utc),
            datetime(2026, 10, 1, tzinfo=timezone.utc),
        ]
        empty = self._make_feed()
        seeded = self._make_feed()
        seeded._expiry_by_root["OGV6"] = datetime(2026, 9, 24, tzinfo=timezone.utc)
        seeded._expiry_by_root["OGX6"] = datetime(2026, 10, 27, tzinfo=timezone.utc)
        for expiry in expiries:
            without = empty._underlying_for_root("G1WV6", expiry)
            with_map = seeded._underlying_for_root("G1WV6", expiry)
            assert without == with_map, (
                f"weekly expiring {expiry.date()} anchored to {without} with an "
                f"empty expiry map and {with_map} with OGV6 and OGX6 in it; the "
                f"anchor must not depend on what discovery returned"
            )

    def test_filter_weekly_rejected_beyond_weekly_cap(self):
```

**S1c.** The seam test: what actually goes out on `rithmic.command`. FIND:

```python
        # Raw (spaced) symbol stays the subscribed-symbols key.
        assert "OGQ6 C2650" in feed._subscribed_symbols

    @pytest.mark.asyncio
    async def test_disconnect_sends_unsubscribe_options_underlying(self):
```

REPLACE:

```python
        # Raw (spaced) symbol stays the subscribed-symbols key.
        assert "OGQ6 C2650" in feed._subscribed_symbols

    @pytest.mark.asyncio
    async def test_subscribe_underlying_never_names_an_unlisted_contract(self):
        """The published underlying is always a month COMEX lists a GC for.

        Asserted on the wire rather than on the helper, because this payload
        is what the bridge turns into a template-105 subscription. A relative
        expiry keeps the discovery filter's DTE cap satisfied whatever the
        wall-clock date, so the assertion is on the month LETTER rather than
        on a literal contract that would rot (D-A1.2).
        """
        exp = (datetime.now(timezone.utc).date() + timedelta(days=54)).strftime("%Y%m%d")
        fake = self._FakeNats(expiration=exp, symbol="OGU6 C2650")
        feed = self._make_feed(fake)

        await feed._do_subscribe_chain("GC", spot=2650.0)

        sub_cmds = [
            p for s, p in fake.published if p.get("action") == "subscribe_options_underlying"
        ]
        assert len(sub_cmds) == 1
        underlying = sub_cmds[0]["underlying"]
        assert underlying[2] in "GJMQVZ", (
            f"published underlying {underlying!r} names a month COMEX lists no "
            f"gold future for; the bridge answers a template-105 subscription "
            f"on an unlisted contract with no trades and no open interest"
        )

    @pytest.mark.asyncio
    async def test_disconnect_sends_unsubscribe_options_underlying(self):
```

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py -q -k "underlying_for_root or never_names_an_unlisted"
```

**Expected: `4 failed, 5 passed`.** That selector matches exactly 5 tests at HEAD, measured
(`... --collect-only` → `5/80 tests collected`), and S1 adds 4, so the run is 9 selected. The four
failures, with the first failing case in each, measured against the shipped code on 2026-09-18:

| test | first failing case | got today | expected |
|---|---|---|---|
| `..._serial_monthly_anchors_to_a_cycle_month` | `OGU6` @ 2026-08-25 | `GCU6` | `GCV6` |
| `..._weekly_ignores_the_discovered_monthlies` | weekly @ 2026-10-01 | `GCX6` | `GCZ6` |
| `..._reads_no_other_root_from_the_payload` | weekly @ 2026-09-18 | empty map `GCZ6`, seeded map `GCV6` | the two equal |
| `..._never_names_an_unlisted_contract` | published payload | `GCU6` | a `GJMQVZ` letter |

The five passes are the existing anchor tests, which the new rule does not move.

**Positive controls, and they are load-bearing rather than decoration.** Three cases inside the new
tests pass BEFORE the fix as well as after: `OGQ6` @ 2026-07-28 → `GCQ6`, `OGV6` @ 2026-09-24 →
`GCV6`, and the weekly @ 2026-09-18 → `GCV6`. Measured today, all three already answer correctly.
They are in the suite because they are the only cases that kill the comparator mutant in S2's
mutation table: flip `>=` to `>` and the first two go to the next cycle contract. A green run must
keep all three green, and if any of them is red at S1 the fix is not the problem, the harness is.

⚠️ **The 2026-09-25 case inside `..._weekly_ignores_the_discovered_monthlies` fails today too**
(`GCX6`, expected `GCZ6`), so it is not the first failure but it is the assertion that separates the
decided rule from revision 1's. Do not weaken it to `GCV6`: that was revision 1's answer and it is
superseded.

---

### S2 - A1.2 green: anchor on the calendar

**S2a.** Add `settlement_contract` to `GCOptionSymbology` in `src/booksmart/products/base.py`.
`NUM_TO_MONTH_CODE` is already imported at `:17`; add no import. FIND:

```python
            month += 1
            if month > 12:
                month, year = 1, year + 1
        return codes


class EquityIndexOptionSymbology:
```

REPLACE:

```python
            month += 1
            if month > 12:
                month, year = 1, year + 1
        return codes

    def settlement_contract(self, root: str, expiry: datetime, calendar) -> str:
        """The GC futures contract an option chain exercises into.

        The first contract in ``calendar.contract_months`` whose own OG chain
        terminates ON OR AFTER this option's expiry. COMEX lists gold options
        on the serial months too and no GCU6 or GCX6 exists to spell, so the
        root's own letter cannot be read (D-A1.1).

        Inclusive because a monthly settles into its own month: OGQ6
        terminates 2026-07-28 and exercises into GCQ6 (D-A1.3). Measured
        against ``calculate_option_expiry`` and never ``calculate_expiry``,
        which is a roll-style date, falls after the option termination, and is
        not the exchange last trading day.
        """
        target = expiry.date()
        year, month = target.year, target.month
        for _ in range(24):
            if month in calendar.contract_months:
                code = NUM_TO_MONTH_CODE[month]
                if calendar.calculate_option_expiry(code, year) >= target:
                    return calendar.get_contract(code, year).symbol
            month += 1
            if month > 12:
                month, year = 1, year + 1
        raise ValueError(f"no settlement contract for {root} expiring {target}")


class EquityIndexOptionSymbology:
```

**S2b.** Import it and hold one instance, in
`src/booksmart/options/feeds/nats_options_feed.py`. FIND:

```python
from ...products.gc import GC
```

REPLACE:

```python
from ...products.base import GCOptionSymbology
from ...products.gc import GC
```

FIND:

```python
_DISCOVERY_TIMEOUT_SECONDS = 150.0

# Oldest persisted chain still worth serving. Not about expiry, which
```

REPLACE:

```python
_DISCOVERY_TIMEOUT_SECONDS = 150.0

# Only the GC calendar implements calculate_option_expiry; this fallback
# exists for a bare NatsOptionsFeed() in tests, which has no symbology.
_GC_SYMBOLOGY = GCOptionSymbology()

# Oldest persisted chain still worth serving. Not about expiry, which
```

**S2c.** Collapse `_underlying_for_root`. FIND the whole of `:260-291`, from the `def` line through
`return self._calendar.get_front_month(expiry.date()).symbol`:

```python
    def _underlying_for_root(self, root: str, expiry: datetime) -> str:
        """Return the GC futures contract a chain settles into.

        Monthly OG roots (4 chars) embed their settlement contract month, so
        ``OGQ6`` exercises into ``GCQ6``. The front-month calendar must NOT be
        used here: ``get_front_month(2026-07-28)`` is GCV6, because the calendar
        liquidity-rolls off GCQ6 on 2026-06-30, which would point the live
        monthly subscription at a contract its chain never settles into.

        Weekly roots (5 chars, e.g. ``G1RM6``) settle into the underlying of the
        first monthly OG expiry on/after their own expiry (CME listing rule),
        anchored to the real expiries discovery seeded into ``_expiry_by_root``
        (probe-pinned 2026-06-04: GCQ6 streamed every weekly family). The
        front-month calendar is only a fallback: its early roll would mis-anchor
        a weekly in the back half of a monthly window (a July-2 weekly is GCQ6).
        """
        fn = getattr(self._symbology, "settlement_contract", None)
        if fn is not None:
            # Equity-index path (B1b): monthlies settle into the first quarterly
            # future expiring ON/after the option, weeklies strictly AFTER. Never
            # read the discovery payload's ``underlying``; it is informational.
            return fn(root, expiry, self._calendar)
        if len(root) == 4:
            return "GC" + root[2:]
        monthly_after = [
            (exp, monthly_root)
            for monthly_root, exp in self._expiry_by_root.items()
            if len(monthly_root) == 4 and exp.date() >= expiry.date()
        ]
        if monthly_after:
            return "GC" + min(monthly_after)[1][2:]
        return self._calendar.get_front_month(expiry.date()).symbol
```

REPLACE:

```python
    def _underlying_for_root(self, root: str, expiry: datetime) -> str:
        """Return the futures contract an option chain settles into.

        Delegated to the product symbology, which reads the listing CALENDAR:
        the only payload value that reaches it is the expiring instrument's
        own expiration, so which OTHER monthlies came back no longer moves any
        anchor (D-A1.1). A feed built with no symbology falls back to the GC
        rule, which is the only calendar implementing it.
        """
        symbology = self._symbology if self._symbology is not None else _GC_SYMBOLOGY
        return symbology.settlement_contract(root, expiry, self._calendar)
```

**S2d.** Five stale docstrings, none of them optional, because each now describes a rule that is
gone. This is the whole of the CONTRACT's "one rename and five docstrings" allowance. The first
four are in `tests/options/test_rithmic_feed.py` and the fifth is in
`src/booksmart/products/base.py`; **no `assert` line is edited in this step**, and the two
assertions A1 does edit are S2e and S2f below. In `tests/options/test_rithmic_feed.py`, FIND:

```python
    def test_underlying_for_root_weekly_falls_back_to_front_month(self):
        """With no discovered monthlies, the calendar front month is used."""
```

REPLACE:

```python
    def test_underlying_for_root_weekly_with_no_discovered_monthlies(self):
        """Discovery is not consulted at all, so an empty map changes nothing."""
```

FIND:

```python
        """Weekly G1RM6 (expiry 2026-06-04) settles into GCQ6 (probe-pinned).

        Anchored to the first discovered monthly expiry on/after the weekly's
        own expiry (OGQ6, 2026-07-28).
        """
```

REPLACE:

```python
        """Weekly G1RM6 (expiry 2026-06-04) settles into GCQ6 (probe-pinned).

        ``calculate_option_expiry('M', 2026)`` is before this weekly's expiry
        and ``calculate_option_expiry('Q', 2026)`` is on or after it, so GCQ6
        is the anchor. The seeded map is now inert here.
        """
```

FIND:

```python
        """A July-2 weekly still anchors to OGQ6 (expiry July 28) -> GCQ6.

        The front-month calendar would answer GCV6 here (it liquidity-rolls
        off GCQ6 on 2026-06-30) — the monthly-expiry anchor is what keeps
        late-window weeklies on the contract they actually settle into.
        """
```

REPLACE:

```python
        """A July-2 weekly still anchors to GCQ6.

        ``get_front_month`` would answer GCV6 here, because it rolls on first
        notice (2026-06-30) while the OGQ6 chain runs to 2026-07-28. This is
        the case that separates the calendar walk from the front month.
        """
```

**The fourth, added by review finding F8.** Its docstring says "date-independent", which stops
being true the moment the anchor is computed from the expiry, and it also asserts a rule about the
front-month calendar that D-A1.2 now records instead. FIND:

```python
        """A 4-char monthly root maps to its embedded settlement contract.

        OGQ6 exercises into GCQ6 — date-independent. The real OGQ6 expiry
        (2026-07-28) sits past GCQ6's 2026-06-30 first notice, so the
        front-month calendar would wrongly answer GCV6; this is the regression
        guard for the live monthly subscription (Phase-2 verified on GCQ6).
        """
```

REPLACE:

```python
        """A monthly root settles into the contract its own chain terminates in.

        OGQ6 exercises into GCQ6. Not date-independent any more: the anchor is
        computed from the expiry, and both dates below are on or before OGQ6's
        2026-07-28 termination, so both land on GCQ6. The second is the
        inclusive boundary and it is what kills the strict-comparator mutant.
        """
```

⚠️ **The assertion body under that docstring is NOT edited.** It already iterates 2026-06-04 and
2026-07-28 and asserts `GCQ6` for both, which is correct under the decided rule.

**The fifth, added by review finding G4, and it is the only one outside the test file.** Both halves
of the last sentence of `EquityIndexOptionSymbology.settlement_contract`'s docstring stop being true
in this step: S2c deletes the `getattr` hook that discovered it, and S2a abolishes the OG embed
logic it contrasts itself with. Same class of defect as F8, in the same package, and the CONTRACT
anti-goal was widened to "no **behaviour** change to `EquityIndexOptionSymbology`" so this is
allowed. In `src/booksmart/products/base.py`, FIND:

```python
        (OPERATOR-TODO §B). Discovered via ``getattr`` by
        ``NatsOptionsFeed._underlying_for_root``; GC keeps its OG embed logic.
        """
```

REPLACE:

```python
        (OPERATOR-TODO §B). Called directly by
        ``NatsOptionsFeed._underlying_for_root``, which since D-A1.1 requires
        every symbology to implement it; GC has its own calendar rule.
        """
```

⚠️ **One neighbouring comment is NOT this plan's to fix.** `base.py:566-568` says both symbologies
expose ".parse (the only method the tap consumes)", which is already false at HEAD, because
`_underlying_for_root` reaches `settlement_contract` through `getattr` today and
`EquityIndexOptionSymbology` has had that method since `:443`. Pre-existing, so AGENTS.md §3
applies: it is mentioned here and it is not touched.

**S2e.** Repair `test_subscribe_options_underlying_command_shape`, which S2a to S2c break. Review
finding G1, and it is the reason this step exists: at HEAD the test hardcodes `expected_underlying =
"GCQ6"` for an expiry the fixture computes as **today + 54 days**, so the constant was only ever
right by accident of the date the file was written. Under the calendar rule the published underlying
is a function of today, and the reviewer measured the break: `1 failed, 83 passed`,
`AssertionError: assert 'GCZ6' == 'GCQ6'`.

⚠️ **No literal contract can be written here, and that is not a style preference.** The expiry is
`date.today() + 54 days` because `_filter_discovered_options` drops anything with `dte < 0` or
`dte > max_dte` (`nats_options_feed.py:1016-1085`), so a fixed past expiry makes the instrument
vanish and `assert len(sub_cmds) == 1` fails instead. Pinning the value would need the test to
recompute it through `settlement_contract`, which is the implementation asserting on itself. So the
assertion moves to the **property the defect violates**: the published month is one COMEX lists a
gold future for. `GCU6` and `GCX6` fail it and every correct answer passes it, on any date.

In `tests/options/test_rithmic_feed.py`, FIND:

```python
        # Monthly root OGQ6 subscribes under its settlement contract,
        # regardless of the expiry date.
        expected_underlying = "GCQ6"
        fake = self._FakeNats(expiration=exp)
        feed = self._make_feed(fake)

        await feed._do_subscribe_chain("GC", spot=2650.0)

        sub_cmds = [
            p for s, p in fake.published if p.get("action") == "subscribe_options_underlying"
        ]
        assert len(sub_cmds) == 1
        cmd = sub_cmds[0]
        assert cmd["underlying"] == expected_underlying
        assert cmd["exchange"] == "COMEX"
```

REPLACE:

```python
        # The underlying is computed from the expiry (D-A1.1) and this expiry
        # is relative to today, so no literal contract can be named here.
        fake = self._FakeNats(expiration=exp)
        feed = self._make_feed(fake)

        await feed._do_subscribe_chain("GC", spot=2650.0)

        sub_cmds = [
            p for s, p in fake.published if p.get("action") == "subscribe_options_underlying"
        ]
        assert len(sub_cmds) == 1
        cmd = sub_cmds[0]
        assert cmd["underlying"][:2] == "GC" and cmd["underlying"][2] in "GJMQVZ", (
            f"published underlying {cmd['underlying']!r} names a month COMEX "
            f"lists no gold future for, for an option expiring {exp}"
        )
        assert cmd["exchange"] == "COMEX"
```

**S2f.** Repair `test_gc_underlying_for_root_unchanged`, which S2a to S2c also break. Review finding
G8. It lives in `tests/options/test_uoa_tap_wiring.py`, a file no check in this plan ran until this
revision, which is why the round-1 review did not see it. Measured by the reviewer: `20 passed` at
HEAD, `1 failed, 19 passed` at the end state, `AssertionError: assert 'GCV6' == 'GCQ6'`.

The broken assertion is the FIRST one: `OGQ6` at **2026-08-25**, which is a month after the OGQ6
chain terminates (2026-07-28), so under the calendar rule that option belongs to `GCV6` and the
expected `GCQ6` is simply wrong. Moving the date to the termination day keeps the test's subject and
makes it the **inclusive boundary** case, which is the one D-A1.3 turns on. The second assertion
(`G1RM6` at 2026-07-02 with `OGQ6` seeded) already returns `GCQ6` under the decided rule and is not
touched, so the test's name stays honest. FIND:

```python
def test_gc_underlying_for_root_unchanged():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    # Monthly OG embed slice.
    assert (
        feed._underlying_for_root("OGQ6", datetime(2026, 8, 25, 17, 30, tzinfo=timezone.utc))
        == "GCQ6"
    )
    # Weekly anchored to the discovery-seeded monthly expiry.
```

REPLACE:

```python
def test_gc_underlying_for_root_unchanged():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    # A monthly OG option expiring on its own chain's termination date anchors
    # to that chain's own month: the comparator is inclusive (D-A1.3).
    assert (
        feed._underlying_for_root("OGQ6", datetime(2026, 7, 28, 17, 30, tzinfo=timezone.utc))
        == "GCQ6"
    )
    # The map below is seeded and inert: the anchor reads the calendar only.
```

⚠️ **S2e and S2f edit an `assert` line and a comment, which the CONTRACT's anti-goals allowed for
exactly one site before this revision.** Both anti-goals were widened while the block is unfrozen,
and the widening is listed in "Review round 2, disposition". This is not a licence to edit any other
assertion: the whole of the allowance is these two tests, and the six assertions at
`tests/options/test_rithmic_feed.py:560-620` are still untouched, which is what the resilience check
reads.

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py tests/options/test_uoa_tap_wiring.py -q
```

**Expected: all pass, 0 failed.** The second file is in this run because S2f edits it, and it stays
in the CONTRACT selection for every later step. Then
`python -m ruff check --no-cache src tests`, expected `All checks passed!`.

**Mutations this step's tests must kill** - apply, confirm the named test fails, revert. Every row
was simulated over the real calendar before this plan shipped, by command B in Premises A1, so the
"why it is not equivalent" column is measured rather than argued. The seam each one is aimed at is
the value `_underlying_for_root` returns, which is what goes onto `rithmic.command`, not the line
the test names.

| mutation in `settlement_contract` | test that must fail | why it is not equivalent |
|---|---|---|
| `>= target` to `> target` | `..._serial_monthly_anchors_to_a_cycle_month`, the `OGQ6` @ 2026-07-28 case, and independently `..._monthly_uses_settlement_contract` | command B: `KILLED_BY=['N1', 'N6']`. An option terminating ON a cycle month's OG termination moves to the NEXT cycle contract, so `OGQ6` answers `GCV6` and `OGV6` answers `GCZ6`. Two on-the-day cases, both in the suite |
| `calendar.calculate_option_expiry(code, year)` to `calendar.calculate_expiry(code, year)` | `..._weekly_ignores_the_discovered_monthlies`, the 2026-09-25 case | command B: `KILLED_BY=['N5']`. `calculate_expiry("V", 2026)` is 2026-09-28, two business days after the OG termination (command D), so a weekly expiring 2026-09-25 falls inside GCV6's futures window and answers `GCV6` instead of `GCZ6`. This is the mutant that pins the input-source change, which is the whole of the fix (F4) |
| delete the `if month in calendar.contract_months:` guard | `..._serial_monthly_anchors_to_a_cycle_month`, the `OGU6` @ 2026-08-25 case | without the guard the walk stops on September, a month GC does not deliver, and `get_contract` either raises or spells `GCU6`. Either way the test's expected `GCV6` is not what comes back |
| `_underlying_for_root` body to `self._calendar.get_front_month(expiry.date()).symbol` | `..._weekly_back_half_of_monthly_window` (@ 2026-07-02) | command B: `KILLED_BY=['N1', 'N2', 'N6']`. `get_front_month` rolls at first notice, so a 2026-07-02 weekly answers `GCV6` against the expected `GCQ6` |

⚠️ **Two mutants from revision 1 are REMOVED, and the reason is worth reading before adding either
back.**

- **`year, month = target.year, target.month + 1` (start the walk one month late) is an EQUIVALENT
  MUTANT under the decided rule and must not be used.** Command B measures
  `start at month + 1 KILLED_BY=NOTHING (EQUIVALENT)`. The mechanism:
  `calculate_option_expiry(M)` always lands in the month BEFORE M
  (`core/contract_calendar.py:577`), so for a GC option the walk's first iteration can never be
  the answer and skipping it changes nothing. Revision 1 listed it as killed by
  `..._monthly_uses_settlement_contract`, which was true only of the futures-LTD rule it was
  written against (F6). An equivalent mutant is a prompt, not a pass: it was re-derived here and
  replaced by the `calculate_option_expiry` to `calculate_expiry` row above, which is killable and
  aims at the same property.
- **The `first_notice_date` mutant is dropped** because the `get_front_month` row already covers
  first-notice behaviour at the same seam, and it does so with a measured kill list.

⚠️ **`..._weekly_past_monthly_boundary` (@ 2026-08-07) is NOT the test to name for the
`get_front_month` mutant.** Command B shows that mutant SURVIVES it: the 2026-08-07 case answers
`GCV6` under both the rule and the mutant. Revision 1 named exactly that test and nothing else,
which is review finding F7, so the row above names `..._weekly_back_half_of_monthly_window`
instead. If a mutation pass reports that row's mutant as surviving, the mutant was applied to the
wrong site, not the test.

---

### S3 - A1.3 red: a missing monthly root must not report healthy

One edit, in `tests/options/test_rithmic_feed.py`, inside `TestOptionsCommandPayloads`. FIND:

```python
    @pytest.mark.asyncio
    async def test_disconnect_sends_unsubscribe_options_underlying(self):
```

REPLACE:

```python
    @pytest.mark.asyncio
    async def test_status_degrades_when_a_requested_root_returned_nothing(self):
        """A chain missing a root the bridge was asked for reports degraded.

        Measured 2026-09-18 on the live GC feed: one requested root timed out
        inside the bridge, discovery answered with the others, and every check
        in the status ladder still passed because quotes for the roots that DID
        come back kept arriving. The hole is invisible by construction, since
        the missing symbols are absent rather than wrong (D-A1.4).
        """
        exp = (datetime.now(timezone.utc).date() + timedelta(days=54)).strftime("%Y%m%d")
        fake = self._FakeNats(expiration=exp, symbol="OGQ6 C2650")
        feed = self._make_feed(fake)
        feed._subscribe_requested_underlying = "GC"
        feed._candidate_option_contracts = lambda: ["OGQ6", "OGV6"]

        await feed._do_subscribe_chain("GC", spot=2650.0)
        feed._quotes["OGQ6 C2650"] = MagicMock()
        feed._awaiting_first_quote = False

        ok, reason = feed.current_options_status()
        assert ok is False, (
            f"status reported healthy with reason={reason!r} while discovery "
            f"returned no OGV6 listing at all"
        )
        assert "OGV6" in reason, (
            f"degraded reason {reason!r} does not name the missing root, so the "
            f"monitoring line cannot say which part of the chain is dark"
        )

    @pytest.mark.asyncio
    async def test_trade_only_tap_never_reports_missing_roots(self):
        """A UOA tap is exempt: its payload never carries a monthly root.

        Measured 2026-09-18 on the persisted ES and NQ chains: every requested
        monthly root is absent from both, 0 of 2,160 and 0 of 826 instruments,
        so an unscoped check reports both products degraded on every discovery
        cycle forever. The tap has no chain-completeness contract because
        nothing consumes its snapshots (D-A1.10, D236).
        """
        from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

        exp = (datetime.now(timezone.utc).date() + timedelta(days=54)).strftime("%Y%m%d")
        fake = self._FakeNats(expiration=exp, symbol="OGQ6 C2650")
        feed = NatsOptionsFeed(shared_nats_client=fake, trade_only=True)
        feed._connected = True
        feed._subscribe_requested_underlying = "GC"
        feed._candidate_option_contracts = lambda: ["OGQ6", "OGV6"]

        await feed._do_subscribe_chain("GC", spot=2650.0)
        feed._quotes["OGQ6 C2650"] = MagicMock()
        feed._awaiting_first_quote = False

        ok, reason = feed.current_options_status()
        assert ok is True, (
            f"trade-only tap reported degraded with reason={reason!r}; the ES "
            f"and NQ taps never receive a monthly-rooted instrument, so this "
            f"fires on every discovery cycle and reports nothing"
        )
        assert feed._missing_roots == [], (
            f"trade-only tap computed _missing_roots={feed._missing_roots!r}; "
            f"the field must stay empty on a tap so no warning is logged either"
        )

    @pytest.mark.asyncio
    async def test_disconnect_sends_unsubscribe_options_underlying(self):
```

⚠️ **The second test needs `_missing_roots` to exist, so it fails at S3 with `AttributeError`
rather than on its assertion.** That is expected and it is still a legitimate red: the attribute is
created in S4a. Run the two selectors below and read both outcomes.

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py -q -k "status_degrades_when_a_requested_root or trade_only_tap_never_reports"
```

**Expected: `2 failed`.**

| test | how it fails at S3 |
|---|---|
| `..._status_degrades_when_a_requested_root_returned_nothing` | first assertion: `status reported healthy with reason='' while discovery returned no OGV6 listing at all` |
| `..._trade_only_tap_never_reports_missing_roots` | first assertion passes (nothing degrades a tap today, so `ok` is already True); second assertion raises `AttributeError: 'NatsOptionsFeed' object has no attribute '_missing_roots'` |

That `(True, "")` on the first test was measured on this tree today with exactly this setup; it is
the defect.

Two things in the setup are load-bearing rather than cosmetic:

- **The `_candidate_option_contracts` stub.** A feed built with no symbology takes the
  futures-chain fallback, which today returns `['OGZ6', 'OGG7']`, and the test needs a requested
  set it controls.
- **The relative `exp`.** Review open question Q4: a literal `"20261027"` is 39 days out today and
  inside the 75-day `max_days_to_expiry` cap, but the fixture would start being filtered out of
  discovery some time in 2026-11 and the test would then fail for a calendar reason with nothing in
  its message saying so. `+54 days` keeps it inside the cap on any run date, which is the same
  reasoning D-A1.2 applies to S1c's payload assertion.

---

### S4 - A1.4 green: report the partial chain

Two edits, both in `src/booksmart/options/feeds/nats_options_feed.py`.

**S4a.** Initialise the field next to the other discovery counters. FIND:

```python
        self._last_discovered_count: int | None = None
        self._last_matched_count: int | None = None
        self._awaiting_first_quote = False
```

REPLACE:

```python
        self._last_discovered_count: int | None = None
        self._last_matched_count: int | None = None
        # Requested monthly roots the bridge answered for with nothing. Empty on
        # a trade-only tap, which has no chain-completeness contract (D-A1.10).
        self._missing_roots: list[str] = []
        self._awaiting_first_quote = False
```

⚠️ **Revision 1 gave the FIND as the bare fragment `self._last_matched_count`, told the implementer
to "read the surrounding line", and offered no REPLACE. That fragment matches four sites in this
file and the instruction was conditional, which is review finding F9.** The three-line block above
matches exactly once (see "FIND-block uniqueness" below), and it is an exact replacement with
nothing to decide.

**S4b.** Compute it on every discovery. FIND:

```python
            discovered = await self._discover_listed_options(contract, exchange, spot)
            self._last_discovered_count = len(discovered)
            if not discovered:
```

REPLACE:

```python
            discovered = await self._discover_listed_options(contract, exchange, spot)
            self._last_discovered_count = len(discovered)
            if not self._trade_only:
                requested = self._candidate_option_contracts()
                returned = {
                    self._root_of(str(item.get("symbol", ""))) for item in discovered
                }
                self._missing_roots = [r for r in requested if r not in returned]
                if self._missing_roots and discovered:
                    # A root the bridge never answered for leaves a partial chain
                    # whose symbols are absent rather than wrong, so no
                    # downstream check can notice it (D-A1.4).
                    logger.warning(
                        "Options discovery returned no listings for %s: asked %s, got %s",
                        ", ".join(self._missing_roots),
                        ", ".join(requested),
                        ", ".join(sorted(returned)),
                    )
            if not discovered:
```

Three things about this block are deliberate.

- **Computed before the `if not discovered:` early return**, so every path that reaches discovery
  writes the field and there is no way to read a stale value from an earlier cycle.
- **`and discovered`** keeps the fully-empty case on its existing dedicated warning rather than
  doubling up.
- **`if not self._trade_only:`** is the Q3 scope (D-A1.10). Without it the ES and NQ UOA taps
  compute a permanently non-empty set - measured `['ESU6','ESV6']` and `['NQU6','NQV6']`, every
  requested root, on the only payloads either tap has persisted - so the warning would repeat on
  every re-discovery and the status branch would report both products degraded forever. `discovered`
  here is the RAW instrument list from `_discover_listed_options`, which returns `list[dict]`
  (`nats_options_feed.py:1215-1220`), so `item.get("symbol", "")` is correct; it is not the filtered
  `list[str]` that `_filter_discovered_options` returns.

**S4c.** The status branch, last in the ladder. FIND:

```python
        if self._cached_chain_age_days is not None:
            return False, (
                f"Serving cached options chain, {self._cached_chain_age_days:.1f} days old"
            )

        return True, ""
```

REPLACE:

```python
        if self._cached_chain_age_days is not None:
            return False, (
                f"Serving cached options chain, {self._cached_chain_age_days:.1f} days old"
            )

        # Quotes are arriving, so every check above passes, but a monthly root
        # the bridge never answered for means the chain has a hole nothing else
        # can see: its symbols are absent, not wrong (D-A1.4).
        if self._missing_roots:
            return False, (
                f"Options chain incomplete: no listings for {', '.join(self._missing_roots)}"
            )

        return True, ""
```

**The `trade_only` scope is in S4b and NOT repeated here, deliberately.** There is no
`and not self._trade_only` on this branch. On a tap the field is never written, so it holds its
constructor value `[]` and the branch is inert by construction; adding a second guard would be a
second place for the two to disagree. The consequence to be aware of while reading S4's mutation
table: a mutant that deletes `if not self._trade_only:` in S4b is caught HERE, at the status seam,
because that is the only place the field is observable.

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py -q
```

**Expected: all pass, 0 failed.** Then `python -m ruff check --no-cache src tests`.

**Mutations to apply, confirm, revert.** The seam is the `(ok, reason)` tuple
`current_options_status` returns, which is what `_publish_status` sends to monitoring and the
WebSocket, not the field itself.

| mutation | test that must fail | why it is not equivalent |
|---|---|---|
| `self._missing_roots = [r for r in requested if r not in returned]` to `self._missing_roots = []` | `test_status_degrades_when_a_requested_root_returned_nothing`, first assertion | with the list empty the new status branch never fires, so the feed reports `(True, "")` on a chain that is missing `OGV6`, which is exactly today's defect |
| delete the new `if self._missing_roots:` branch in `current_options_status` | same, first assertion | the field is still computed and still correct, but nothing reads it, so the degradation is invisible at the seam. This is the mutant that proves the test asserts through the status ladder rather than on the field |
| drop `{', '.join(self._missing_roots)}` from the reason string | same, second assertion | `ok` is still False, so the first assertion survives; only the second one sees it. That split is the point: a degraded status that does not name the dark root leaves the monitoring line unactionable |
| `if r not in returned` to `if r in returned` | same, **second** assertion | the list becomes `["OGQ6"]`, which is non-empty, so `ok` is still False and the FIRST assertion survives. The second fails on `"OGV6" not in reason`. Revision 1 named the first assertion here with a conditional escape hatch; the correct answer is the second and it is not conditional |
| delete `if not self._trade_only:` (and de-indent the block) | `test_trade_only_tap_never_reports_missing_roots`, first assertion | the tap then computes `['OGQ6','OGV6']` minus what came back, reports degraded, and the ES and NQ products go permanently red (D-A1.10). Nothing else in the suite sees this, because every other test in the file builds a non-tap feed |

---

### S5 - A2.1 red: the `all` bucket must carry `oi_shift`

One edit, in `tests/options/test_gex_buckets.py`.

**S5a.** Imports. FIND:

```python
from __future__ import annotations

from datetime import datetime, timezone

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
```

REPLACE:

```python
from __future__ import annotations

import json
from datetime import datetime, timezone

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
from booksmart.websocket.serializers import serialize_options_ladder
```

**S5b.** The two tests, appended at the end of the file. FIND the file's last assertion:

```python
    assert buckets["all"]["snapshot"] is precomputed
```

REPLACE:

```python
    assert buckets["all"]["snapshot"] is precomputed


_OI_SHIFT = (
    {"G1RM6 C3300": ("C", 520), "G1RM6 P3200": ("P", 480)},
    {"G1RM6 C3300": ("C", 500), "G1RM6 P3200": ("P", 500)},
)


def test_all_bucket_hedging_carries_the_composite_oi_shift():
    """The `all` view on the wire carries the composite's own oi_shift term.

    `all` admits every quote, so it IS the chain the composite describes, and
    the composite is what public.hedging_pressure stores. Recomputing it here
    without the OI pair made the two disagree on score and sometimes on
    direction while claiming to describe one book (D-A2.1).
    """
    engine = _engine()
    chain = _mixed_chain()
    snapshot = engine._calculate_from_chain(chain, now=NOW)
    composite = engine._compute_hedging_pressure(snapshot, _OI_SHIFT)

    # Positive control: the fixture really does move the term, so the
    # comparison below cannot pass by both sides being 0.0.
    assert composite["oi_shift_score"] == 0.3799
    assert composite["score"] == 0.182

    buckets = engine._compute_buckets(
        chain, NOW, all_snapshot=snapshot, all_hedging=composite
    )
    composite["buckets"] = buckets

    payload = serialize_options_ladder(
        hedging=composite, snapshot=snapshot, symbol="GC", timestamp=NOW
    )
    wire = payload["buckets"]["all"]["hedging"]
    assert wire["components"]["oi_shift_score"] == composite["oi_shift_score"], (
        f"OPTIONS_LADDER bucket 'all' publishes oi_shift_score="
        f"{wire['components'].get('oi_shift_score')!r} while the composite "
        f"persisted to public.hedging_pressure carries "
        f"{composite['oi_shift_score']!r}"
    )
    assert wire["score"] == composite["score"], (
        f"OPTIONS_LADDER bucket 'all' publishes score={wire['score']!r} while "
        f"the composite carries {composite['score']!r}"
    )

    persisted = engine._build_snapshot_data("rithmic", snapshot, buckets, NOW, "live")
    try:
        json.dumps(persisted["bucket_metrics"], default=str)
    except ValueError as exc:
        raise AssertionError(
            f"bucket_metrics will not serialize, so the snapshot row cannot "
            f"persist: {exc}. The `all` bucket must hold a COPY of the "
            f"composite, because the pipeline then sets composite['buckets']"
        ) from exc


def test_pipeline_hands_the_composite_to_the_all_bucket():
    """The PIPELINE supplies it, not just the helper given the argument.

    The test above pins `_compute_buckets` once it is handed `all_hedging`;
    this one runs the real `_run_pipeline_blocking` and asserts on the same
    two seams, so deleting the keyword at the call site is caught (D-A2.1).
    """
    engine = _engine()
    chain = _mixed_chain()
    snapshot, hedging, _ms, _brk, _deltas, snapshot_data, _quotes = (
        engine._run_pipeline_blocking(chain, NOW, oi_shift=_OI_SHIFT)
    )

    assert hedging["oi_shift_score"] == 0.3799

    payload = serialize_options_ladder(
        hedging=hedging, snapshot=snapshot, symbol="GC", timestamp=NOW
    )
    wire = payload["buckets"]["all"]["hedging"]
    assert wire["components"]["oi_shift_score"] == hedging["oi_shift_score"], (
        f"OPTIONS_LADDER bucket 'all' publishes oi_shift_score="
        f"{wire['components'].get('oi_shift_score')!r} while the composite the "
        f"pipeline persists carries {hedging['oi_shift_score']!r}"
    )
    persisted = snapshot_data["bucket_metrics"]["all"]["hedging"]
    assert persisted["oi_shift_score"] == hedging["oi_shift_score"], (
        f"bucket_metrics 'all' persists oi_shift_score="
        f"{persisted.get('oi_shift_score')!r} while the composite row carries "
        f"{hedging['oi_shift_score']!r}"
    )
```

⚠️ **The second test is review finding G9, and it is the one that makes A2 a behaviour contract
rather than a signature contract.** The first test calls `_compute_buckets` itself and passes
`all_hedging=` by hand, so it pins what the helper does when it is HANDED the argument; it says
nothing about whether production hands it over. Revision 2 covered that with a `grep -c` on the call
site, which is a count of a line rather than a test, and a count cannot fail in CI. This one runs
the real `_run_pipeline_blocking`, which is what the live path calls, and reads the two seams the
user actually observes: the serialized `OPTIONS_LADDER` payload and the `bucket_metrics` dict that
goes into the snapshot row.

⚠️ **Note the persisted path: `snapshot_data["bucket_metrics"]["all"]["hedging"]`, not
`snapshot_data["bucket_metrics"]["all"]`.** `_build_snapshot_data` sets `"bucket_metrics": buckets`
(`engine.py:353`), so `bucket_metrics` IS the buckets dict and each entry still carries its
`snapshot` / `hedging` / `quote_count` shape. Getting this wrong gives a `KeyError` rather than a
useful failure.

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_gex_buckets.py -q
```

**Expected: `2 failed, 12 passed`.** Measured at this exact state on 2026-09-18, in a scratch copy
built from HEAD with S1 to S5 applied and nothing after them:

```
2 failed, 12 passed in 4.59s
FAILED tests/options/test_gex_buckets.py::test_all_bucket_hedging_carries_the_composite_oi_shift
FAILED tests/options/test_gex_buckets.py::test_pipeline_hands_the_composite_to_the_all_bucket
```

**The two failures are DIFFERENT and both are checked, because they pin different things:**

- `..._carries_the_composite_oi_shift` dies on
  `TypeError: OptionsEngine._compute_buckets() got an unexpected keyword argument 'all_hedging'`.
  That is a legitimate red: the parameter is part of the behaviour being pinned. If you prefer the
  red to be an assertion rather than a signature error, the plan does NOT ask for it - do not add
  the parameter in this commit.
- `..._hands_the_composite_to_the_all_bucket` dies on
  `AssertionError: OPTIONS_LADDER bucket 'all' publishes oi_shift_score=0.0 while the composite the
  pipeline persists carries 0.3799`. **No `TypeError`**, because at this state the pipeline does not
  pass `all_hedging` either, so nothing reaches the signature that lacks it. The round-2 review said
  this test "fails with the same `TypeError`"; measured, it does not, and the distinction matters:
  this is the assertion that later kills the call-site mutant, and a `TypeError` here would have
  meant it was pinning the signature twice.

The two literals are measured on this tree: `_oi_shift_score(_OI_SHIFT)` is `0.3799` and the
composite's `score` is `0.182`, against `0.0` and `0.125` for the bare recomputation.

---

### S6 - A2.2 green: reuse the composite

One file, `src/booksmart/options/engine.py`, three edits.

**S6a.** The signature. FIND:

```python
        pre_enriched: bool = False,
        all_snapshot: dict | None = None,
    ) -> dict:
```

REPLACE:

```python
        pre_enriched: bool = False,
        all_snapshot: dict | None = None,
        all_hedging: dict | None = None,
    ) -> dict:
```

**S6b.** The docstring. FIND:

```python
            all_snapshot: the caller's own full-chain result. The ``all``
                predicate admits every quote, so with pre-enriched quotes that
                view IS the top-level pass and passing it in skips a second
                zero-gamma profile. Its ``hedging`` is still computed here and
                still WITHOUT ``oi_shift``. Omit it and the original five run.
        """
```

REPLACE:

```python
            all_snapshot: the caller's own full-chain result. The ``all``
                predicate admits every quote, so with pre-enriched quotes that
                view IS the top-level pass and passing it in skips a second
                zero-gamma profile. Omit it and the original five run.
            all_hedging: the caller's composite, shallow-copied onto the
                ``all`` view so it carries the same ``oi_shift`` (D-A2.1). The
                copy matters: the caller then sets ``["buckets"]`` on the
                original, which would otherwise make this a cycle.
        """
```

**S6c.** The bucket assembly. FIND:

```python
            buckets[name] = {
                "snapshot": snapshot,
                "hedging": self._compute_hedging_pressure(snapshot),
                "quote_count": len(subset),
            }
```

REPLACE:

```python
            if name == "all" and all_hedging is not None:
                hedging = dict(all_hedging)
            else:
                hedging = self._compute_hedging_pressure(snapshot)
            buckets[name] = {
                "snapshot": snapshot,
                "hedging": hedging,
                "quote_count": len(subset),
            }
```

**S6d.** The call site. FIND:

```python
        buckets = self._compute_buckets(
            self._enriched_chain(chain, persist_quotes),
            now,
            pre_enriched=True,
            all_snapshot=snapshot,
        )
```

REPLACE:

```python
        buckets = self._compute_buckets(
            self._enriched_chain(chain, persist_quotes),
            now,
            pre_enriched=True,
            all_snapshot=snapshot,
            all_hedging=hedging,
        )
```

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/options/test_gex_buckets.py tests/options/test_zero_gamma_status.py tests/options/test_zero_gamma_profile.py tests/options/test_dealer_flow_engine.py -q
```

**Expected: all pass, 0 failed.** Those three extra files are every other caller of
`_compute_buckets`; all of them omit the new keyword, so the original five-bucket path must be
byte-identical for them. Then `python -m ruff check --no-cache src tests`.

**Mutations to apply, confirm, revert.** The seam is the `OPTIONS_LADDER` payload that
`serialize_options_ladder` builds and the `bucket_metrics` blob that gets persisted, which is what
the trader reads on the page and what the row holds. Both are asserted in the red test.

| mutation | test that must fail | why it is not equivalent |
|---|---|---|
| `dict(all_hedging)` to `all_hedging` | `test_all_bucket_hedging_carries_the_composite_oi_shift`, the `json.dumps` arm, on `Circular reference detected` | the pipeline sets `composite["buckets"] = buckets` after this call, so sharing the object makes `buckets["all"]["hedging"]["buckets"]` point back at `buckets`. The wire payload is unaffected and both value assertions still pass; only the persistence arm sees it. The copy is the whole reason that arm exists |
| `if name == "all" and all_hedging is not None:` to `if False:` | same test, the `oi_shift_score` assertion | the `all` bucket falls back to recomputing from the snapshot with no OI pair, so it publishes `oi_shift_score` 0.0 against the composite's 0.3799 and `score` 0.125 against 0.182 on this fixture. That divergence is A2 itself, measured in production |
| delete `all_hedging=hedging,` from the `_compute_buckets` call in `_run_pipeline_blocking` (S6d) | `test_pipeline_hands_the_composite_to_the_all_bucket`, the `oi_shift_score` assertion | measured at the end state on 2026-09-18: `1 failed, 13 passed in 3.90s`, `AssertionError: OPTIONS_LADDER bucket 'all' publishes oi_shift_score=0.0 while the composite the pipeline persists carries 0.3799`. The helper test above SURVIVES it, because it passes the keyword itself, which is exactly why this row needs its own test |

⚠️ **That third row replaces revision 2's `grep -c` on the call site, and the replacement is review
finding G9.** Revision 2 argued no unit mutant could kill S6d, on the ground that
`_compute_hedging_pressure(snapshot)` and the composite agree whenever the OI pair is empty and that
the only pipeline harness available (`engine.run()` over `MockRithmicFeed`,
`tests/options/test_gex_integration.py:446-487`) runs one cycle with no prior OI snapshot. The first
half is true and the conclusion does not follow: `_run_pipeline_blocking` takes `oi_shift` as an
argument, so a test can supply the same non-empty pair the helper test uses and never touch
`engine.run()` at all. That is what the new test does, and it is measured above. **No mock, no call
assertion, no private-state assert** - the two reads are the serialized payload and the
`bucket_metrics` dict, which are the same seams the first test uses.

The presence count is kept as a CHEAP cross-check rather than as the evidence, because it is free
and it distinguishes "the keyword is missing" from "the keyword is there and something else broke":

```
python -c "import pathlib; print(pathlib.Path('src/booksmart/options/engine.py').read_text(encoding='utf-8').count('all_hedging=hedging'))"
```

**Expected: `1`.** If the new test fails and this prints `1`, the defect is not the call site.

---

### S7 - A3.1 red: `SHORT_DATED_OTM` needs its own wire value

One edit, in `tests/e2e/test_uoa_contract.py`. FIND:

```python
    def test_uoa_signal_type_mapping(self):
```

REPLACE:

```python
    def test_short_dated_otm_has_its_own_wire_value(self):
        """SHORT_DATED_OTM serializes as OTM, not folded into SPIKE.

        Measured over 30 days of public.uoa_events: SHORT_DATED_OTM is 37.0%
        of all rows and 39.0% of what the SPIKE chip renders, so folding it in
        makes two different findings indistinguishable on the desk. The feed
        renders the string verbatim, so the wire value IS the label (D-A3.1).
        """
        event = UOAEvent(
            timestamp=datetime(2026, 3, 31, 14, 30, 0, tzinfo=timezone.utc),
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.SHORT_DATED_OTM,
            volume=500,
            open_interest=1000,
            volume_oi_ratio=0.5,
            volume_vs_adv=5.0,
            delta=0.45,
            premium=50000.0,
            trade_side=TradeSide.BUY,
            dte=15,
            moneyness=Moneyness.ATM,
            severity=Severity.HIGH,
        )

        serialized = serialize(event)

        assert serialized["signal_type"] == "OTM", (
            f"SHORT_DATED_OTM serialized as {serialized['signal_type']!r}, so a "
            f"short-dated OTM sweep and a volume spike render the same chip"
        )

    def test_uoa_signal_type_mapping(self):
```

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/e2e/test_uoa_contract.py -q
```

**Expected: `1 failed, 9 passed`,** reading
`SHORT_DATED_OTM serialized as 'SPIKE', so a short-dated OTM sweep and a volume spike render the
same chip`.

---

### S8 - A3.2 green: give it the `OTM` value

**S8a.** In `src/booksmart/websocket/serializers.py`, FIND (module level, column 0 - every line
below starts at the left margin except the four dict entries, which are indented four spaces):

```python
# Backend: VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM | SKEW_SHIFT
# Frontend: BLOCK | SPIKE | UNUSUAL_RATIO | ACCUMULATION
_UOA_SIGNAL_TYPE_MAP: dict[str, str] = {
    "VOLUME_SPIKE": "SPIKE",
    "BLOCK_TRADE": "BLOCK",
    "SHORT_DATED_OTM": "SPIKE",
    "SKEW_SHIFT": "UNUSUAL_RATIO",
}
```

REPLACE:

```python
# Backend: VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM | SKEW_SHIFT
# Frontend: BLOCK | SPIKE | OTM | UNUSUAL_RATIO | ACCUMULATION
_UOA_SIGNAL_TYPE_MAP: dict[str, str] = {
    "VOLUME_SPIKE": "SPIKE",
    "BLOCK_TRADE": "BLOCK",
    "SHORT_DATED_OTM": "OTM",
    "SKEW_SHIFT": "UNUSUAL_RATIO",
}
```

⚠️ **Revision 1 wrote this block indented four spaces and told the implementer to "match whatever
is there", which is review finding F10: the block matched ZERO sites at HEAD and the instruction was
conditional.** The map is module level. It sits at `serializers.py:599-606`, immediately under the
`# ── UOA Events ──` banner at `:596` and the one-line map comment at `:598`, which the FIND
deliberately excludes because that line does not change. The block above matches exactly once (see
"FIND-block uniqueness" below).

This one map fixes both wire paths: `history_api.py:67` imports it and `:554` applies it to the
history rows, so the live event and the replayed row agree without a second edit.

**S8b.** The contract guard now describes a vocabulary that is one value short. In
`tests/e2e/test_uoa_contract.py`, FIND:

```python
        valid_frontend = {"BLOCK", "SPIKE", "UNUSUAL_RATIO", "ACCUMULATION"}
```

REPLACE:

```python
        valid_frontend = {"BLOCK", "SPIKE", "OTM", "UNUSUAL_RATIO", "ACCUMULATION"}
```

This edit belongs to the green commit, not the red one: without it the green commit turns
`test_uoa_signal_type_mapping` red, and a step that closes one test by opening another is not green.

**Do NOT touch** `frontend/src/features/options/optionsHistory.test.tsx:82`, `:92`, `:101` or
`:132`, which assert `['SPIKE', 'BLOCK', 'UNUSUAL_RATIO']`. Those score values the mock generator
in `frontend/src/services/mock/` produces for itself, and the mock is not changed, so they stay
green. `optionsLogic.ts:92` types `signalType` as a bare `string`, so no frontend type widens
either.

**Verify:**

```
$env:PYTHONPATH="src"; python -m pytest tests/e2e/test_uoa_contract.py -q
```

**Expected: `10 passed`.** Then `python -m ruff check --no-cache src tests`.

**Mutations to apply, confirm, revert.** The seam is the `signal_type` string on the wire, which is
what the chip renders verbatim - the same value on the live path (`serialize_uoa_event`,
`serializers.py:626-628`) and on the history path (`history_api.py:554`).

| mutation | test that must fail | why it is not equivalent |
|---|---|---|
| `"SHORT_DATED_OTM": "OTM"` back to `"SPIKE"` | `test_short_dated_otm_has_its_own_wire_value` | this is the defect restored: 39.0% of what the SPIKE chip shows goes back to being a different finding wearing the same label |
| `"SHORT_DATED_OTM": "OTM"` to `"OTMM"` | same test | the chip is the wire string, so a typo ships a nonsense label rather than falling back to anything. The mutant proves the assertion pins the exact value and not merely "something other than SPIKE" |
| delete the `"SHORT_DATED_OTM"` key entirely | `test_short_dated_otm_has_its_own_wire_value`, AND `test_uoa_signal_type_mapping` | both lookups are `.get(value, value)`, so a missing key falls back to the raw backend name and the wire carries `"SHORT_DATED_OTM"`. That is outside `valid_frontend`, so the contract guard catches it too. Two independent tests fail, which is what makes this mutant worth keeping: it proves the new test and the pre-existing guard are not the same assertion twice |

---

### S9 - A4.1 prefactor: extract `zeroGammaY`, behaviour unchanged

**This commit touches no test file.** If it forces a test edit, stop and report it: that is the
change-detector evidence the resilience axis is looking for, and it is a finding rather than an
obstacle. `micro.test.tsx:87-99` asserts only `canvas.width === 300`, so it should not move.

**S9a.** In `frontend/src/components/micro/LadderBars.tsx`, FIND the whole zero-gamma block,
`:87-110` at HEAD, from the comment through the two closing braces:

```tsx
  // zero-gamma dash-dot line at its interpolated strike position
  if (ann.zeroGamma !== undefined && sorted.length > 1) {
    const first = sorted[0];
    const last = sorted[sorted.length - 1];
    const hi = first.strike;
    const lo = last.strike;
    const span = hi - lo || 1;
    const yz = ((hi - ann.zeroGamma) / span) * (H - rowH) + rowH / 2;
    if (yz >= 0 && yz <= H) {
      ctx.save();
      ctx.strokeStyle = t.inkMid;
      ctx.setLineDash([2, 3]);
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(left, yz);
      ctx.lineTo(right, yz);
      ctx.stroke();
      ctx.restore();
      ctx.fillStyle = t.inkMid;
      ctx.font = MONO;
      ctx.textAlign = 'left';
      ctx.fillText('ZERO-Γ', right + 6, yz + 3);
    }
  }
```

REPLACE:

```tsx
  // zero-gamma dash-dot line at its interpolated position
  const yz = zeroGammaY(sorted, ann.zeroGamma, H);
  if (yz !== null) {
    ctx.save();
    ctx.strokeStyle = t.inkMid;
    ctx.setLineDash([2, 3]);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(left, yz);
    ctx.lineTo(right, yz);
    ctx.stroke();
    ctx.restore();
    ctx.fillStyle = t.inkMid;
    ctx.font = MONO;
    ctx.textAlign = 'left';
    ctx.fillText('ZERO-Γ', right + 6, yz + 3);
  }
```

Every drawing statement is byte-identical; only the two `if` conditions collapse into one and the
body outdents by two spaces. `first`, `last`, `hi`, `lo` and `span` are orphaned by this change and
go with it; `rowH` stays, because the row loop above still uses it.

⚠️ **Revision 1 gave this as a three-line FIND plus an extra `{` to keep the brace count, and then
offered the outdent as an alternative with "either is acceptable". That is a conditional
instruction.** The whole-block replacement above is exact and there is nothing to choose.

**S9b.** Add the function above `function draw(` - FIND:

```tsx
const MONO = '8.5px "JetBrains Mono Variable", ui-monospace, monospace';
```

REPLACE:

```tsx
const MONO = '8.5px "JetBrains Mono Variable", ui-monospace, monospace';

/** y for a zero-gamma price on the ladder, or null when it cannot be placed. */
export function zeroGammaY(
  sortedDescending: readonly LadderRow[],
  price: number | undefined,
  height: number,
): number | null {
  if (price === undefined || sortedDescending.length < 2) return null;
  const rowH = height / sortedDescending.length;
  const hi = sortedDescending[0].strike;
  const lo = sortedDescending[sortedDescending.length - 1].strike;
  const span = hi - lo || 1;
  const y = ((hi - price) / span) * (height - rowH) + rowH / 2;
  return y >= 0 && y <= height ? y : null;
}
```

**Verify:**

```
npx vitest run src/components/micro/micro.test.tsx
```

run with the working directory set to `frontend/`. **Expected: all pass, and `git diff --stat` shows
one file changed and no file under a `test` name.**

---

### S10 - A4.2 red: pin the marker to the row axis

One edit, in `frontend/src/components/micro/micro.test.tsx`. FIND:

```tsx
import { LadderBars } from './LadderBars';
```

REPLACE:

```tsx
import { LadderBars, zeroGammaY } from './LadderBars';
```

**Then the new suite, anchored on the file's last test rather than on "the end of the file".** Review
finding G10: an unanchored append is invisible to this plan's own uniqueness instrument, and the
reviewer measured what that costs. Building the end state from FIND/REPLACE pairs alone silently
dropped this block, S10's verify then reported **0 failures where this step says 3**, and the defect
surfaced two steps later as `micro.test.tsx(7,22): error TS6133: 'zeroGammaY' is declared but its
value is never read` - a `npx tsc -b` failure that names nothing about a missing test. FIND:

```tsx
  it('LadderBars tolerates empty rows', () => {
    const { container } = render(<LadderBars rows={[]} />);
    expect(container.querySelector('canvas')).not.toBeNull();
  });
});
```

REPLACE:

```tsx
  it('LadderBars tolerates empty rows', () => {
    const { container } = render(<LadderBars rows={[]} />);
    expect(container.querySelector('canvas')).not.toBeNull();
  });
});

describe('zeroGammaY', () => {
  // Rows are UNEVENLY spaced on purpose: 4400/4390 are 10 apart and 4390/4300
  // are 90 apart, which is what a real GEX ladder looks like and what the old
  // strike-linear formula could not read. H = 300, so the row centres are 50,
  // 150 and 250.
  const rows = [
    { strike: 4400, value: 3 },
    { strike: 4390, value: -2 },
    { strike: 4300, value: 1 },
  ];

  it('places a price between two rows at the interpolated band centre', () => {
    // 4345 is halfway between 4390 and 4300, so it is halfway between their
    // band centres: 150 + 0.5 * 100.
    expect(zeroGammaY(rows, 4345, 300)).toBe(200);
  });

  it('clamps a price outside the ladder to the nearest end row', () => {
    expect(zeroGammaY(rows, 4500, 300)).toBe(50);
    expect(zeroGammaY(rows, 4200, 300)).toBe(250);
  });

  it('returns the row centre for a price sitting exactly on a row', () => {
    expect(zeroGammaY(rows, 4390, 300)).toBe(150);
  });

  it('returns null with fewer than two rows or no price', () => {
    expect(zeroGammaY([{ strike: 4400, value: 1 }], 4400, 300)).toBeNull();
    expect(zeroGammaY(rows, undefined, 300)).toBeNull();
  });

  it('does not produce NaN when adjacent strikes repeat', () => {
    const dup = [
      { strike: 4400, value: 1 },
      { strike: 4390, value: 1 },
      { strike: 4390, value: 1 },
      { strike: 4300, value: 1 },
    ];
    expect(Number.isFinite(zeroGammaY(dup, 4390, 300) as number)).toBe(true);
  });
});
```

**Verify:**

```
npx vitest run src/components/micro/micro.test.tsx
```

from `frontend/`. **Expected: 3 of the 5 new tests fail**, and these are the values:

| test | got today | expected |
|---|---|---|
| interpolated band centre | `160` | `200` |
| clamps outside the ladder | `null`, `null` | `50`, `250` |
| exactly on a row | `70` | `150` |

The other two pass today and are the positive controls. On the live GC ladder the same defect
measures 27.2 px on a 220 px module, which reads as strike 4390 while zero gamma is 4363.41.

---

### S11 - A4.3 green: ordinal placement

One edit, in `frontend/src/components/micro/LadderBars.tsx`. FIND the whole function added in S9:

```tsx
/** y for a zero-gamma price on the ladder, or null when it cannot be placed. */
export function zeroGammaY(
  sortedDescending: readonly LadderRow[],
  price: number | undefined,
  height: number,
): number | null {
  if (price === undefined || sortedDescending.length < 2) return null;
  const rowH = height / sortedDescending.length;
  const hi = sortedDescending[0].strike;
  const lo = sortedDescending[sortedDescending.length - 1].strike;
  const span = hi - lo || 1;
  const y = ((hi - price) / span) * (height - rowH) + rowH / 2;
  return y >= 0 && y <= height ? y : null;
}
```

REPLACE:

```tsx
/** y for a zero-gamma price on the rows' ORDINAL axis, or null if unplaceable.
 *
 * Rows are equal-height bands whatever their strikes, so a price is placed by
 * interpolating between the band centres of the two rows that bracket it, and
 * clamped to the end row when it sits outside the ladder. Strike-linear
 * placement reads correctly only on an evenly-spaced ladder (D-A4.1).
 */
export function zeroGammaY(
  sortedDescending: readonly LadderRow[],
  price: number | undefined,
  height: number,
): number | null {
  const n = sortedDescending.length;
  if (price === undefined || !Number.isFinite(price) || n < 2) return null;
  const rowH = height / n;
  const centre = (i: number) => i * rowH + rowH / 2;
  if (price >= sortedDescending[0].strike) return centre(0);
  if (price <= sortedDescending[n - 1].strike) return centre(n - 1);
  for (let i = 0; i < n - 1; i += 1) {
    const hi = sortedDescending[i].strike;
    const lo = sortedDescending[i + 1].strike;
    if (price <= hi && price >= lo) {
      const t = hi === lo ? 0 : (hi - price) / (hi - lo);
      return centre(i) + t * rowH;
    }
  }
  return centre(n - 1);
}
```

The `y >= 0 && y <= height` guard is deleted with the formula it guarded: the new range is
`[rowH/2, height - rowH/2]` by construction, so a surviving guard would imply a case that cannot
occur (D-A4.4). The call site added in S9 already reads `yz !== null` and needs no change.

**Verify:**

```
npx vitest run src/components/micro/micro.test.tsx
```

from `frontend/`. **Expected: all pass.**

**Mutations to apply, confirm, revert.** The seam is the y the marker is drawn at, and
`zeroGammaY`'s return value IS that y: S9 made the call site `ctx.moveTo(left, yz)` with no
arithmetic of its own, and the canvas is not readable under jsdom. That is why the function is
exported rather than tested through `LadderBars`.

| mutation | test that must fail | why it is not equivalent |
|---|---|---|
| `centre(i) + t * rowH` to `centre(i)` | `places a price between two rows at the interpolated band centre`: 200 becomes 150 | the marker snaps to the upper bracketing row instead of sitting between two rows, so it points at a strike the level is not at. A coarser form of the defect A4 exists to fix |
| delete `if (price >= sortedDescending[0].strike) return centre(0);` | `clamps a price outside the ladder to the nearest end row`: 50 becomes 250 | a zero gamma ABOVE the whole ladder falls through the loop to the final `return centre(n - 1)` and renders at the BOTTOM of the module. That is a direction error rather than a precision error, which is the worst reading available on this chip |
| `const t = (hi - price) / (hi - lo)` to `(price - lo) / (hi - lo)` | `returns the row centre for a price sitting exactly on a row`: 150 becomes 50 | the interpolation runs backwards. It is invisible on a price exactly halfway between two rows, where `t` is 0.5 either way, so `places a price between two rows...` still returns 200 and cannot catch it. The on-the-row case is what discriminates, and that is why the test exists |
| `n < 2` to `n < 1` | `returns null with fewer than two rows or no price`: `null` becomes 150 | a one-row ladder has no interval to interpolate over, so the marker would be drawn at that row's centre and claim a precision the data cannot support. The guard is what keeps it off the canvas |

---

### S12 - A5.1 red: pin `fmtTs` to CAT

One edit, in `frontend/src/products/format.test.ts`. FIND:

```tsx
  it('formats an epoch (seconds) to a time string', () => {
    // 24h HH:MM:SS shape; exact value is TZ-dependent, so just assert the shape.
    expect(fmtTs(1_700_000_000)).toMatch(/^\d{2}:\d{2}:\d{2}$/);
  });
```

REPLACE:

```tsx
  it('renders CAT regardless of the host timezone', () => {
    // Same arm as SignalBoard.test.tsx:216. 1_789_000_000 is
    // 2026-09-10T00:26:40Z, so a host in New York must still read the CAT
    // 02:26:40 rather than 20:26:40.
    const hostZone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    try {
      process.env.TZ = 'America/New_York';
      expect(fmtTs(1_789_000_000)).toBe('02:26:40');
    } finally {
      process.env.TZ = hostZone;
    }
  });
```

⚠️ **Revision 1 captured `const tz = process.env.TZ` and restored it, which is review finding F11:
`TZ` is UNSET on this host, so the `finally` assigned the STRING `"undefined"` and every later test
in the worker ran in `Etc/Unknown`.** Measured in node 25.4.0 from `frontend/`:

```
node -e "const d=new Date(1789000000*1000); const b=Intl.DateTimeFormat().resolvedOptions().timeZone; console.log(b, JSON.stringify(process.env.TZ)); process.env.TZ='America/New_York'; console.log('NY', JSON.stringify(d.toLocaleTimeString('en-GB',{hour12:false}))); process.env.TZ=undefined; console.log('restored-wrong', Intl.DateTimeFormat().resolvedOptions().timeZone, JSON.stringify(d.toLocaleTimeString('en-GB',{hour12:false}))); process.env.TZ=b; console.log('restored-right', Intl.DateTimeFormat().resolvedOptions().timeZone, JSON.stringify(d.toLocaleTimeString('en-GB',{hour12:false})));"
```

```
Africa/Harare undefined
NY "20:26:40"
restored-wrong Etc/Unknown "00:26:40"
restored-right Africa/Harare "02:26:40"
```

So `Intl.DateTimeFormat().resolvedOptions().timeZone` is the capture that round-trips, and it is what
the block above uses. The failure the old form caused is silent and order-dependent: this file's own
later assertions would have kept passing, while anything asserting a rendered local time in the same
worker afterwards would read UTC.

The shape assertion is replaced rather than joined: its own comment says the exact value is
TZ-dependent, which stops being true, and keeping it would leave a test that passes under the
defect (D-A5.3).

**Verify:**

```
npx vitest run src/products/format.test.ts
```

from `frontend/`. **Expected: `1 failed`,** reading `expected '20:26:40' to be '02:26:40'`. The
`'20:26:40'` is measured, in the run above.

---

### S13 - A5.2 green: pin the timezone

One edit, in `frontend/src/products/format.ts`. FIND:

```ts
/** Epoch SECONDS → `HH:MM:SS` (24h). `—` if unavailable. */
export function fmtTs(epochSeconds: number | null | undefined): string {
  if (epochSeconds == null || !Number.isFinite(epochSeconds)) return EMDASH;
  return new Date(epochSeconds * 1000).toLocaleTimeString('en-GB', { hour12: false });
}
```

REPLACE:

```ts
/** Epoch SECONDS → `HH:MM:SS` (24h, Africa/Harare). `—` if unavailable. */
export function fmtTs(epochSeconds: number | null | undefined): string {
  if (epochSeconds == null || !Number.isFinite(epochSeconds)) return EMDASH;
  return new Date(epochSeconds * 1000).toLocaleTimeString('en-GB', {
    hour12: false,
    timeZone: 'Africa/Harare',
  });
}
```

No `hourCycle`: `en-GB` with `hour12: false` already renders midnight as `00:00:00` on this ICU,
and no other pinned site here sets it (D-A5.2).

**Verify:**

```
npx vitest run src/products/format.test.ts
```

from `frontend/`. **Expected: all pass.** Then, still from `frontend/`:

```
npx vitest run src/features/intel/SignalBoard.test.tsx src/features/options
```

**Expected: all pass.** Those are the components with the most `fmtTs` call sites, and this is the
cheapest check that pinning the zone did not move a rendered string a test already asserts.

**Mutations to apply, confirm, revert.** The seam is the string `fmtTs` returns, which is the
timestamp the trader reads on the card; nine call sites render it unchanged.

| mutation | test that must fail | why it is not equivalent |
|---|---|---|
| delete `timeZone: 'Africa/Harare',` | `renders CAT regardless of the host timezone`, reading `20:26:40` | this is the defect: the time falls back to the host zone, so the same signal reads a different hour on every machine and nothing on the page says which |
| `'Africa/Harare'` to `'UTC'` | same test, reading `00:26:40` | the render becomes stable across hosts and is still two hours off the desk clock. The mutant proves the assertion pins CAT specifically rather than "any fixed zone", which is the weaker property a careless fix would satisfy |
| `'Africa/Harare'` to `'Africa/Cairo'` | same test, reading `03:26:40` | both are nominally UTC+2, but Egypt has observed DST since 2023 and 2026-09-10 is inside it. The mutant pins that the chosen zone has no DST, which is the reason Harare and not a neighbour |

⚠️ **Two mutants that revision 1 listed or that look obvious are EQUIVALENT here, measured, so do
not spend a pass on them.** `'en-GB'` to `'en-US'` with `hour12: false` retained renders
`02:26:40` either way on this ICU, and `'Africa/Harare'` to `'Africa/Johannesburg'` renders
`02:26:40` too, both zones being fixed UTC+2. Run from `frontend/`:

```
node -e "const d=new Date(1789000000*1000); const f=(l,tz)=>d.toLocaleTimeString(l,{hour12:false,timeZone:tz}); for (const [l,tz] of [['en-GB','Africa/Harare'],['en-US','Africa/Harare'],['en-GB','Africa/Johannesburg'],['en-GB','Africa/Cairo'],['en-GB','UTC'],['en-GB','America/New_York']]) console.log(l, tz, f(l,tz));"
```

```
en-GB Africa/Harare 02:26:40
en-US Africa/Harare 02:26:40
en-GB Africa/Johannesburg 02:26:40
en-GB Africa/Cairo 03:26:40
en-GB UTC 00:26:40
en-GB America/New_York 20:26:40
```

The locale is therefore NOT pinned by this test, and that is accepted rather than overlooked: the
request is a timezone fix, `hour12: false` already renders midnight as `00:00:00` on this ICU
(D-A5.2), and a test asserting the locale would be asserting a property nothing in the request
turns on.

---

## FIND-block uniqueness, counted at HEAD

Every step above hands the implementer a literal block to locate and a literal block to put in its
place. Review findings F9 and F10 were the same defect on that contract, failing in opposite
directions: S4a's anchor matched **four** sites in `nats_options_feed.py`, so "replace it" had no
single meaning, and S8a's matched **none**, because it had been transcribed at an indentation the
file does not have. Neither was visible from reading the plan. So every block in this plan is
counted by one instrument, and the count is printed below.

**What the instrument does, and why it reads `git show` rather than the working tree.** It walks
this file for fenced blocks, keeps the ones whose preceding paragraph carries the token `FIND`,
takes the target as the last repo-relative source path named at or before that paragraph, and
counts the block's text in `git show HEAD:<path>`. Two sessions share this working tree, so a count
taken against the checked-out file would silently fold in another session's uncommitted edit; `git
show` pins it to the commit this plan was written against. Both sides are normalised to `\n` before
counting, so a CRLF file cannot make a present block look absent. It exits 1 if any block is
unresolved and 0 otherwise.

**The instrument is a tracked file, `tasks/options-fixes-a-find-count.py`.** It used to be pasted
into this document as well, and revision 3 removes that copy: two copies of a check drift, and the
one in the file is the one that runs. Run it from the repo root:

`PYTHONPATH=src python tasks/options-fixes-a-find-count.py`

It takes about 0.6 s, well inside the implementer's 30 s ceiling, and exits 1 if any block is
unresolved. **Run it once before starting, at the commit named in the STATUS block.** It is not a
per-step gate: once a step lands, that step's own anchor is gone from the file by design and its row
drops to 0, which is the same output shape as a failure.

**Its output, run from the saved file at HEAD `2e60bb7e` after the last revision-3 edit to this
document. This is the table to check against:**

```
step  plan_line  HEAD  target
S1a        1431     1  tests/options/test_rithmic_feed.py
S1a        1454     1  tests/options/test_rithmic_feed.py
S1b        1469     1  tests/options/test_rithmic_feed.py
S1c        1586     1  tests/options/test_rithmic_feed.py
S2a        1669     1  src/booksmart/products/base.py
S2b        1720     1  src/booksmart/options/feeds/nats_options_feed.py
S2b        1733     1  src/booksmart/options/feeds/nats_options_feed.py
S2c        1754     1  src/booksmart/options/feeds/nats_options_feed.py
S2d        1811     1  tests/options/test_rithmic_feed.py
S2d        1825     1  tests/options/test_rithmic_feed.py
S2d        1846     1  tests/options/test_rithmic_feed.py
S2d        1870     1  tests/options/test_rithmic_feed.py
S2d        1902     1  src/booksmart/products/base.py
S2e        1940     1  tests/options/test_rithmic_feed.py
S2f        1992     1  tests/options/test_uoa_tap_wiring.py
S3         2076     1  tests/options/test_rithmic_feed.py
S4a        2191     1  src/booksmart/options/feeds/nats_options_feed.py
S4b        2216     1  src/booksmart/options/feeds/nats_options_feed.py
S4c        2262     1  src/booksmart/options/feeds/nats_options_feed.py
S5a        2325     1  tests/options/test_gex_buckets.py
S5b        2351     1  tests/options/test_gex_buckets.py
S6a        2504     1  src/booksmart/options/engine.py
S6b        2521     1  src/booksmart/options/engine.py
S6c        2546     1  src/booksmart/options/engine.py
S6d        2570     1  src/booksmart/options/engine.py
S7         2637     1  tests/e2e/test_uoa_contract.py
S8a        2699     1  src/booksmart/websocket/serializers.py
S8b        2736     1  tests/e2e/test_uoa_contract.py
S9a        2784     1  frontend/src/components/micro/LadderBars.tsx
S9b        2843     1  frontend/src/components/micro/LadderBars.tsx
S10        2883     1  frontend/src/components/micro/micro.test.tsx
S10        2900     1  frontend/src/components/micro/micro.test.tsx
S11        2983     0  frontend/src/components/micro/LadderBars.tsx  <== 1 earlier plan block(s) contain it
S12        3063     1  frontend/src/products/format.test.ts
S13        3126     1  frontend/src/products/format.ts

rows=35
not_resolved=0
```

`EXIT=0`, 0.52 s.

**Five things to read out of it.**

- **34 of the 35 blocks count exactly 1**, across 12 distinct files. That is the property F9 and F10
  asked for, and it is measured here rather than asserted. The twelfth file is
  `tests/options/test_uoa_tap_wiring.py`, which revision 3 brought into the plan for G8.
- **S11 counts 0 by construction, and the instrument proves that rather than excusing it.** S11
  edits `yFromStrike`, which is text **S9b inserts**, so it cannot exist at HEAD. The test applied
  to a 0 row is that the block appears in exactly one earlier fenced block of this plan, and S9b's
  REPLACE is that block. A 0 not covered by exactly one earlier block counts as unresolved.
  `not_resolved=0`, so S11 is the only row in that state and it is accounted for.
- **S1a, S2b, S2d and S10 carry more than one row**, because each of those steps inserts more than
  one test or edits more than one site, and every anchor is counted separately. S2d carries five,
  four of them docstrings in `tests/` and the fifth the `EquityIndexOptionSymbology` docstring in
  `src/booksmart/products/base.py` that G4 added. The `plan_line` column is the line of the opening
  fence in this file, so a row maps back to its block without searching. It shifts whenever anything
  above `## Steps` is edited, so a `plan_line` that no longer matches is drift in this document and
  not a failed check. The `HEAD` column is the claim.
- ⚠️ **The row count is 35, and the close check in the adjudication names 32.** The difference is
  arithmetic and is stated here rather than quietly reconciled: revision 2 had **31**; G4 adds the
  fifth S2d docstring (+1), G1 adds S2e (+1), G8 adds S2f (+1), G10 turns S10's unanchored append
  into a second counted block (+1), which is **35**. The adjudication's 32 was computed when G10 was
  the only finding expected to add a block; G1's and G8's repairs had not been designed yet, and G4's
  fifth docstring was a CONTRACT change rather than a new block. **G1's repair is deliberately one
  contiguous block rather than two**, which keeps the divergence to the three the repairs force. No
  honest smaller count is available: dropping a block would mean either leaving a test red inside a
  green commit or handing the implementer an unanchored edit, and those are the two findings.
- **The counts are against `2e60bb7e`.** If HEAD has moved when you start, re-run it: a row that has
  become 0 with no earlier plan block containing it means someone else edited that file, and the
  step's anchor must be re-derived before it is applied.

⚠️ **One property of the instrument to know before editing this plan again: it keys on the bare
uppercase token `FIND` in the paragraph immediately above a fence.** Writing that word in a one-line
introduction above any other fenced block adds a phantom row that cannot resolve. The hyphenated
form in this heading does not match, which is why the heading is written that way.

---

## Risks / escalation

### This plan touches a high-risk surface, and it is A1

⚠️ **S2 and S4 change the live emission path.** `_underlying_for_root` decides the `underlying`
field of the `subscribe_options_underlying` command published on `rithmic.command`, and the bridge
turns that field into a template-105 `RequestMarketDataUpdateByUnderlying` subscription. A wrong
value does not fail: it returns quotes and silently returns no trades and no open interest for the
whole chain, which is precisely the defect being fixed. So a regression here is invisible in the
same way the bug was, and it will not show up in a log.

Three consequences for how this is reviewed and shipped.

- **The seam test is the gate, not the helper test.** S1c asserts on the published payload rather
  than on the helper's return, because the payload is what the bridge reads. If S1c is dropped or
  weakened during implementation, the package has no test on the live surface at all.
- **After the deploy, confirm the anchor on the wire and not in the code.** Read one
  `subscribe_options_underlying` command out of the bridge log and check the month letter is in
  `GJMQVZ`, then confirm that `public.options_trades` and `booksmart_data.oi_daily` start carrying
  rows for expiries past the current cycle month. Today GC open interest covers only 2026-09-15 to
  2026-09-24 and stops; that is the number the fix has to move.
- **S2 removes the `getattr(self._symbology, "settlement_contract", None)` guard.** After it, a
  symbology without that method raises `AttributeError` at subscribe time instead of quietly
  falling into the old GC branch. Both shipped symbologies have the method after S2 and the union
  type at `products/base.py:569` names only those two, so this is safe today. It is the one line
  that would bite a third product added later, and the enforcement is that union type.

**What this plan does NOT touch, stated so it does not have to be re-derived:** no schema
migration, no `alembic/versions/` change, no concurrency primitive, no purge, delete or rewrite of
production data, no `BaseFeed` or `BaseOptionsFeed` interface change, no Rithmic path in Python, no
`.env` write, no `config/` or `skills/` edit. None of the STOP conditions in `AGENTS.md` is in
scope. In particular, deleting the old `_underlying_for_root` body in S2c is a replacement named in
the CONTRACT, not "deleting substantial implemented logic that was not yours" - do not stop on it.

### Blocker-shaped: the frontend toolchain against a 30 s ceiling

⚠️ **The implementer is capped at 30,000 ms per command with no flag to raise it. Two frontend
facts collide with that, and the second is the dangerous one.**

1. **A cold `npx vitest run <file>` measured 39 s on this host**, 18.47 s of which is jsdom setup;
   warm it is 2.5 s. Every frontend verify command in S9 to S13 assumes a warm cache.
   **Mitigation, and it belongs to the dispatching session, before the brief goes out:** run
   `npx vitest run src/products/format.test.ts` once from `frontend/` in the session's own shell.
   That single run warms the cache the implementer then hits.
2. **If the implementer runs in a fresh git worktree, `frontend/node_modules` does not exist**, and
   `npm install` is minutes, so every one of S9 to S13 dies at the timeout with nothing to show. The
   implementer cannot fix this, because the fix is itself over the ceiling.
   **Mitigation: run S9 to S13 in the main checkout rather than a worktree, or install into the
   worktree from the dispatching session first.** Decide this before dispatch, not after the first
   timeout. This is the single most likely way the package stalls.

Python has no equivalent problem: the four file-scoped pytest selections in this plan run in 2.12 s
of test time and 4.5 s of wall clock together.

### Things that should force a stop and a hand-back

- **A find-string does not match.** Every anchor in Steps was read at HEAD `a5cfeb81`. Two sessions
  share this working tree, so a file can move under the plan. On `String to replace not found`,
  stop and report the step number and the exact string. Do not search for something similar and
  edit that: a near-miss inside `_underlying_for_root` or `current_options_status` is a live-path
  edit made blind.
- **A red step is not red, or is red for a different reason than the table says.** Each red step
  above names the value the assertion returns today. A different value means the tree is not the
  one this plan was written against.
- **A green step turns a test red that this plan does not name.** S6's verify deliberately runs the
  three other `_compute_buckets` callers for this reason, and S13's runs the heaviest `fmtTs`
  consumers. An unnamed failure is a premise of this plan being wrong, not a test to adjust.
- **A mutation survives.** Report which one and against which test. Do not add an assertion to make
  it die without saying so; a mutation that survives is a finding about the test.
- **The S9 prefactor forces an edit to a test file.** That is the change-detector evidence and it is
  a result, not an obstacle. Report it and stop; do not edit the test to make the prefactor land.

### Deploy shape, and one correction to the brief

| deliverable | what has to ship | why |
|---|---|---|
| A1 (S1-S4) | image rebuild | `src/booksmart/products/base.py`, `src/booksmart/options/feeds/nats_options_feed.py` |
| A2 (S5-S6) | image rebuild | `src/booksmart/options/engine.py` |
| A3 (S7-S8) | image rebuild **only** | `src/booksmart/websocket/serializers.py`; see the correction below |
| A4 (S9-S11) | frontend build | `frontend/src/components/micro/LadderBars.tsx` |
| A5 (S12-S13) | frontend build | `frontend/src/products/format.ts` |

⚠️ **Correction to the brief's deploy shape: A3 is image-only, not "image + frontend".** The brief
assumed a frontend change would be needed for the new label. Measured: `optionsLogic.ts:92` types
`signalType` as a bare `string`, and `UoaFeed.tsx:54` renders `{row.signalType}` verbatim under one
CSS class with no per-value branch, so the new wire value reaches the chip with no frontend source
change. The frontend build is still needed for A4 and A5, so the package as a whole ships both -
the correction only matters if A3 is split off and shipped alone.

🔑 **The frontend half ships through `scripts/deploy.ps1` and nothing else.** `frontend/dist` is
bind-mounted into the running caddy container and served to the public TLS edge, and vite's default
`outDir` IS that mount, so a bare `npm run build` on this tree replaces the live site mid-build with
no image, no restart and no gate in front of it. `deploy.ps1` builds into `dist.next`, aborts there
on failure, swaps atomically and keeps `dist.rollback`. **No step in this plan runs a build**, and
the implementer must not add one: `npx vitest run <file>` is the whole of the frontend verification
it needs.

### Two consequences of the fixes themselves, which are correct but will be noticed

- **A4's `_missing_roots` branch will report GC options degraded as soon as it deploys**, because a
  requested monthly root really is missing on the live chain right now. That is the fix working, and
  the monitoring topic will carry it. Anyone reading that line without this context will read it as
  a new fault. It clears when the bridge answers for every requested root.
- **A2 changes what is persisted to `options_snapshots.bucket_metrics` from the deploy forward, and
  nothing backfills.** The `all` bucket's `hedging.score` and `oi_shift_score` will step at the
  deploy boundary: on 90 paired GC rows over two days, the composite carried a nonzero
  `oi_shift_score` on 36 of them while the persisted `all` bucket carried it on none, with a maximum
  `score` gap of 0.0471 and a `direction` disagreement on 2. A chart that spans the boundary shows a
  discontinuity. No rewrite of historical rows is proposed, and none should be: the old rows are a
  true record of what the engine computed.

### A4's new branch reaches a SECOND feed, and it is not GC's chain

⚠️ **Written as a check to run, then run while writing this section, and the answer was not the
expected one. Recorded here rather than left as the original guess.** `NatsOptionsFeed` has two
production constructors, not one:

| site | what it is | symbology |
|---|---|---|
| `options/feeds/factory.py:122` | the GC options chain feed | `getattr(options_spec, "symbology", None) or GCOptionSymbology()` |
| `options/feeds/factory.py:261` | a **UOA trade tap**, built per product with that product's own `calendar` | `uoa_source.symbology` |

So ES and NQ do construct a `NatsOptionsFeed` even though their options chain comes from CBOE: the
tap exists to read option trade prints. `factory.py:270` records that nothing consumes that feed's
snapshot queue, but the feed still runs discovery, so **A4's `_missing_roots` will be computed on
the ES and NQ taps too**, and `nats_options_feed.py:567` and `:1465` publish a status off it.

**Bounded, and it cannot break anything:** the new branch only changes a status string, and
`monitoring/service.py:744` reads `current_options_status` off `self._options_feed` behind a
`hasattr` guard, which for ES and NQ is the CBOE feed and not the tap. **Not measured:** whether
the tap's own published status reaches the monitoring topic by another route, and whether the taps'
requested roots are routinely answered in full. If they are not, A4 adds recurring noise on two
products that have no options chain to be incomplete.

**Escalation, and it is a deploy-time question rather than an implementation one:** after the
deploy, watch the monitoring topic for `Options chain incomplete` lines naming ES or NQ. If they
appear, the fix is to scope the new status branch to the chain feed rather than to revert it - the
tap and the chain feed are the same class doing two jobs, which is the real finding and belongs in
`docs/work-inventory.md` with a trigger rather than inside this package.

**One good consequence of the same measurement:** `factory.py:125` already writes
`... or GCOptionSymbology()`, so the module-level `_GC_SYMBOLOGY` fallback added in S2b is the house
pattern applied one level lower, not a new idea. D-A1.3 stands and is better supported than when it
was written.

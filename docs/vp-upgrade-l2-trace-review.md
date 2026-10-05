# Request trace: the volume profile upgrade, layer 2

```
STATUS:       complete
LAST UPDATED: 2026-10-05T06:16:02Z
TOOLS:        Bash live (git rev-parse HEAD printed 7516f4f0 in the main tree, 3b514c8d9cc6 in bs-vp-upgrade). Git read commands only, by the brief. Nothing was executed, so EVERY claim below is analytic: it comes from reading the diff, the reports and the plan.
RANGE:        102db4a3...3b514c8d, 50 commits on vp-upgrade, 22 files, read in C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade
DONE:         request gathered (rulings, go-live file, plan CONTRACT / Decisions / Steps / DECIDED, three fix briefs, D626); layer 1 diff; the script (1,552 lines), both research modules, the four phase reports and fit.json's null cells read in full; leg reports read at their deviation sections; refutation pass; the three lists
NEXT:         nothing. The caller adjudicates.
```

Brief: `tasks/vp-upgrade-l2-trace-brief-2026-10-05.md`. Procedure: `~/.claude/skills/trace-to-request/SKILL.md`.
This is the request trace only. It says nothing about correctness, test strength or style.
All `file:line` citations are at `3b514c8d`. Plan line numbers are at main `7516f4f0`; the brief's
numbers have drifted (CONTRACT is at 483, Decisions at 646, Steps at 678).

**What was read in full and what was not.** Read in full: the layer 1 diff,
`scripts/replay_value_area_acceptance.py`, `src/booksmart/research/acceptance_replay.py`,
`src/booksmart/research/acceptance_scoring.py`, `parity.md`, `fit.md`, `holdout.md`,
`r8-overlap.md`. Read in part: the leg reports (their deviation sections), `fit.json` (its null
cells only). **Not read line by line: the three new test files.** They were traced by test name
against the plan's test lists and the legs' own deviation notes, so "every hunk traced" holds for
the tests at the level of the test, not the assertion.

**Cull.** 14 raw candidates, 9 reported (4 Misread, 3 Missing, 2 Unasked), 5 dropped after the
refutation pass. The dropped ones are listed under "Checked and traced" with the reason.

## Misread

### M1. A kind with no fitted cell is scored at 2 and 150 and printed as "fitted". Major

Request, I15 (plan:664): "A kind's verdict for a product uses its fitted `beyond`, absolute-floor
cell on the holdout". The fit phase text (plan:1475) lets the fit choose "the chosen cell or
`null`". Neither says what the verdict is when the fit chose none.

- Reading A: no fitted cell means there is no cell to judge, so the product is `insufficient`.
- Reading B (shipped): fall back to the live gates and judge that cell.
  `scripts/replay_value_area_acceptance.py:733-735` (`_held_cell`: "The fitted cell, falling back
  to the live tracker's own gates"), used for the verdict at `:1109` and `:1154`.

It changes a result. `fit.json` holds `null` for every `prior_extremes` cell on all three products
and for every `prior_va` cell on ES (`fit.json:1372-1379`, `:2852-2855`, `:4397-4400`). In
`holdout.md` those kinds are judged on `beyond/absolute/2 closes/150` under a column headed
"fitted beyond cell" (`holdout.md:284`, `:322`, `:340`, `:400`), with nothing saying the cell is a
fallback. The header is at `script:1132`.

| Kind | Shipped (B) | Under reading A |
| --- | --- | --- |
| `prior_extremes` | GC fail, ES pass, NQ insufficient: kind **fail** (`holdout.md:421`) | all three insufficient: kind **insufficient** |
| `prior_va` | GC fail, ES pass, NQ pass: kind fail | GC fail, ES insufficient, NQ pass: kind fail |

Neither reading gives a pass, so no gate moves. What moves is the verdict deliverable 9 has to
record ("every verdict with its n"), and the ES `prior_va` and `prior_extremes` "pass" entries,
which are the live gates passing and not a fitted cell passing. The plan's DECIDED entries of
2026-10-05 don't record this as a reading; STATUS describes the behaviour only. The L2e leg's
deviation list (`l2e-report.md:239-321`) doesn't name it either.

### M2. The bar tier's agreement counts every run, not the runs at 2 and 150. Major, and still cheap

Request, I21 (plan:670): "The bar tier reports its coverage first, then its agreement with the
exact tier at 2 and 150. Only a product with agreement of 0.9 or more is re-scored". Phase text
(plan:1489-1490): "report per product the share of runs at 2 and 150 matched on (kind, rule, side,
first-close minute)".

- Reading A: the runs accepted at 2 closes and 150 contracts under each rule.
- Reading B (shipped): every run that has a close, with no gate applied.
  `script:1404-1412`: the docstring says "Every run at the arm gates", and the body keys every
  `run` with `run.closes`; `accepted_at` isn't called. The agreement is `shared / len(exact_keys)`
  at `:1476`, and the report line calls them "runs at 2 closes and 150 contracts" at `:1480`.

Why A is the likelier intent: a run's start and end depend only on the close against the edge
(`acceptance_replay.py:196-228`), and the count rule changes only the volume. So under B the
`rule` field of the key the plan names is redundant: each run appears once per rule with the same
key otherwise. The key has a `rule` because acceptance at 150 contracts differs by rule, and the
thing a bar tier approximates is the volume inside the minute (`prints_from_bar`,
`acceptance_replay.py:307-321`). Under B the 0.9 gate measures whether bar closes segment like
live closes, and never tests the volume approximation it exists to vouch for.

The L2h brief's own test pins reading B (`tasks/vp-phase-wiring-fix-brief-2026-10-05.md:151`), so
the leg did what its brief said. The misreading is upstream of the leg, and DECIDED 01:12Z records
only the away-side part of the run keys. **The bar phase hasn't run**, so this is the one finding
that can be settled before a report exists.

### M3. I15's replacement test is decided on one comparison, and "arm 0" names two things. Minor today

Request, I15 (plan:664): "A fitted cell replaces 2 and 150 for a product only when its holdout
spread beats both arm 0's and the same kind's `beyond` spread at 2 and 150." Phase text
(plan:1482-1483): "both replacement tests of I15, share against absolute, `minute` against
`beyond` at the fitted cells and at 2 and 150".

- Reading A: one outcome per fitted cell, decided by a conjunction of two comparisons. "Arm 0" is
  the live rule, as in I16 ("arm 0's detector episodes").
- Reading B (shipped): `script:1040-1049` prints "replaces" or "keeps arm 0" from a single
  comparison, the fitted cell against the same kind and the same rule at 2 and 150. The second
  comparison appears only for the `minute` cell, as a separate row with its own outcome word
  ("minute: fitted vs beyond at 2/150", `:1071-1079`). The `beyond` fitted cell, which is the cell
  the verdict uses, is never compared with the `minute` arm. `fit.md` uses "arm 0" for all six
  kind and rule pairs at 2 and 150 (`script:956-964`), where the plan asks for "arm 0's own
  tallies".

The L2e leg flagged the table shape (`l2e-report.md:271-275`) but not that the outcome word is
decided on one comparison. Two side effects of the same shape:

- "`minute` against `beyond` at the fitted cells" isn't a row. The row at `:1071` compares the
  fitted `minute` cell with `beyond` at 2 and 150. Both fitted spreads are in the table above it,
  so the comparison can be derived, but no row states it.
- "replaces" is printed for cells whose own verdict is fail (`holdout.md:254`, `:256`: GC session,
  spreads -0.042 and -0.033). I15 says "only when", a necessary condition; the table reads as a
  decision. **Judgement call.**

Checked against the data: the three fitted-absolute rows that print "replaces"
(`holdout.md:254`, `:256`, `:310`) also satisfy the conjunction under reading A, so no outcome in
this `holdout.md` changes. It matters when the layer 2 close writes "the replacement decisions"
into the `Dnnn` row (plan:1557-1558) by copying the outcome column.

### M4. ES and NQ get their first holdout day's prior levels from the thin pre-roll Z6 tape. Judgement call

Request, I10 (plan:659): "Per product and CME day, the active instrument is the one with the most
volume. Prior-day levels come only from the immediately preceding replayed session on the same
instrument", with the reason "drop the old contract's references for the first session after a
switch". I12 (plan:661): the holdout is "Z6 for ES and NQ". Phase text (plan:1479-1480): "Replay
from the session before the holdout's first day, so the first holdout day has its priors".

- Reading A: I10 picks the instrument first. On CME day 2026-09-17 that is U6, so 09-18 is the
  first Z6 session after a switch and carries no prior levels for ES and NQ.
- Reading B (shipped): the rows are filtered to Z6 before the busiest-instrument rule runs
  (`script:1169-1170`, through `_for_contract` at `:503-508`), so the warm-up session is Z6's own
  09-17 tape, and 09-18 takes its prior value area and prior extremes from it. Premises 10 and 11
  (plan:560-561) put that tape at about 1,859 ESZ6 and 1,324 NQZ6 contracts for the day.

Both sentences of the plan can be quoted for either. The L2e leg recorded the contract filter
(`l2e-report.md:251-254`) but not this consequence. It reaches the `prior_va` and
`prior_extremes` kinds on one of about twelve holdout sessions for ES and NQ. I can't tell from
`holdout.md` how many events that day contributed.

## Missing

### X1. No report states the cross-check result that check 6 asks for. Minor, judgement call

Request, check 6 (plan:521): "The parity phase's cross-check reports zero mismatches for every
kind and rule." The script exits 1 on a mismatch before writing (`script:518-524`, called at
`:812`), so a `parity.md` that exists implies zero. But `git grep -i cross` over `parity.md`,
`fit.md` and `holdout.md` at `3b514c8d` returns nothing: the check is met by implication, and a
cold reader of the report can't see it. One printed line would close it.

### X2. Parity prints unmatched stored episodes per CME day, and unmatched replayed as one total. Minor, judgement call

Request (plan:1464-1466): "Report per product: stored in and out of the universe, replayed,
eligible, matched, recall, precision, near matches, unmatched counts per CME day". The Risks
section (plan:1612-1613) says "The per-day unmatched counts exist to show where a miss
concentrates." Shipped: `script:817-820` buckets `unmatched_stored` only; `unmatched_replayed` is
one number at `:863`. For NQ that number is 43 against 2 unmatched stored (`parity.md:298-303`),
so the side the report doesn't break down is the larger one. "Counts" is plural and can be read
as the per-day counts of one side, hence the label.

### X3. `fit.md` doesn't show the fit window ES and NQ were fitted on. Minor

Request, I12 (plan:661): "ES and NQ fit U6 CME days 2026-09-02 to 2026-09-11". Phases text
(plan:1458-1459): each report is "headed with the run time, `git rev-parse HEAD`, the loaded
profile config per product, and the window". The script applies the right windows
(`script:92-96`, `:978`), but the header prints their union (`:994-995`), so `fit.md:5` reads
"2026-09-01T21:00 to 2026-09-17T21:00" for all three products and neither the shorter ES and NQ
window nor the U6 filter appears anywhere in the report. The window was delivered; the statement
of it was not.

**Also checked under Missing, and not missing:** I22's reason names `.env` as well as the
environment, and `_refuses` (`script:1517-1524`) reads `os.environ` only. I22's decision sentence
says "refuses to run while any `VOLUME_PROFILE_` variable is set" and adds the printed config as
the second control, which is in every report. Premise 22 measured no `.env` at the repo root. I
read this as delivered; a stricter reader could file it.

## Unasked

### U1. The R8 signals table is cut at 200 rows without saying so. Minor, inert today

`script:1394` (`rows[:200]`). No decision, leg text or brief asks for a cap; the L2e leg declared
it (`l2e-report.md:316-318`) and said "the count of everything found is printed above each
table". After leg L2i the heading prints the number of signals read (`:1391-1392`), not the number
matched, so a cut table would not show it was cut. Every signals table in `r8-overlap.md` is
empty (`:256-259`, `:285-288`, `:378-381`), so the cap changes nothing in the report as run.

### U2. The scoring module refuses an unknown kind. Minor

`src/booksmart/research/acceptance_scoring.py:161-168` (`_away_side` raises `ValueError`). The leg
says so itself: "behaviour the plan does not ask for", added to keep an imported name in use, with
no test (`l2c-report.md:159-165`).

## Checked and traced (refuted suspicions)

| Suspicion | What I checked | Result |
| --- | --- | --- |
| `--product` and `--out` are unasked | plan:1390-1391, "Arguments" | Asked, with these defaults |
| The bar phase tolerating a missing `fit.json` is unasked (`script:1455`, `:1496`) | L2h brief:354-355 | Asked by the brief |
| D626's exclusion was misread: drop by opened minute, or drop an episode whose life touches a span | D626 amendment (plan:487-488), overflow brief:26 and :153 | The brief wrote "whose minute lies in such a span" and that shipped (`script` `outside_spans`). Two readings exist; the request chose one in writing |
| I20 was misread | plan:669 against DECIDED 05:35Z (plan:436-446) and `script:1292-1308` | Shipped the recorded reading (session-bounded, both stamps one minute on). The literal reading (accepted at or before the WAIT, across sessions) was the one not taken, and DECIDED says so |
| I13 pooling was misread | DECIDED 01:12Z (plan:422-426), `script:665-681` | Shipped as recorded, per member on its own away side |
| I14's floors, medians, 30-decided bar and tie-break | `fit.md:241-352`: GC 138 = 2 x 69, ES 1696 = 8 x 212, NQ 1040 = 8 x 130; the GC session tie at 0.108 went to 138 over 150 | Matches |
| I17 and check 8 | `fit.json` committed in `720eccee` at 05:14:59Z; `holdout.md:3` run at 05:15:39Z and `:237` names `720eccee`; refusal at `script:1199-1203` | Delivered |
| Tuning after the holdout (anti-goal) | `git diff 1ad151fd 3b514c8d -- scripts src`, filtered to constants | Only `MINUTE` was added; grid, windows, distances and floors untouched |
| The anti-goal paths | `git diff --name-only 102db4a3...3b514c8d` over check 10's paths and `score_ledger_output.py` | 0 files |
| Check 1 (S1 touches no test) | `git diff --name-only a887eda0^ a887eda0 -- tests` | 0 files |
| Check 4 (red before green per module) | commit order: `abed7c7f` then `9bd8b111`, `2e506b94` then `9bc32ca1`, `09846b6d` then `f9bd33f3`, `469fa87d` then `e7eeb155` | In order |
| Layer 1 against S1 and S2 | the whole diff of `acceptance.py` and its test file | Matches the plan's text; six tests as listed |
| Extra tests (27 where the plan lists 15, and one for `assemble_bar_sessions`) | plan "at least these"; `l2c-report.md:183-189`, `l2e-report.md:294-300` | Each is a clause of the plan's behaviour text; not unasked |
| `near_matches` fixed inside the L2e leg (`84408328`) | plan:1177-1178, "exactly one minute away" | Asked |
| `MIN_DECIDED`, `TOP_CELLS`, `R8_PREMISE_*`, the NQ 20.5 line, the reclaims column | I14, plan:1476, layer 2 runs step 4, I11, I23 | Each traces |

The five dropped candidates were the D626 reading, I22's `.env`, `MIN_DECIDED`, the bar phase's
missing-fit tolerance, and the widened "arm 0" table (folded into M3).

## Counts and verdict

| List | Count | Of which judgement calls |
| --- | --- | --- |
| Misread | 4 | 1 (M4), plus one sub-point of M3 |
| Missing | 3 | 2 (X1, X2) |
| Unasked | 2 | 0 |

Nothing pending (the bar report, the `Dnnn` row, the full gates, the merge) is shown undeliverable
by the range. M2 changes what the pending bar report will say.

**The range builds what was asked and crosses no anti-goal, but two of its numbers answer a
different reading of the plan than the plan's words support: the `prior_extremes` verdict rests on
the live gates where the fit chose no cell (M1), and the bar tier's 0.9 gate will count every run
and not the runs accepted at 2 and 150 (M2).**

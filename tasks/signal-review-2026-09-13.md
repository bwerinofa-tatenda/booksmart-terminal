# Weekly signal review, 2026-09-13

The second run of the weekend review (D506), with `tasks/signal-review-2026-09-05.md` as the
template. Score every signal the pipeline emitted in the window, diagnose each one on the four
questions, group the failures by mechanism, and put improvement options in front of the operator.

## STATUS

**STATUS:** STOPPED by operator ruling, 2026-09-14 (`tasks/operator-rulings.md`, "the 09-13 signal
review stops"). Last week's signals ran on an image that carried only one of the 09-05 review's
fixes, so diagnosing them is not worth the cost. Scoring, phase 1 and the EP table are committed.
Phase 2 stopped part-way: NQ at 8 of 20 blocks, ES complete at 11, GC never written. No synthesis.
C2, C4 and C5 are withdrawn, not failed. The two script fixes, which next weekend's run needs, are
on main and pushed (`81f79d43`); their plan's close is all that remains.
**LAST UPDATED:** 2026-09-14 10:51:55Z. The script fixes landed and pushed; NEXT points at their
plan's close. Earlier: 05:44:24Z, stopped, the checked per-signal pages committed with that line;
00:19:10Z, EP leg returned, checked, corrected, and committed. 00:11:05Z, phase 2
legs dispatched at `a2059a69`. The reference delta leg returned
on 2026-09-13; its report was committed after a session limit that ran to 00:00Z (`128373c1`).
The phase 1 dispatch stamp
of 19:40Z was typed rather than pasted: the dossier leg ran 626 s and had returned by 19:43:38Z, so
the legs went out at about 19:33Z.
**DONE:**
- The two script fixes (D567, D568) landed on main and are pushed: `61ecb9fb` red, `71212a7f`
  green, `b65771ff`, `8aef2cbf` and `3aff7d72` after them, origin/main at `81f79d43`. Record:
  `tasks/signal-review-script-fixes-2026-09-14.md`.
- Phase 2 NQ and ES legs (§6), stopped and committed with this line as partial records, each page
  headed by a stop note. `per-signal-nq.md`: 8 of 20 blocks (490, 491, 492, 493, 500, 501, 507,
  509). `per-signal-es.md`: all 11 ES blocks; the leg wrote no GC page. This session re-derived
  every block from `scores.json`, `capture.json` and the dossier digests, and **the Sonnet legs had
  errors in every block**: target R assumed 1/2/3 where the price gives otherwise (491, 493 and 507 among them),
  `net` summed with P4 when it excludes P3 and P4, `complete` described as every horizon when it
  is the 1440-minute window, and live stamps left out. All were corrected before commit. Both pages
  pass `scripts/vale_changed.py`.
- Phase 2 EP leg (§6): `docs/signal-review/2026-09-13/per-emission.md`, committed with this line.
  15 rows in `generated_at` order, the cohort copied from `scores.md` §3, counts, caveat 1. Checked
  against `scores.md` §3: race 60, race 240, level, and MFE and MAE in T3 units agree on all 15
  rows. Lag recomputed by this session from the dossiers (`confirming_at` to `generated_at`): all
  15 agree. Burst re-derived from the seconds: all 15 agree. **One error, corrected before commit**
  and noted on the page: `side first at 240` read `yes` on the four SHORT rows whose race went UP
  (510, 511, 512, 524). Corrected, the total is 6 of 15, equal to the cohort's 40%; the leg's
  version gave 10 of 15. The leg reported no missing source and no disagreement.
- Reference delta leg (§6): `docs/signal-review/2026-09-13/pipeline-reference-delta.md`,
  `128373c1`. 96 cited facts from the 09-05 reference re-checked at `a9698f44`: unchanged 67,
  moved 27, changed 2, removed 0. The two changes are both lifecycle: `check_signal_levels` now
  closes a signal whose ladder is fully hit (`4af71ce2`, the green half of D519), and
  `rehydrate_active_signals` closes a complete ladder instead of restoring it (`be696087`, no
  D-number in its message). 14 commits on the path, 8 live
  and 6 offline research; `563760be` (Telegram routing) excluded. Templates have zero diff. This
  session fixed 20 Vale alerts in the leg's prose (headings, ellipses, one spaced dash); no fact
  changed.
- Prior findings leg (§6): `docs/signal-review/2026-09-13/prior-findings.md`, committed with this
  line. 59 rows: classes A to K, O1 to O10, 16 ledger entries (8.40 to 8.62), 22 decision rows
  (D506 to D566). By status: applied 15, measured-only 15, deferred 13, rejected 6,
  adopted-not-built 5, recorded-no-action 3, no ruling found 2 (B and O5). All 43 cited shas
  resolved against `a9698f44`.
- Dossier leg (§6 row 1): `docs/signal-review/2026-09-13/dossier-report.md` and `dossier-index.md`,
  committed with this line; 49 JSON dossiers written and untracked (`.gitignore:495`). Join routes:
  `payload.specialist_panel_id` 34, `directive.panel_id` 15. The 15 EP emissions are the only rows
  with no attempt and no events. No `config/` or `skills/` commit fell inside the window (last touch
  `563760be`, 2026-09-05 23:37:52Z), which closes the first OPEN item for committed edits.
- Operator go-ahead registered in `tasks/operator-rulings.md` ("three pieces of work start while
  the deploy waits"), `6054162c`.
- Population measured (§2).
- Scoring run (§3): `docs/signal-review/2026-09-13/scores.md` and `capture.md`, committed with
  this file. Both scripts exited 0; the signal run took 1 s, the capture run 2 s. The JSON twins are gitignored
  (`.gitignore:496`) and can be regenerated with the same commands.
- Completeness probe (§7.1): `complete = no` on every constructed row comes from scheduled
  closures, not tape holes. It changes no constructed verdict this week and one EP race.
**NEXT:** nothing runs for this review. It waits on the close of
`tasks/signal-review-script-fixes-2026-09-14.md`, which waits on the operator's check 5 ruling; when
that plan reads CLOSED, set this file's STATUS to CLOSED. The phase 2 legs in §6 are dead and are
not re-dispatched.
**DECIDED:**
- **Stopped, by operator ruling (2026-09-14).** No NQ or GC re-dispatch, no synthesis. The measured
  premise is in the ruling: of the 09-05 accepted fixes only F (D519, D525, D526) is an ancestor
  of `a9698f44`; D556 and D548 reached only `4063a247`; O3 and O9 have no commit.
- **Carried forward to the 2026-09-19/20 review**, as observations to test on the new image, not
  findings:
  1. Live STOP_HIT and TARGET_HIT stamps trail the tape minute by 5 to 42 minutes on most rows
     checked: ES 496 +5, 495 +8, 523 T1 +24, 525 +32, 502 T1 +37; NQ 509 +9, 507 +11, 500 +20, 501
     +42, +20 and +40.
  2. 504: `signals.confidence` reads MEDIUM while the digest's `final_tier` reads LOW.
  3. 507: the tape touches T3 at 14:11 and live records no TARGET_HIT[2] before its 14:29:00
     STOP_HIT; `scores.md` §4 prints the reason as "unexplained".
  4. Assembly: compute target R from the prices, `net` excludes P3 and P4 while
     `counterfactual_net` includes them, and `complete` is the 1440-minute window. A Sonnet assembly
     leg missed each of these on every block, so next weekend's assembly goes to a stronger model or
     a script, not to Sonnet.
  5. O3 and O9 are still unbuilt, so next weekend's week is only partly on fixed code.
- **Proposed to the operator, not ruled:** a D506 amendment so that a review whose previous
  accepted fixes have not deployed before the window opens scores the week and stops.
- **Boundary: `generated_at > 2026-09-07T06:28:59Z`, the creation time of the image live for the
  whole population.** This is an assumption. The rule in D506 names the last deploy that shipped
  signal or brief changes, which is the `2026-09-12T19:14:21Z` image, and no signal has been
  generated since then (§2), so the rule read literally leaves nothing to review. Every one of the
  49 signals came from one image, so the week is one code version. It can be corrected in one line.
- Both populations are reviewed as in 09-05: the 34 constructed signals get the four questions,
  and the 15 `EP` emissions get a tape-scored direction and a line per row.
- Outcome is measured on the tape. The live record is a cross-check, and where the two disagree
  that is a finding.
- **Two defects in the scoring scripts are fixed after the redeploy, not now.** Both live in paths
  the image ships (`src/booksmart/research/`, `scripts/`), and the redeploy's suite coverage holds
  only while those paths stay unchanged since `46a975ec`
  (`tasks/deploy-2026-09-12-live-gap.md`, NEXT (2)). Neither changes a number the diagnosis reads
  this week (§7.1, §7.2). Owner: this session. Trigger: `DEPLOY FREEZE OFF`, or the operator
  holding the deploy to Monday. Each fix goes red first and gets a `Dnnn` row. The implementation
  goes to Cline GLM per `AGENTS.md`.
  1. `_window_complete` counts wall-clock minutes, so it treats a scheduled closure as missing tape
     (§7.1).
  2. Both scripts hardcode `2026-09-05` in the page title (§7.2).
- Model routing is the 09-05 routing, less what was retired on 2026-09-12. Scoring is
  script-only this week because the modules exist. Dossiers, reference and assembly go to Sonnet,
  synthesis to Opus. A Fable leg is asked for first
  (`tasks/operator-rulings.md`, 2026-09-13).
- **Prior findings move from Haiku to Sonnet (19:40Z).** This week's prior set is the 09-05
  classes A to K, options O1 to O10, ledger 8.40 to 8.62, and decision rows D506 to D566, several
  over 20,000 characters. Each item also needs a `git merge-base --is-ancestor` check against the
  image's commit. The synthesis labels new against prior from this table, so an extraction error
  there becomes a wrong label.
- **The reference leg writes a delta, not a second reference.** The 09-05 reference cites
  `2aa86bea`. This week's image was built from `a9698f44` (D527; nothing uncommitted reached it),
  and `git rev-list --count 2aa86bea..a9698f44 -- src/booksmart/signals src/booksmart/ai
  src/booksmart/main.py` is 8. So the leg re-checks each 09-05 fact at `a9698f44` and adds what
  those commits introduced.
- **Phase 2 legs report measurements and assign no failure class (00:11Z).** In 09-05 the assembly
  legs wrote a `classes` field into each block heading. This week the four answers are stated in
  measured terms only, and classes, causes and options go to the Opus synthesis leg, which is the
  routing above applied as written: a class is a judgment, and the synthesis leg would otherwise
  inherit a Sonnet guess as evidence. The brief is tracked at
  `tasks/signal-review-2026-09-13-assembly-brief.md` rather than left in the scratchpad, so a
  resume can read what the legs were told.
- **Burst, for the `EP` table: other ids on the same product within 15 minutes of `generated_at`,
  either side.** The 09-05 page has a burst column but no written rule. This rule reproduces every
  09-05 burst cell checked by eye (450 and 453 at 14 minutes apart are a burst; 430 and 432 at 19
  are not), but that is a consistency check over one page, not a recovered definition.
**OPEN:**
- Uncommitted edits to the `config/` and `skills/` mounts inside the window can't be measured from
  git. Committed edits are measured and there were none (DONE, dossier leg), so "one code version"
  holds for everything git can see. The dossier report labels the 2026-09-09 15:48:06Z host boot as a
  missed probe tick rather than a restart; a host boot restarts every container, so synthesis should
  read it as a third process start.
- `scripts/tape_coverage.py` reads 162% coverage on 2026-09-07 (389 bars against an expected 240
  per product). That was Labor Day, so the schedule under-counts the holiday session. No signal
  falls on that day and it is outside this review. It is recorded here so a later reader of the
  table doesn't take it for a tape fault.

## 1. The ask

The standing weekend review, D506. It is the operator's ask of 2026-09-05, recorded verbatim in
substance in `tasks/signal-review-2026-09-05.md` §1: the four questions per signal, deep diagnosis
first, then improvements (simplifications count), token-efficient routing. The second ask applies
too: how much of the move each signal captured beyond its last target, and whether better targets
were available when the signal was generated.

## 2. Population, measured 2026-09-13

All queries go through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql`.

| fact | value |
| --- | --- |
| Boundary | `generated_at > '2026-09-07T06:28:59Z'` |
| Rows after the `2026-09-12T19:14:21Z` image | **0** |
| `booksmart_data.signals` rows | **49**: ES 23, NQ 20, GC 6 |
| Constructed signals | **34**: ES 11, NQ 20, GC 3. First `09-08 05:10Z` (NQ), last `09-11 06:10Z` (NQ) |
| `EP` emissions (`payload.episode_emission = true`) | **15**: ES 12, GC 3, NQ 0 |
| Tier of the 34 (`confidence`) | LOW 28, MEDIUM 6 |
| Live status of the 34 (`payload.status`) | INVALIDATED 31, CLOSED 3 |
| `signal_events` in window (`ts`) | STOP_HIT 31 on 31 signals; TARGET_HIT index 0: 10, index 1: 4, index 2: 3 |
| `signal_attempts` in window | NO_SIGNAL 1,335, SKIPPED 45, EMITTED 40 |
| The 40 EMITTED against 34 | 34 with `suppressed_duplicate` false and 6 with it true; zero orphans on `(signal_id, instrument)` |
| Last attempt | `2026-09-11 20:50:00Z`, the Friday close |
| Tape coverage, 09-08 to 09-11 | 99.9% to 100.1% per product per day (`scripts/tape_coverage.py --since 2026-09-07 --until 2026-09-12`) |

Shapes visible before diagnosis, to be tested rather than assumed:

- **NQ overnight LONG clusters, all stopped.** 513 to 517 on 09-10, 00:10 to 01:00Z; then
  526 to 528 on 09-10, 23:10 to 23:50Z. 529, the next signal at 09-11 00:00Z, reached T3
  and then ran 134 R on the day.
- **Stops of a few ticks.** R is 0.30 on 506 (GC), 1.25 on 503 (ES) and 1.50 on 493 (NQ), so every
  figure in R on those rows is inflated. 506 reads 322 R of adverse excursion at 24 hours.
- **The live record disagrees on three rows** (`agree = no`): 503, 506, and 507.

## 3. Method

Same as `tasks/signal-review-2026-09-05.md` §3. The modules and scripts built there do the work. Commands,
run from the repo root in PowerShell with `$env:PYTHONPATH='src'` and
`$env:PYTHONIOENCODING='utf-8'`:

```powershell
cmd /c "python scripts\score_week_signals.py --since 2026-09-07T06:28:59Z --json docs\signal-review\2026-09-13\scores.json > docs\signal-review\2026-09-13\scores.md"
python scripts\score_week_capture.py --since 2026-09-07T06:28:59Z --json docs\signal-review\2026-09-13\capture.json --out docs\signal-review\2026-09-13\capture.md
```

Headline figures, off the generated pages:

| measure | value |
| --- | --- |
| T1 verdicts, 34 constructed | HIT_BEFORE_STOP 12 and STOP_FIRST 22; no row AMBIGUOUS or UNSCORABLE |
| T1 first / T3 first / stop first | 35% / 18% / 65% |
| By product, T1 first | ES 45% (11), GC 67% (3), NQ 25% (20) |
| By side, T1 first | LONG 28% (25), SHORT 56% (9) |
| By tier, T1 first | LOW 25% (28), MEDIUM 83% (6) |
| Reached mechanical T3 before the stop | 6 |
| Beyond the last target, before the stop | 27 rows measured, sum 72.78 R, median 1.41 R |
| Beyond the last target, whole day | sum 654.87 R, median 4.07 R; NQ carries 544.77 |
| Mechanical ladder | 17.01 R over 34, 0.50 R per signal |
| Mechanical plus a key-level fourth rung | 27.54 R, 0.81 R per signal |
| Candidates past T3 that the tape reached before the stop | 2 rows (501, 529); 1 of them a named key level (529 `put_wall`) |
| Rows with no bar before the stop | 7: 490, 492, 493, 495, 496, 500, 528 |

## 4. Completion criteria

- **C1.** Every one of the 49 rows has a tape verdict or an explicit UNSCORABLE reason, in
  `docs/signal-review/2026-09-13/scores.md`, reproducible by the §3 command. **Met** at this
  file's commit. EP 512's 60-minute race is UNSCORABLE because of §7.1.
- **C2.** Every one of the 34 constructed signals has a dossier and a written answer to the four
  questions.
- **C3.** The 15 `EP` emissions have a cohort score and a line per row.
- **C4.** A synthesis with failure classes and counts, each marked new or prior against the 09-05
  classes A to K.
- **C5.** An options section with tradeoffs, and no pipeline code change applied.
- **C6.** Every constructed signal has a beyond-last-target figure and the levels available at
  generation, in `docs/signal-review/2026-09-13/capture.md`. **Met** at this file's commit.
- **Gates** for the two script fixes: red first, `PYTHONPATH=src python -m pytest tests/research
  tests/scripts -q`, `python -m ruff check --no-cache src scripts tests`, and a mutation pass at the
  seam (the verdict, not the named line).

## 5. Where the record goes

Reports under `docs/signal-review/2026-09-13/`, tracked by `.gitignore:485`; JSON and dossiers stay
untracked. Market facts go to `docs/market-dynamics-ledger.md`. A `Dnnn` row for each script fix.
Rulings go to `tasks/operator-rulings.md` in the turn they're given.

## 6. Dispatch log

Each leg gets its report path, the commit it reads, its scope, and the one `ls` command that shows
whether it left anything behind, logged in the turn it goes out.

Phase 1, three legs dispatched 2026-09-13 at 19:40Z in one turn, in the background from the session
that owns this file. They read the commit that carries this table (`tasks(signal-review): dispatch
the phase 1 legs`). Code facts cite `a9698f44`, the commit the week's image was built from. No leg
commits: this session commits the reports. The D563 plan review (`opus-reviewer`) was running at
the same time, so a 429 on any leg is a re-dispatch with the same row.

| leg | model | report path | scope | left anything behind? |
| --- | --- | --- | --- | --- |
| dossiers | Sonnet | `docs/signal-review/2026-09-13/dossier-report.md` | run `scripts/signal_review_dossiers.py --since 2026-09-07T06:28:59Z` into `dossiers/` (49 JSON); `dossier-index.md` in the 09-05 columns, built by a scratchpad script; join-route tallies; the OPEN item, which `config/` and `skills/` commits fell inside the window and the first measured process start after each | `ls docs/signal-review/2026-09-13/dossier-report.md docs/signal-review/2026-09-13/dossier-index.md docs/signal-review/2026-09-13/dossiers` |
| reference delta (returned; committed 09-14) | Sonnet | `docs/signal-review/2026-09-13/pipeline-reference-delta.md` | every fact in `docs/signal-review/2026-09-05/pipeline-reference.md` re-checked at `a9698f44` (unchanged, changed, or removed, with new `file:line`); what `2aa86bea..a9698f44` added on the signal path; facts only | `ls docs/signal-review/2026-09-13/pipeline-reference-delta.md` |
| prior findings | Sonnet | `docs/signal-review/2026-09-13/prior-findings.md` | one row per 09-05 class A to K, option O1 to O10, ledger 8.40 to 8.62 entry, and signal-path decision row D506 to D566: finding, status, implementing commit, whether it is an ancestor of `a9698f44`, citation; no predictions | `ls docs/signal-review/2026-09-13/prior-findings.md` |

Phase 2 assembly, three legs dispatched 2026-09-14 at about 00:12Z in one turn, in the background
from the session that owns this file. Each reads `tasks/signal-review-2026-09-13-assembly-brief.md`
at the commit that carries these rows (`tasks(signal-review): dispatch the phase 2 legs`), and the
sources it names: `scores.md` and `capture.md` from `780af280`, `dossier-index.md` from
`9d464c0d`, and the untracked dossier JSON through a scratchpad extraction script. Each writes only
its own files and none commits. The D563 plan review (`opus-reviewer`) is running at the same
time, so a 429 on any leg is a re-dispatch with the same row.

| leg | model | report path | scope | left anything behind? |
| --- | --- | --- | --- | --- |
| assemble NQ | Sonnet | `docs/signal-review/2026-09-13/per-signal-nq.md` | 20 constructed blocks: 490, 491, 492, 493, 500, 501, 507, 509, 513, 514, 515, 516, 517, 518, 519, 526, 527, 528, 529, 532; brief §5 | `ls docs/signal-review/2026-09-13/per-signal-nq.md` |
| assemble ES and GC | Sonnet | `docs/signal-review/2026-09-13/per-signal-es.md`, `per-signal-gc.md` | 11 ES blocks (494, 495, 496, 502, 503, 504, 505, 520, 521, 523, 525) and 3 GC blocks (506, 508, 522); brief §5 | `ls docs/signal-review/2026-09-13/per-signal-es.md docs/signal-review/2026-09-13/per-signal-gc.md` |
| assemble EP | Sonnet | `docs/signal-review/2026-09-13/per-emission.md` | the 15-row `EP` table (497, 498, 499, 510, 511, 512, 524, 530, 531, 533, 534, 535, 536, 537, 538), the copied cohort, and the counts; brief §6 | `ls docs/signal-review/2026-09-13/per-emission.md` |

## 7. Probes

### 7.1 `complete = no` on every constructed row

The symptom: the `complete` column in `scores.md` §1 reads `no` on 34 of 34 rows. It read `no` on
45 of 45 in `docs/signal-review/2026-09-05/scores.md` too, and that review didn't flag it.

| claim | label | evidence | date |
| --- | --- | --- | --- |
| `complete` is `no` on 34 of 34 rows this week and 45 of 45 in the 09-05 run | measured | column 16 of each `\| id \| prod \| side \|` row parsed in PowerShell from both `scores.md` files | 2026-09-13 |
| The tape is complete across the window | measured | `tape_coverage.py --since 2026-09-07 --until 2026-09-12`: 99.9% to 100.1% per product per trading day | 2026-09-13 |
| Scheduled closures leave no bars | measured | 09-09, 20:14 to 20:31Z: ES and NQ 3 bars each; 21:00 to 22:00Z: ES and NQ 0, GC 1 | 2026-09-13 |
| ES and NQ halt 16:15 to 16:30 ET daily, and all three products break 17:00 to 18:00 ET | mechanism | `products/es.py:76-77`, `products/nq.py:74-75`, `products/gc.py:59` | 2026-09-13 |
| `_window_complete` requires consecutive bars and a count equal to the wall-clock minutes in `(at, at + horizon]` | mechanism | `src/booksmart/research/episode_outcomes.py:178-184` | 2026-09-13 |
| So every 1,440-minute window crosses a closure and reads incomplete | mechanism | follows from the two rows above; a 24-hour window always contains the 17:00 ET break | 2026-09-13 |
| A touch stands whatever `window_complete` says; only an untouched race becomes UNSCORABLE | mechanism | `signal_outcomes.py:122-133`, `episode_outcomes.py:231-243` | 2026-09-13 |
| No constructed verdict changes this week | measured | `scores.md` §2: 34 decided of 34 | 2026-09-13 |
| One EP race changes: 512 at 60 minutes | measured | `scores.md` §3: generated 20:01Z, window to 21:01Z crosses the 21:00Z break, `race 60` UNSCORABLE | 2026-09-13 |

The fix is schedule-aware counting: expected bars equal the minutes the product's
`MarketHoursSpec` says are open in the interval, the same denominator `tape_coverage.py` reads.
A real hole inside open hours still fails the check. The episode follow-through scorer shares
`_window_complete`, and its control drops incomplete windows symmetrically
(`tasks/episodes-followthrough-2026-09-12.md` premises), so the fix widens both sides equally
there. The red test and the control arm are part of the fix plan.

### 7.2 Page titles read 2026-09-05

`scripts/score_week_signals.py:785` and `scripts/score_week_capture.py:611` hardcode the date in
the H1. Both pages this week are titled "2026-09-05" while their second line names the true
`--since`. Cosmetic, and it misdates a record. The fix derives the title from the run.

# `BOOK-1` checks: data, value, and integration

## STATUS

- **STATUS:** census done and all four deliverables closed; section 8 recommended route A, and on
  2026-09-25 the operator went with that recommendation (D298, `tasks/operator-rulings.md`). The
  earlier go of 2026-09-25 reached the census and this file's recommendation only. Route A is
  product code, so its build still needs a go in words.
- **LAST UPDATED:** 2026-09-28T04:44:34Z, route A's planner re-dispatched (NEXT).
- **DONE:**
  - `ef304a11`: the operator's ruling of 2026-09-24 recorded in `tasks/operator-rulings.md`.
  - `d888d366`: D599, the orphaned-query cancel taken while measuring premises P1 to P5.
  - `6ecbb983`: this file, and the register update that points at it.
  - `9ae877ee`: the revision for the corrected P10, P31 to P37, and the timing ruling, with the
    register's matching corrections.
  - The commit after `9ae877ee`: the 30-minute slots from the timing ruling's addendum.
  - `752f1901`: the 2026-09-25 go, and the R3 and R7 answers, in the rulings register.
  - `5d932a23`: R3 and R7 applied to the VP design and plan files.
  - `7b1ade8a`: the CONTRACT frozen, P38 to P42, the census brief `tasks/book1-census-brief.md`,
    and `.claude/agents/opus-implementer.md`.
  - `6d4368e0`: the implementer dispatch logged.
  - The commit that carries this line: deliverable 3, `tasks/book1-author-events-2026.csv`, 9 rows,
    all ES because the posts are ES only. Built by reading every June to September 2026 line that
    matches `book1_overlap.py`'s failed-auction pattern (51 lines) and its context. A row is kept
    only where the author narrates a failed auction at one of the census's references; the author's
    own plan levels (Smashlevel, UT, DT), balance, value and Initial Balance edges are left out, and
    one event told in a daily and a weekly post is one row.
  - The implementer leg, on branch `book1-census`: `e4a5cd43` (report), `1ee2c641` (red, 64
    tests failing on `NotImplementedError`), `e49df7e3` (green, 64 passed), `52f0c053` (the
    mutation table and two tests that kill the pass-1 survivors, 66 passed). The first dispatch was
    killed by Claude Code on low host memory and continued from `1ee2c641` after the operator
    freed memory.
  - Full suite from the worktree at `52f0c053`: `8407 passed, 1 skipped, 26 deselected` in 291 s;
    `ruff check --no-cache src scripts tests`: `All checks passed!`.
  - `19a36cbd`: `book1-census` merged into `main` with `--no-ff`, so the cited shas stay valid.
  - **Mutation list** (the CONTRACT's check): 33 mutants, every section 12 guard at least once plus
    five extra rows, each killed by a named test and reverted, no survivor in the final pass on 66
    tests. The table is `tasks/book1-census-legs/impl-report.md`, "Mutation table".
  - `7274d856`: the merge and the run logged.
  - The commit that carries this line: the census run, read-only, from `main` at `7274d856`
    (`$env:PYTHONPATH="src"; python scripts/failed_auction_census.py`, exit 0, 45 s by the script's
    clock and 50 s by the shell's, every query under `statement_timeout` 2min as the results page
    records), with `tasks/book1-census-results.md` and `tasks/book1-census-events.csv`; section 8,
    the verdict, which closes deliverable 4; and ledger entry 8.71.
- **NEXT:** RUNNING since 2026-09-28T04:44:34Z, the fourth planner run (`opus-planner-xhigh`, fresh):
  the third stopped on a usage limit and its file is committed at `2ac723a5` with the CONTRACT,
  52 premises and D1 to D33. This run reads `main` at `2ac723a5`, writes only the missing Steps,
  operator questions and Risks into `tasks/book1-route-a-plan-2026-09-27.md`, simulates the
  Steps in a scratch tree, and doesn't commit. Check: `git diff --stat --
  tasks/book1-route-a-plan-2026-09-27.md` and the file's STATUS line. The operator said
  "continue" to this just before. The first dispatch, for the record: `opus-planner-xhigh`
  wrote route A's plan from 2026-09-27T17:11Z, from
  section 8, as row 14 of `tasks/priority-order-2026-09-25.md` under the operator's "continue down
  the list" (my reading that it reaches row 14's plan, D298). Report path
  `tasks/book1-route-a-plan-2026-09-27.md`; it reads `main` at `56cfc7aa` (this line first named `a74ecb5f`, which is not the revision the planner was given); scope is the plan only,
  no product code, no database write; check with `ls tasks/book1-route-a-plan-2026-09-27.md`. The
  plan proposes the card text and the stop and target geometry (DIR-4, OPS-2), which come back to
  the operator, and the build needs a go in words after that.
- **DECIDED:**
  - Checks, not a screen. Under the 2026-09-24 ruling, outcome figures here are integration
    parameters and ES-to-GC transfer information. They are never a pass or fail on the concept.
  - Integration route B is the recommendation (section 5), with the census deciding between B and A
    by the rule fixed in section 5 before it runs.
  - The census reads `public.minute_bars` and picks the contract per trading day by volume, not
    `research.fm_bars` and not `research.front_month` (P6 to P9).
  - GC gets both reference windows, 09:30 to 16:00 and 08:20 to 13:30 ET, and the census picks one
    by the rule in section 5.
  - **Revised the same day, after the timing ruling reached this session.** Checking where the cash
    session is defined showed that P10 was wrong: a live provider already reads reference windows
    from `minute_bars` (P31 to P33) and a tested research function already computes the prior RTH
    extremes (P10). So route B's references are three new windows in that provider, not a new module
    (section 3), and option C is partly today's design (section 4).
  - Timing enters as a parameter: five time buckets named in section 5, before any number exists,
    and a firing-hours rule that can narrow the hours and never rejects the concept. The ruling's
    30-minute slots are the detail under the buckets: tested as one question first, reported, and
    never used to set the hours here, since a standout slot needs a holdout this census lacks.
  - **Review need check:** no review. The census is read-only investigation code whose guards are
    mutation-pinned (section 6), which is the case the 2026-09-23 ruling exempts. A product change
    on a go gets its own need check.
  - **Implementer:** `opus-implementer`, Opus 5.5 at medium, by the operator's 2026-09-25 ruling
    for this task in place of DeepSeek. It gets no database access; the census runs from the main
    tree after a merge, because `.env.prod` lives only there.
  - **Working choices in the brief**, mine, taken so the census has one reading:
    - zone width is the median stored `confirmation_band_ticks` (P39): ES 16, GC 20, NQ 60 ticks;
    - the primary penetration is the stored gate (P39); 1 tick, twice the gate and the break band
      are separate runs for the penetration table only;
    - a probe starts only from inside, and a reference pushed through and held is re-armed only by a
      close back inside, so one push isn't counted twice;
    - the event is known at the reclaim bar's close: joins read from there, while the bucket, the
      slot and the excursion reference read the reclaim bar;
    - the defending absorption window runs from the probe bar to 300 s after the reclaim close, the
      detector's confirmation reach;
    - the stored promoted share is promoted over reclaimed (P40); the absorption-only share is
      reported beside it;
    - clustered standard errors are CR1 by trading day, and a bucket with fewer than two dates stays
      in; the permutation is seeded (20260925).
  - **The implementer's six open readings are accepted** (`tasks/book1-census-legs/impl-report.md`,
    "Open items"): the state after a bar is whether its close is strictly inside; the prior RTH and
    pit must come from the latest calendar cash date or are None; shipping is read per reference
    name (per window gives the same answer, since all eight ship either way); the outcome window
    reads the day's contract only; 17:00 to 18:00 ET counts as after the close; the slot statistic
    is None under two tested slots.
- **OPEN:**
  - ✅ Route A, chosen 2026-09-25 (my recommendation, D298). Its build still needs a go in words.
  - Timing candidates, scored only on sessions after 2026-09-24: the ES weekly run (positive W24 to
    W32, negative in six of seven weeks since) and GC's slots 29 and 41 (section 8). Trigger: route
    A's go, whose weekly D506 review carries them, or the next BOOK-1 discovery round.
  - Target and stop geometry (DIR-4, OPS-2) and any card text are the operator's. Route A's plan
    proposes them and shows them there.
  - The Tower desk's breakout replay (`tasks/tower-autodesk-2026-09-23.md:292`, another session's
    file) plans its own failed-break definition from minute bars. One definition should serve both;
    section 7 says how.

## CONTRACT

**FROZEN:** 2026-09-25

**Deliverables:**

1. `scripts/failed_auction_census.py` and `tests/scripts/test_failed_auction_census.py`, read-only
   against production, as specified in section 6.
2. `tasks/book1-census-results.md`: the census tables, and the census events as
   `tasks/book1-census-events.csv`.
3. `tasks/book1-author-events-2026.csv`: the author's failed auctions at named session references,
   June to September 2026, read by hand from the posts.
4. This file's three checks closed: section 5's decision rules applied to the census, and the
   verdict written as a recommendation for the operator's go on route A, route B, or neither.

**Checks that decide done:**

- `$env:PYTHONPATH="src"; python -m pytest tests/scripts/test_failed_auction_census.py -q` passes,
  and the full suite `python -m pytest tests -q` shows no new failure.
- `python -m ruff check --no-cache src scripts tests` exits 0.
- Every guard in section 6's list has had a mutant applied, killed by a named test, and reverted,
  and the list is in STATUS.
- The census run is recorded with its commit, its wall time and every query bounded by
  `statement_timeout`.

**Anti-goals:**

- No product code: nothing under `src/`, `config/`, `skills/`, `frontend/`, `services/`, `alembic/`,
  compose or `deploy/`.
- No pass or fail on edge, and no holdout. The one statistical bar is section 5's firing-hours rule,
  which can narrow the hours and never rejects the concept.
- No database writes and no schema.
- No second failed-break definition beside the Tower replay's (section 7).
- Not the value-area half (VP R6), not DIR-1's targets, not a VIX series.
- No geometry and no card text.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | ES and NQ `minute_bars` before June 2026 are thin: median RTH bars per trading day are ES 60, 139 and 203 in March, April and May, and NQ 16, 157 and 228, against 390 in a full session | measured | `book1_coverage.sql` (scratchpad) over `public.minute_bars` since 2026-02-12, the highest-volume contract per product per weekday, trading day = (ET + 6 h) date | 2026-09-24T03:30:39Z |
| P2 | From June, ES and NQ carry full sessions: median 390 RTH and 929 or 930 overnight bars a day; full-RTH days June to September are ES 17, 19, 21, 16 and NQ 17, 20, 21, 16 | measured | same query | 2026-09-24T03:30:39Z |
| P3 | GC carries full sessions from April: median 390 RTH, 929 overnight and 310 pit bars; full-RTH days April to September are 21, 20, 21, 18, 21, 16 | measured | same query | 2026-09-24T03:30:39Z |
| P4 | Bid and ask volume is populated on every ES and NQ bar in every month, and on GC in every month from April except July (0.957 of days' bars) | measured | same query, `ba` column | 2026-09-24T03:30:39Z |
| P5 | The RTH p10 is 0 in September on all three products; 16 of 18 September trading days have a full RTH session | measured | same query | 2026-09-24T03:30:39Z |
| P6 | Which two September days are short is not known | not measured, and it matters | the census reports it (section 6, step 1) | 2026-09-24 |
| P7 | `research.fm_bars` is a view over `minute_bars_pre0037` where `source = 'history'` and ends 2026-08-20: ES 41,912 rows over 51 days, GC 121,960 over 122, NQ 45,037 over 52 | measured | `pg_class.relkind` and a count by product | 2026-09-24 |
| P8 | `fm_bars` holds fewer ES bars per day (about 822) than a full session in `minute_bars` (about 1,320) | measured | P2, P7 | 2026-09-24 |
| P9 | `research.front_month` gives ESU6 and NQU6 the span 2026-06-15 to 2026-12-31, so it doesn't see the September roll | measured | `select * from research.front_month` | 2026-09-24T03:23:42Z |
| P10 | The prior RTH extremes already exist as a tested research function: `research/signal_capture.py` `prior_cash_session_extremes`, 09:30 to 16:00 ET from module constants, used by `scripts/score_week_capture.py` and tested in `tests/research/test_signal_capture.py`. **Corrected 2026-09-24.** The first version read *"No RTH, overnight or weekly high or low exists as an identifier in `src/`"*; its grep pattern missed both this function and P31 | measured | Grep of `src/`, `scripts/` and `tests/` for `prior_cash_session_extremes` | 2026-09-24 |
| P11 | STOP_RUN_RECLAIM opens a candidate only from `on_sweep`, on a BROKEN outcome at a level with a support or resistance role, past a penetration of `max(1, 0.05 × near_max_ticks)` ticks | mechanism | `episodes/detectors/stop_run_reclaim.py` `on_sweep`, `PENETRATION_FRACTION` | 2026-09-24 |
| P12 | It reclaims on a completed minute bar closing back through the level within 3 bars and 600 s, and promotes only when a DEFENDED_LEVEL or ABSORPTION marker, or an absorption on the defending side, lands within the zone width by 300 s after the reclaim. Without one it expires | mechanism | same file, `on_bar`, `_confirm`, `_expire`, `RECLAIM_WINDOW_BARS`, `RECLAIM_WINDOW_S`, `CONFIRMATION_DEADLINE_S` | 2026-09-24 |
| P13 | The runner reaches `stop_run_reclaim.on_sweep` only for a sweep matching a grid level | mechanism | `episodes/runner.py` `on_sweep` | 2026-09-24 |
| P14 | The runner builds its own minute from trades and keeps only the close, which it feeds to `stop_run_reclaim.on_bar` | mechanism | `episodes/runner.py` `on_trade`, `_close_minute` | 2026-09-24 |
| P15 | `sweep_events` since 2026-08-26: ES 7, GC 64, NQ 3, against totals of 543, 971, and 390 | measured | count by product | 2026-09-24T03:28:45Z |
| P16 | STOP_RUN_RECLAIM episodes since 2026-08-25: ES 7 (3 promoted), GC 46 (16), NQ 2 (1). BREAK_ACCEPT: ES 501 (301), GC 650 (359), NQ 502 (285) | measured | `public.pattern_episodes` by type and verdict | 2026-09-24T03:23:42Z |
| P17 | Of 365 signals since 2026-08-05, 96 are episode emissions and 1 carries a STOP_RUN trigger | measured | `booksmart_data.signals` by `signal_code` and `trigger` | 2026-09-24T03:28:45Z |
| P18 | The ledger weights STOP_RUN_RECLAIM at 0.10, and emission is armed in all three templates at conviction thresholds ES 0.40, GC 0.36, NQ 0.32 | mechanism | `episodes/ledger.py` `LedgerConfig.weight_stop_run_reclaim`; `config/templates/es-draft.yaml:185-186`, `gc-default.yaml:153-154`, `nq-draft.yaml:193-194` | 2026-09-24 |
| P19 | BREAK_ACCEPT files nothing into the ledger: `file_break_accept` defaults False and no template sets it | mechanism | `episodes/ledger.py:99` and `:551`; Grep of `config/templates` for `file_break_accept` returned 0 | 2026-09-24 |
| P20 | An episode emission carries no entry, stop, or target | mechanism | `signals/episode_emission.py` `EpisodeEmission` | 2026-09-24 |
| P21 | `classify_liquidity` reads a realized break as CONTINUATION on the break's side and has no reclaim test | mechanism | `ai/mech_dimensions.py` `classify_liquidity`, `_realized_break` | 2026-09-24 |
| P22 | Directive rule R7 caps a fresh sweep into a BREAKOUT at WEAK and blocks continuation; it never fades | mechanism | `ai/mech_directive.py` R7 block | 2026-09-24 |
| P23 | Specialist panels are hourly: median gap 60.0 minutes since 2026-09-01 | measured | gap query over `booksmart_data.staging_specialist_findings` | 2026-09-24T03:25:14Z |
| P24 | A failed auction that resolves inside the hour is seen by at most one panel, after the fact | mechanism | inference from P21 and P23 | 2026-09-24 |
| P25 | The 2026 corpus holds 127 failed-auction sentences: January 15, February 4, March 7, April 11, May 29, June 16, July 17, August 17, September 11 | measured | `D:\vpx-work\book1_overlap.py` | 2026-09-24 |
| P26 | Of those 127, the sentence itself names balance 18, the week 13, overnight 7, the prior day 5, value 1, RTH 0, and nothing 83. Same-sentence naming only, so a lower bound | measured | same script | 2026-09-24 |
| P27 | 181 "LAAF AREA" or "LBAF AREA" labels sit in 48 captures of 2026 | measured | Grep over the 2026 capture files | 2026-09-24 |
| P28 | In capture 2026-08-10, image 1, those labels sit on the author's own plan levels (UT1, SMASHLEVEL, DT1), not on session extremes | observed | `capture/2026-08-10_august-10-2026_img1.png.md:85-87` | 2026-09-24 |
| P29 | Most placed LAAF zones in 2026 are plan zones at the author's own levels, so a detector should take its references as an input rather than hard-code session extremes | inference from P26 to P28, one capture hand-read | none beyond P26 to P28 | 2026-09-24 |
| P30 | The Tower desk plans a breakout replay "led by the failed break" that "defines its own from minute bars" | observed | `tasks/tower-autodesk-2026-09-23.md:292` | 2026-09-24 |
| P31 | A live `HistoricalLevelProvider` builds high and low candidates from `minute_bars` in four families (session group, daily, weekly, monthly) and hands them to the clusterer as `extra_candidates`. It is constructed on the live path, and `hilo_enabled` is true in all three templates | mechanism | `indicators/liquidity/historical_levels.py` `compute`; `main.py:2635`; `heatmap.py:280`; `config/templates/{es-draft,nq-draft}.yaml:60`, `gc-default.yaml:57` | 2026-09-24 |
| P32 | That provider picks the contract as the one with the most summed volume over the window, from history and live tapes, and repoints on a roll. That is the census's rule | mechanism | `feeds/bars/repository.py` `load_front_month_range`; `historical_levels.py` `_LEVEL_TAPES`, `repoint` | 2026-09-24 |
| P33 | The provider's daily family is the CME session of each of the last 10 trading dates, the current one included, so the prior day's high and low are in the grid already. None of its families is the prior RTH, the overnight or the prior Monday-to-Friday week: session groups are fixed on a UTC+2 schedule (NY 13:00 to 21:40) and taken as the extreme of 5 days, and the weekly family is 4 rolling 7-day windows ending today | mechanism | `historical_levels.py` `_daily_candidates`, `_trading_date_window_utc`, `_session_candidates`, `_weekly_candidates`; `killzones/scheduler.py` `_SESSION_GROUP_SPANS`, `recent_trading_dates` | 2026-09-24 |
| P34 | Every product's `MarketHoursSpec.cash_session` is 09:30 to 16:00 ET, equal to `signal_capture`'s `CASH_OPEN` and `CASH_CLOSE` | mechanism | `products/es.py:80`, `gc.py:63`, `nq.py:78`; `research/signal_capture.py:34-35` | 2026-09-24 |
| P35 | An IMPACT sweep is BROKEN only when displaced beyond the product's `break_band_ticks`; a RATIO sweep can be BROKEN on one-sided flow | mechanism | `indicators/absorption/detector.py:10-11` | 2026-09-24 |
| P36 | The break bands are ES 18, GC 40 and NQ 95 ticks, so an IMPACT sweep needs that excursion before STOP_RUN_RECLAIM can open, well past STOP_RUN_RECLAIM's own penetration gate (P11) | mechanism | `config/templates/es-draft.yaml:14`, `gc-default.yaml:12`, `nq-draft.yaml:14`; P11 | 2026-09-24 |
| P37 | Why the live sweep count is low since 2026-08-26 (P15) is not established here. The bands (D392, D425) predict a low count, while the absorption-sweep fix plan records an offline replay over 2026-08-24 to 08-26 that it reads as the sweep channel not being dark | not measured, and it matters | `tasks/absorption-sweep-fix-plan.md` STATUS; the census's count at the break band (section 5) bounds what the sweep route could see at the references | 2026-09-24 |
| P38 | `statement_timeout` reaches every statement through `exec -T -e "PGOPTIONS=-c statement_timeout=120s"`: `show statement_timeout` returns `2min` that way. A `SET` inside `psql -c` prints its command tag into the output, so it would corrupt a CSV read | measured | `show statement_timeout` through that route | 2026-09-25 |
| P39 | Stored STOP_RUN_RECLAIM priors since 2026-08-25 carry one `min_penetration_ticks` per product, ES 1.6, GC 5.0 and NQ 12.5, and a median `confirmation_band_ticks` of ES 16, GC 20 and NQ 60 | measured | `pattern_episodes` priors, median, min and max by product | 2026-09-25T06:42:01Z |
| P40 | Of those episodes, reclaimed (a `RECLAIMED` transition) and promoted among them: ES 7 and 3, GC 30 and 16, NQ 1 and 1; through `CONFIRMED_ABSORPTION`: ES 1, GC 3, NQ 0. Reclaimed equals promoted plus expired on every product | measured | same query | 2026-09-25T06:42:01Z |
| P41 | `public.minute_bars` has the primary key (`timestamp`, `instrument`), stamps the bar's start, and since 2026-03-20 holds ESU6, ESZ6, NQU6, NQZ6, GCM6, GCQ6 and GCZ6, with no null bid or ask volume | measured | `pg_indexes`; instruments with first and last stamp and null counts | 2026-09-25 |
| P42 | `minute_bars`, `pattern_episodes` and `absorption_events` store the bare contract (`ESZ6`); `signals` and `staging_specialist_findings` store it with the exchange (`ESZ6:CME`) | measured | a distinct `instrument` read on each table | 2026-09-25 |

## 1. What is being checked

The operator ruled on 2026-09-24 that the corpus is a seasoned professional's practice and that a
flag task checks three things: whether we have the data, whether the complexity of implementing it
justifies the value, and how it integrates into the existing system (`tasks/operator-rulings.md`,
that date). So this plan doesn't ask whether a failed auction pays on our tape. It asks whether we
can see one, what it would add, and where it would go. A second ruling the same day, that edge
measurements carry a timing component, enters as the firing-hours parameter in section 5.

**The concept.** "Look above and fail" and "look below and fail": price trades beyond a named
reference, finds no continuation, and comes back inside. The author fades it toward the other side
of balance. The references the author names are the prior RTH high and low, the overnight high and
low, the prior day, the prior week, and the edges of balance (register BOOK-1). The edges of
balance and value are VP R6's half and stay out of this plan.

## 2. Check 1: do we have the data

| Need | What we have | Verdict |
|---|---|---|
| Minute bars with high, low, and close for the reference windows | ES and NQ from June 2026, about 73 full-RTH sessions each; GC from April, about 117 (P2, P3). ES and NQ before June are thin back-month bars and unusable (P1) | Yes, from June for ES and NQ and from April for GC |
| The contract in force each day | `front_month` misses the September roll (P9), so the census picks the highest-volume contract per trading day, as the coverage query did | Yes, with that rule |
| A clean history view | `fm_bars` ends 2026-08-20 and is thinner than `minute_bars` (P7, P8) | Read `minute_bars` instead |
| Aggressor volume at the probe, for FLOW-3's delta split | Bid and ask volume on every ES and NQ bar and nearly every GC bar (P4) | Yes |
| The system's own readings at each event | Episodes since 2026-08-25 (P16), hourly panels (P23), signals | About 21 sessions only, so this part of the value check is thin |
| The live feed an integration would read | The runner already builds each minute from trades and feeds its close to STOP_RUN_RECLAIM (P14). `HistoricalLevelProvider` already reads reference windows from `minute_bars` on the live path, by the census's contract rule, and the prior day is one of them (P31 to P33) | Yes; the prior RTH, the overnight and the prior week are new windows in that provider (P33) |
| The references after a roll | A new contract's prior-day and prior-week references come from its back-month bars, which were thin before June (P1) | Not measured for the September roll; the census reports it |
| The sweep channel that today opens STOP_RUN_RECLAIM | Nearly dark since 2026-08-26 (P15), cause not established (P37); an IMPACT sweep needs the product's break band, 18 ticks on ES (P35, P36) | Not needed by route B; limits today's route |
| The author's own plan levels (P29) | No source | Out of scope. The detector takes references as input, so VP R3's store, R8's pivot and DIR-1's targets can feed it later |

**Summary of check 1:** we have the data for the session references on all three products, from
June for ES and NQ, and the live path already reads the prior day's extremes (P33). What we lack is
depth on the system's own readings (about 21 sessions) and a measurement of the references across a
roll.

## 3. Check 2: does the value justify the complexity

**What the system does at a failed auction today** (mechanism, from P11 to P24):

- The mechanical path reads the break as CONTINUATION with the break (P21), which is the opposite of
  the author's fade. R7 caps only a prospective breakout and never fades (P22). Panels come hourly
  (P23), so the path sees a minutes-long failure once, late, or not at all (P24).
- The episode path has the right shape in STOP_RUN_RECLAIM (P11, P12), and its promoted side is the
  author's fade side. But it opens only from matched sweeps (P13), an IMPACT sweep needs the
  product's break band first (P36), and the sweep channel is nearly dark (P15, P37): 55 episodes
  since 2026-08-25 and one signal carrying its trigger (P16, P17).
- BREAK_ACCEPT, the opposite reading, is recorded 1,653 times since 2026-08-25 but files nothing
  (P16, P19).

**Complexity** (mechanism, from reading the code named in P11 to P20):

| Route | Work | Deploy hazard |
|---|---|---|
| A: a new FAILED_AUCTION episode type | Three reference windows in `HistoricalLevelProvider`; a new detector with its own state machine; a new `_WEIGHT_FIELDS` entry, `LedgerConfig` weight and `EpisodesTemplate` field; the EP card's trigger text and header; the research scorers taught the new type | A template key written ahead of the image crash-loops every product on restart (D565's ordering), and the card text is the operator's |
| B: STOP_RUN_RECLAIM opened from reference probes | Three reference windows in `HistoricalLevelProvider`; a probe check on each trade in `on_trade` that opens a candidate through the detector when price trades past a reference by the penetration gate; the reference name carried in the row's priors | None beyond an ordinary deploy: same episode type, weight, emission path, and card |

The references are common to both, and smaller than this plan first costed them. The first version
called them "the larger half of either", a new module seeded from `minute_bars` at boot and rolled
with the contract. Most of that exists: `HistoricalLevelProvider` already reads `minute_bars` by the
census's contract rule, from history and live tapes, repoints on a roll, and carries the prior day
(P31 to P33). What is new is three windows: the prior RTH, the overnight, and the prior Monday to
Friday week. They sit beside the provider's families but outside `candidates()`, so the level grid
doesn't move, and they take no template key. `prior_cash_session_extremes` is a tested version of
the first (P10). They're shared with VP R3 and CON-5, so they are built once.

**Value** is what the census measures (section 6): how often an event fires per session and
reference, how often the system is already on the fade side at that moment, and how often an
existing episode already covers it.

**Decision rule for check 2, fixed before the census runs.** Recommend building when both hold on
ES, where the author trades:

- at least one first-of-session event every two sessions across the references; and
- in the era with system readings, fewer than half of the events already coincide with a
  STOP_RUN_RECLAIM episode at the same level (within 4 ticks and 15 minutes) or with a signal on the
  fade side within 60 minutes.

If either fails, the recommendation is not to build, and the census tables say which. GC and NQ are
reported beside ES as transfer information and don't decide it.

## 4. The options not recommended

- **C: references into the heatmap's `extra_candidates`.** Partly today's design, which the first
  version of this plan missed: the provider's daily, weekly, session-group and monthly extremes are
  already `extra_candidates` (P31), so a sweep at the prior day's high can already open
  STOP_RUN_RECLAIM. It rarely does, because an IMPACT sweep must first reach the product's break
  band (P36), and the channel is nearly dark (P15, P37). What C would add is the prior RTH and the
  overnight as new families, which moves the level grid for every consumer: the liquidity dimension,
  clustering, and the chart. Rejected. The census counts reference events that reach the break band
  (section 5), which bounds what today's route could ever see at these levels.
- **D: a reclaim test in `classify_liquidity`, or R7 fading a failed sweep.** It is the direct fix
  for P21, but it changes the mechanical signal path, which the net-expectancy ruling judges through
  D506, and hourly panels can't see a minutes-long event in time (P24). Deferred: the census counts
  how often the next panel reads CONTINUATION against the fade, and if that is frequent, D gets its
  own plan.

## 5. Check 3: how it integrates

**Recommendation: route B.** It reuses the episode path end to end: the detector whose promoted
side is already the author's fade side, its reclaim and confirmation rules, the ledger weight of
0.10, the armed emission, and the existing card. The new code is three reference windows in the
provider and one probe check, and there is no template key to order against the image.

**Where B would be wrong, and the rule that decides it.** STOP_RUN_RECLAIM promotes only with a
defending stack within 300 s (P12). The author's concept doesn't require one. If reference probes
reclaim but are rarely confirmed, they expire and never file, and B delivers nothing. Relaxing the
confirmation for the reference route would pool two different patterns under one type and one
weight. So, fixed now:

- **B** if, among reference probes that reclaim within the detector's window, the share with an
  absorption on the defending side within the zone and 300 s is at least the promoted share of
  reclaimed sweep-opened STOP_RUN_RECLAIM episodes since 2026-08-25. The census can see only
  `absorption_events`, not DEFENDED_LEVEL markers, so its share is a lower bound and the rule
  leans toward A.
- **A** otherwise: a separate type, promoting on the reclaim alone, with its own weight starting at
  0.10.

**Parameters the census sets** (integration parameters under the ruling, not gates):

- **Reclaim window.** The distribution of bars from probe to close back inside. If the 3-bar,
  600 s window loses most reference events, B takes a per-route window, recorded with its reason.
- **Penetration.** Counts at 1 tick, the detector's gate, twice the gate, and the product's sweep
  break band (P36). The last count is what today's route could see.
- **GC's RTH reference.** Both windows are computed. The census takes the window whose events carry
  the larger fade-side excursion at 60 minutes; if the two lie within one standard error, it takes
  08:20 to 13:30, where GC trades most of its volume (register bound 1).
- **Which references ship.** A reference with fewer than one event per ten sessions on ES is left
  out.
- **Firing hours** (operator ruling 2026-09-24, "edge measurements carry a timing component"). The
  buckets, named here before any number exists, are cut from each product's
  `MarketHoursSpec.cash_session` (P34), not typed in:
  1. overnight: 18:00 ET to the cash open;
  2. cash open: the first 60 minutes of the cash session;
  3. midday: from 60 minutes after the open to 60 minutes before the close;
  4. cash close: the last 60 minutes of the cash session;
  5. after the close: the cash close to 17:00 ET.

  Default: all five buckets fire. A bucket is left out when its first-of-session events number at
  least 10, their mean signed fade-side move at 60 minutes (section 6, step 5) is below zero, and
  its 99% interval, with standard errors clustered by session date, excludes zero. The 99% is 0.05
  shared across the five buckets. Each product's hours come from its own events, because hours are
  product-specific; that doesn't change check 2, which ES decides. The day of the week and each
  week's results are reported beside it as information, with no rule attached.

  **30-minute slots** (the ruling's second level, added the same day). The buckets are the screen
  and the slots are the detail. Slots are 30-minute steps on the exchange clock in
  `MarketHoursSpec.tz`, never UTC, starting at the 18:00 ET open: 46 per Globex day, each nested in
  one bucket. A slot with fewer than 10 first-of-session events is reported and not tested. The
  first test asks whether the signed fade-side move at 60 minutes varies by slot at all: the
  variance of the tested slots' means against 10,000 permutations of the outcomes across slots
  within each session date, at 0.05. Only if that passes are single slots read. A slot never sets
  the firing hours in this census, because a slot that stands out needs its own holdout and this
  census has none; it is recorded in the results as a candidate. A slot that contradicts its own
  bucket is read as noise.

**What stays the operator's:** target and stop geometry (DIR-4, OPS-2), and any change to the card.
An episode emission carries no geometry today (P20), so route B needs neither to ship.

## 6. The census (read-only, proposed)

`scripts/failed_auction_census.py`, pure functions tested on synthetic bars, one database reader.

1. **Load.** `public.minute_bars` for one product at a time, starting 2026-06-01 for ES and NQ and
   2026-04-01 for GC, through the last complete trading day. Every statement runs under
   `statement_timeout = 120s` (D599), set through `PGOPTIONS` (P38). Trading day is the (ET + 6 h) date. The contract for a
   day is the one with the most volume that day, the rule the live provider uses (P32). Report per day the contract, the RTH bar count,
   the overnight bar count, and whether the day is short (P6).
2. **References per trading day** (pure `references(...)`):
   - prior RTH high and low through `research.signal_capture.prior_cash_session_extremes`, called
     on the day's contract bars (P10). The census first checks that the product's
     `MarketHoursSpec.cash_session` equals that module's `CASH_OPEN` and `CASH_CLOSE`, and stops
     if not (P34). For GC, also the pit window, 08:20 to 13:30;
   - overnight high and low, 18:00 to 09:30 ET of the current trading day, usable only from 09:30;
   - prior-day high and low over the previous full CME session, the window of the provider's daily
     family (P33), kept as the known case;
   - prior-week high and low over the previous Monday to Friday.
   A reference is None when its window holds under 95% of its expected minutes, or when its bars
   belong to a different contract than the day's.
3. **Events** (pure `probe_events(...)`). A probe is a bar whose high (for a high reference) or low
   (for a low one) passes the reference by at least the penetration. It fails when a bar closes back
   inside, strictly, within N bars counted from the probe bar. The event's side is the fade side. A
   reference is live only from the moment it exists until 17:00 ET. Report the first event per
   reference and side per session, and all events separately. Record the depth, the bars beyond,
   the delta over the probe bars, and the timing bucket and 30-minute slot from section 5. Probes
   that don't fail are counted too.
4. **The system at each event**, for events since 2026-08-25: a STOP_RUN_RECLAIM or BREAK_ACCEPT
   episode at the same level (4 ticks, 15 minutes); the next liquidity finding within 60 minutes
   and its state against the fade side; any signal within 60 minutes, its side and whether it is an
   episode emission; any absorption on the defending side within the zone and 300 s.
5. **Fade-side excursion** at 15 and 60 minutes in T3 units, through
   `booksmart.research.episode_outcomes.forward_window` with the product's hours (D567), and the
   signed fade-side move from the event bar's close to the close 60 minutes later, which section 5's
   firing-hours rule reads. Parameter information only.
6. **Fidelity.** `tasks/book1-author-events-2026.csv`, built by hand from the June to September 2026
   posts: each failed auction the author narrates at a named session reference, with date, reference
   and side. The census reports how many it finds on that date at that reference, and the author's
   price against ours where the post gives one. Observed, small n.

**Guards to mutation-pin**, each with the test that must kill it:

- the trading-day boundary at 18:00 ET;
- the contract choice by volume;
- each window's bounds, inclusive start and exclusive end;
- the overnight reference unusable before 09:30 (no look-ahead);
- the prior week taken from the previous week only;
- the 95% coverage gate and the same-contract gate;
- the penetration gate at the boundary;
- the close back inside: strict, and within N bars but not N + 1;
- no event before its reference exists;
- the fade side;
- the 60-minute join windows in step 4;
- the cash-session check in step 2 stops the run on a mismatch;
- each timing bucket's bounds, cut from `cash_session`, inclusive start and exclusive end;
- the firing-hours rule: a bucket under 10 events stays in, and the interval is clustered by
  session date;
- the slot index on the exchange clock, pinned by a synthetic case either side of 2026-11-01;
- the slot permutation shuffles within a session date only, and a slot under 10 events is left out
  of the test.

**Verification:** the three commands in the CONTRACT, then the run, recorded with its commit and
wall time.

## 7. Coordination

- **Tower desk** (P30). Its breakout replay and this census both need a failed break from minute
  bars. The census writes `probe_events` as a pure, importable function, so the Tower replay imports
  it rather than defining its own. If the Tower replay lands first with its own definition, the
  census imports that instead and records the difference. Tower's replay scores net expectancy;
  this census doesn't, so the two don't overlap beyond the event definition.
- **VP R3 and CON-5.** The reference windows on a go are theirs too. The census's `references` is
  the prototype, and it moves into `HistoricalLevelProvider` as a prefactor when that is built, so
  one copy exists.
- **D577's first reopen trigger**, break confirmation as a measured weakness, is answered by
  step 4's counts.

## 8. Census verdict (2026-09-25)

Source: `tasks/book1-census-results.md` from the run at `7274d856`, 45 s wall, every query under
`statement_timeout` 2min; the events are in `tasks/book1-census-events.csv`. A § below is a section
of the results file. Everything here is *measured* unless marked.

**Check 1, the data.** ES and NQ have 83 trading days since 2026-06-01 and GC 126 since 2026-04-01,
through 2026-09-24. Each ES reference is live on 63 to 73 of the 83 days (§3). The misses are the
thin bars of early June, the short days and holes listed in §2, and the roll. The roll, which section 2
left unmeasured: on the roll day (ES and NQ 2026-09-18, GC 2026-08-03) every reference is None,
because the new contract has no bars in the prior windows, and on the next day the prior day and the
prior week are still None. A live integration has to decide what that day shows; the provider's
repointing on a roll (P33) is where.

**Check 2, the value: both clauses pass on ES** (§6).

- First-of-session failed auctions at the gate: 211 in 83 sessions, 2.54 a session, against the bar
  of 0.5. Each of the eight references clears the 0.1 a session shipping bar on its own (§7; the
  lowest is the prior week's high at 0.108), so the implementer's per-name or per-window question
  doesn't change the answer.
- In the system era (264 ES events since 2026-08-25), 22 (8.3%) already had a fade-side signal within
  60 minutes and none coincided with a STOP_RUN_RECLAIM episode (§8). The bar was under half.
- What today's route can see: at the break band, which an IMPACT sweep needs before it can open
  STOP_RUN_RECLAIM (P36), ES has 36 first events in 83 sessions, 17% of the gate count (§4).

**B or A: the fixed rule says A** (§9). A defending absorption within the zone and 300 s came with
12 of 264 ES events (0.045), against a stored promoted share of 3/7 (0.43); pooled across products,
0.026 against 0.53. The low share isn't a join fault: the census takes the detector's convention (a
LONG defended by BUY, a SHORT by SELL, `_DEFENDING_SIDE` in `stop_run_reclaim.py`), and
`absorption_events` holds both sides on every product (ES 144 BUY and 148 SELL since 2026-08-24).

The case for B, which I reject. The census sees absorptions only, and most stored promotions came
through the marker route, `CONFIRMED_MARKER` (17 of 20 pooled, P40), which the census can't see. Compared like for like, absorption only, the
census share is about a third of the stored one: ES 0.045 against 1/7 (0.143), pooled 0.026 against
3/38 (0.079). *Inference, not measured*: if markers scale the same way, B would promote about one
reference event in seven and would file something with no template key and no new card. It doesn't
carry, for three reasons. That scaling is unmeasured. The stored side rests on three absorption
confirmations. And even on its own terms, B would let about six in seven of the events the author
trades expire unfiled. The author's concept promotes on the reclaim, and that is A.

**Parameters for route A** (integration parameters, not gates):

- **Reclaim window:** keep the detector's 3 bars and 600 s. Of ES gate probes that come back inside
  within 30 bars, 69% do it within 3, 80% within 5 and 90% within 10 (§5; NQ 65% and GC 68% within
  3), and no 3-bar reclaim ran past 600 s. The window doesn't lose most events, which was section
  5's condition for changing it. One author event (2026-09-02, prior-day low) reclaimed on bar 7,
  12 ticks deep.
- **Penetration:** the stored gate (ES 1.6, GC 5.0, NQ 12.5 ticks). At 1 tick, ES gains a quarter
  more probes (2,495 against 1,992) and 4% more first events (220 against 211) (§4).
- **GC's RTH reference:** the pit window, 08:20 to 13:30 (§11). Its events carry 1.345 T3 at 60
  minutes against 1.277 for 09:30 to 16:00, within one standard error, which the rule sends to the
  pit.
- **References:** all eight on ES (§7).
- **Firing hours:** all five buckets fire on all three products; no bucket met the exclusion rule
  (§12).
- **Slots:** ES (p 0.95) and NQ (p 0.99) show no slot structure. GC passes (p 0.013 over 20 tested
  slots), so its slots are read, as candidates only (§13). Two stand out: 14:30 to 15:00 ET (slot
  41, n 13, −2.93 T3), inside a midday bucket that is itself negative, and 08:30 to 09:00 ET (slot
  29, n 21, −1.79), the US data-release half hour. Neither sets anything here; each needs its own
  holdout.

**How results ran across sessions** (§12, ISO weeks, information with no rule attached). On ES, the
signed fade-side move at 60 minutes was positive in every week from W24 to W32 (116 events, mean
+0.69 T3), and negative in six of the seven weeks from W33 to W39 (83 events, mean −0.43). The split
was chosen after reading the table, so it is *observed and not tested*; a random sequence runs too.
It matters twice. The system era, from W35, sits wholly inside the negative run, so check 2's second
clause and the B-or-A shares are measured there. And it is the pattern the timing ruling asked to
see. NQ and GC show no run like it. It is a candidate for the next discovery round, and under the
2026-09-24 ruling it doesn't decide the concept.

**Author fidelity** (§14, *observed*, n 9). The census finds the author's failed auction on 5 of 9
dated events, and where both sides give a price (2026-08-24, the prior-week low) they agree to the
tick. Three misses are our data: the reference is None on 2026-06-08 (prior day, the thin bars of
early June), 2026-06-22 (prior RTH, after the Juneteenth half day) and 2026-07-16 (no bars stored). The
fourth, 2026-09-02, is the 7-bar reclaim above. Of the six events our data can see, the census finds
five.

**Option D stays deferred.** The next liquidity finding read CONTINUATION against the fade on 10 of
246 joined ES events, 4% (§8), which isn't the frequent case section 4 set as D's trigger.

**Recommendation: route A.** A FAILED_AUCTION episode type that promotes on the reclaim alone, with
its own ledger weight starting at 0.10, on the parameters above. It needs its own go in words. The
cost is section 3's: the prior RTH (the pit window on GC), overnight and prior-week windows in
`HistoricalLevelProvider`; a detector; a weight and template field, which carry D565's ordering (the
image before the template key); the research scorers taught the type; and the card's trigger text
and header, which are the operator's, like the target and stop geometry (DIR-4, OPS-2). The ES
weekly run is the number to watch after it ships, and D506's weekly review is where it would show.

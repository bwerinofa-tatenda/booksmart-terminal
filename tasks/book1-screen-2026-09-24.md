# `BOOK-1` checks: data, value, and integration

## STATUS

- **STATUS:** plan written; the work stops here until the operator says go. The census below is
  read-only investigation code, which the ruling of 2026-09-23 lets run once its plan is written,
  but the request was for the plan, so nothing past this file is started.
- **LAST UPDATED:** 2026-09-24
- **DONE:**
  - `ef304a11`: the operator's ruling of 2026-09-24 recorded in `tasks/operator-rulings.md`.
  - `d888d366`: D599, the orphaned-query cancel taken while measuring premises P1 to P5.
  - This file, and the register update that points at it (same commit).
- **NEXT:** on a go, write the census brief (section 6) as a file, cut a worktree, and dispatch it
  to DeepSeek V4.1 Flash:
  `opencode run --dir <worktree> -m opencode-go/deepseek-v4.1-flash --variant max "<one line naming the brief file>"`.
  Before reading a silent leg as slow, check `~/.local/share/opencode/log/opencode.log` for
  `Go usage limit exceeded`. In parallel, and by hand, build the author's event list (section 6,
  step 6).
- **DECIDED:**
  - Checks, not a screen. Under the 2026-09-24 ruling, outcome figures here are integration
    parameters and ES-to-GC transfer information. They are never a pass or fail on the concept.
  - Integration route B is the recommendation (section 5), with the census deciding between B and A
    by the rule fixed in section 5 before it runs.
  - The census reads `public.minute_bars` and picks the contract per trading day by volume, not
    `research.fm_bars` and not `research.front_month` (P6 to P9).
  - GC gets both reference windows, 09:30 to 16:00 and 08:20 to 13:30 ET, and the census picks one
    by the rule in section 5.
  - **Review need check:** no review. The census is read-only investigation code whose guards are
    mutation-pinned (section 6), which is the case the 2026-09-23 ruling exempts. A product change
    on a go gets its own need check.
- **OPEN:**
  - Whether the 2026-09-24 ruling also reaches the matched-null screens R3 and R7 in
    `docs/vp-upgrade-design-2026-09.md`. Asked of the operator, not assumed.
  - Target and stop geometry (DIR-4, OPS-2) and any card text are the operator's.
  - The Tower desk's breakout replay (`tasks/tower-autodesk-2026-09-23.md:292`, another session's
    file) plans its own failed-break definition from minute bars. One definition should serve both;
    section 7 says how.

## CONTRACT

**FROZEN:** not yet. It freezes on the go, with the date written here.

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
- No pass or fail on edge. No holdout, no multiple-comparison bar.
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
| P10 | No RTH, overnight or weekly high or low exists as an identifier in `src/`. The only session extremes are the volume profile tracker's `session_high`, `session_low`, `prior_high` and `prior_low`, over the CME session | measured | Grep of `src/` for `(rth\|overnight\|globex\|prior_week\|prev_week\|weekly)_(high\|low)\|\bon[hl]\b` returned 0; `indicators/volume_profile/tracker.py` | 2026-09-24 |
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

## 1. What is being checked

The operator ruled on 2026-09-24 that the corpus is a seasoned professional's practice and that a
flag task checks three things: whether we have the data, whether the complexity of implementing it
justifies the value, and how it integrates into the existing system (`tasks/operator-rulings.md`,
that date). So this plan doesn't ask whether a failed auction pays on our tape. It asks whether we
can see one, what it would add, and where it would go.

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
| The live feed an integration would read | The runner already builds each minute from trades and feeds its close to STOP_RUN_RECLAIM (P14). The volume profile tracker already seeds prior session extremes at boot | Yes; the references need a boot seed from `minute_bars` |
| The references after a roll | A new contract's prior-day and prior-week references come from its back-month bars, which were thin before June (P1) | Not measured for the September roll; the census reports it |
| The sweep channel that today opens STOP_RUN_RECLAIM | Nearly dark since 2026-08-26 (P15) | Not needed by route B; fatal to today's route |
| The author's own plan levels (P29) | No source | Out of scope. The detector takes references as input, so VP R3's store, R8's pivot and DIR-1's targets can feed it later |

**Summary of check 1:** we have the data for the session references on all three products, from
June for ES and NQ. What we lack is depth on the system's own readings (about 21 sessions) and a
measurement of the references across a roll.

## 3. Check 2: does the value justify the complexity

**What the system does at a failed auction today** (mechanism, from P11 to P24):

- The mechanical path reads the break as CONTINUATION with the break (P21), which is the opposite of
  the author's fade. R7 caps only a prospective breakout and never fades (P22). Panels come hourly
  (P23), so the path sees a minutes-long failure once, late, or not at all (P24).
- The episode path has the right shape in STOP_RUN_RECLAIM (P11, P12), and its promoted side is the
  author's fade side. But it opens only from matched sweeps (P13), and the sweep channel is nearly
  dark (P15): 55 episodes since 2026-08-25 and one signal carrying its trigger (P16, P17).
- BREAK_ACCEPT, the opposite reading, is recorded 1,653 times since 2026-08-25 but files nothing
  (P16, P19).

**Complexity** (mechanism, from reading the code named in P11 to P20):

| Route | Work | Deploy hazard |
|---|---|---|
| A: a new FAILED_AUCTION episode type | A references module; a new detector with its own state machine; a new `_WEIGHT_FIELDS` entry, `LedgerConfig` weight and `EpisodesTemplate` field; the EP card's trigger text and header; the research scorers taught the new type | A template key written ahead of the image crash-loops every product on restart (D565's ordering), and the card text is the operator's |
| B: STOP_RUN_RECLAIM opened from reference probes | A references module; a probe check on each trade in `on_trade` that opens a candidate through the detector when price trades past a reference by the penetration gate; the reference name carried in the row's priors | None beyond an ordinary deploy: same episode type, weight, emission path, and card |

The references module is common to both, and it is the larger half of either: prior RTH, overnight,
prior-day and prior-week extremes per product, seeded from `minute_bars` at boot, rolled with the
contract. It's shared with VP R3 and CON-5, so it is built once.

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

- **C: references into the heatmap's `extra_candidates`.** Sweeps at them would open
  STOP_RUN_RECLAIM through today's route, but that route is nearly dark (P15), and a new candidate
  moves the level grid for every consumer: the liquidity dimension, clustering, and the chart.
  Rejected.
- **D: a reclaim test in `classify_liquidity`, or R7 fading a failed sweep.** It is the direct fix
  for P21, but it changes the mechanical signal path, which the net-expectancy ruling judges through
  D506, and hourly panels can't see a minutes-long event in time (P24). Deferred: the census counts
  how often the next panel reads CONTINUATION against the fade, and if that is frequent, D gets its
  own plan.

## 5. Check 3: how it integrates

**Recommendation: route B.** It reuses the episode path end to end: the detector whose promoted
side is already the author's fade side, its reclaim and confirmation rules, the ledger weight of
0.10, the armed emission, and the existing card. The new code is the references module and one
probe check, and there is no template key to order against the image.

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
- **Penetration.** Counts at 1 tick, the detector's gate, and twice the gate.
- **GC's RTH reference.** Both windows are computed. The census takes the window whose events carry
  the larger fade-side excursion at 60 minutes; if the two lie within one standard error, it takes
  08:20 to 13:30, where GC trades most of its volume (register bound 1).
- **Which references ship.** A reference with fewer than one event per ten sessions on ES is left
  out.

**What stays the operator's:** target and stop geometry (DIR-4, OPS-2), and any change to the card.
An episode emission carries no geometry today (P20), so route B needs neither to ship.

## 6. The census (read-only, proposed)

`scripts/failed_auction_census.py`, pure functions tested on synthetic bars, one database reader.

1. **Load.** `public.minute_bars` for one product at a time, starting 2026-06-01 for ES and NQ and
   2026-04-01 for GC, through the last complete trading day. Every statement starts with
   `SET statement_timeout = '120s'` (D599). Trading day is the (ET + 6 h) date. The contract for a
   day is the one with the most volume that day. Report per day the contract, the RTH bar count,
   the overnight bar count, and whether the day is short (P6).
2. **References per trading day** (pure `references(...)`):
   - prior RTH high and low, 09:30 to 16:00 ET of the previous trading day; for GC also the pit
     window, 08:20 to 13:30;
   - overnight high and low, 18:00 to 09:30 ET of the current trading day, usable only from 09:30;
   - prior-day high and low over the previous full CME session, the reference the code already has
     (P10), kept as the known case;
   - prior-week high and low over the previous Monday to Friday.
   A reference is None when its window holds under 95% of its expected minutes, or when its bars
   belong to a different contract than the day's.
3. **Events** (pure `probe_events(...)`). A probe is a bar whose high (for a high reference) or low
   (for a low one) passes the reference by at least the penetration. It fails when a bar closes back
   inside, strictly, within N bars counted from the probe bar. The event's side is the fade side. A
   reference is live only from the moment it exists until 17:00 ET. Report the first event per
   reference and side per session, and all events separately. Record the depth, the bars beyond,
   the delta over the probe bars, and the session segment. Probes that don't fail are counted too.
4. **The system at each event**, for events since 2026-08-25: a STOP_RUN_RECLAIM or BREAK_ACCEPT
   episode at the same level (4 ticks, 15 minutes); the next liquidity finding within 60 minutes
   and its state against the fade side; any signal within 60 minutes, its side and whether it is an
   episode emission; any absorption on the defending side within the zone and 300 s.
5. **Fade-side excursion** at 15 and 60 minutes in T3 units, through
   `booksmart.research.episode_outcomes.forward_window` with the product's hours (D567). Parameter
   information only.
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
- the 60-minute join windows in step 4.

**Verification:** the three commands in the CONTRACT, then the run, recorded with its commit and
wall time.

## 7. Coordination

- **Tower desk** (P30). Its breakout replay and this census both need a failed break from minute
  bars. The census writes `probe_events` as a pure, importable function, so the Tower replay imports
  it rather than defining its own. If the Tower replay lands first with its own definition, the
  census imports that instead and records the difference. Tower's replay scores net expectancy;
  this census doesn't, so the two don't overlap beyond the event definition.
- **VP R3 and CON-5.** The references module on a go is theirs too. The census's `references` is
  the prototype, and it moves into the product module as a prefactor when that is built, so one
  copy exists.
- **D577's first reopen trigger**, break confirmation as a measured weakness, is answered by
  step 4's counts.

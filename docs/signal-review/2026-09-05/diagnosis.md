# Weekly signal review, 2026-09-05: diagnosis

> **Five numbers in this file are corrected by the council that reviewed it. The authority is
> `tasks/signal-council-2026-09-05.md` §5.4, and the first three were re-measured against these same
> artifacts.** Class F is **9 signals**, not 19, since `scores.json` holds 19 field-level
> disagreements across 9 unique ids. The stored ATR is **14 true ranges over 15-minute buckets, about
> 3.5 hours** (`geometry.py:29-33`), not hourly, so every line here that reads it as an hourly measure
> is comparing against a horizon the code does not compute. Removing the ten lag-affected signals
> moves the T1-first rate to **15 of 35, 42.9%**, and does not leave it unchanged: 8 of those ten
> reached a target before their stop. The 149.3 R of travel past the last target **includes a
> manufactured 1 R on each of 20 losing rows**, because the subtraction credits a stopped signal with
> minus 1 R before subtracting. And the 73% best-path figure is 19 of 26 decided races in one week,
> so read it against the ledger's large-sample null. Nothing else in the file is withdrawn.

Window: every signal with `generated_at > 2026-09-01T21:15:03Z`, the deploy that closed the last
signal-and-brief sprint, to the last signal of the week at 09-04 17:10Z. 45 constructed signals
and 31 `EP` emissions. Scored on the exchange minute bars, not on the live record, by
`scripts/score_week_signals.py` (`f26af2a1`), and past the last target by
`scripts/score_week_capture.py` (`865e47c1`). The facts each section rests on are in the five leg
reports beside this file and in `tasks/signal-review-2026-09-05.md` §7.

The diagnosis is six files:

| file | holds |
| --- | --- |
| this file | the mechanism shared by all 45, the failure classes with counts, the per-signal class table, the options |
| `per-signal-gc.md`, `per-signal-nq.md`, `per-signal-es.md` | the four operator questions answered per constructed signal, in 18, 20, and 7 blocks |
| `per-emission.md` | the 31 `EP` rows, one line each, with the cohort race |
| `scores.md` | every tape verdict, race, excursion and live cross-check |
| `capture.md` | per signal, how far the tape ran past the last target reached, which levels available at generation lay past T3 and whether each was reached, and the four ladders scored against each other |

Evidence labels follow the ledger: **measured**, **mechanism**, **convention**, and **not measured
and it matters**.

## 1. The week in numbers

| quantity | value |
| --- | --- |
| constructed signals | 45: GC 18, NQ 20, ES 7; LONG 27, SHORT 18; tier LOW 30, MEDIUM 15, HIGH 0 |
| T1 touched before the stop | 23 of 45 (51%) |
| T3 touched before the stop | 14 of 45 (31%) |
| stop touched first | 22 of 45 (49%) |
| by side, T1 first | LONG 15 of 27 (56%), SHORT 8 of 18 (44%) |
| by tier, T1 first | LOW 15 of 30 (50%), MEDIUM 8 of 15 (53%) |
| by product, T1 first | NQ 55%, GC 50%, ES 43% |
| median MFE and MAE at 1440 min, in R | 6.73 and 6.20; LONG 9.65 and 2.87; SHORT 2.50 and 9.21 |
| `EP` emissions, named side reached first at the T3 distance | 19 of 26 decided at 60 min (73%); 19 of 29 at 240 min (66%) |
| signals sent while the feed ran five minutes or more behind the exchange | 10 constructed, 7 `EP` |
| signals sent with `emit=false`, under shadow mode | 23 of the 27 ES and NQ rows |
| live status INVALIDATED on a signal whose tape verdict is T3 before the stop | 9 of 14 |
| favourable travel past the last target reached, before the stop, in R | median 1.32 over the 43 measurable rows, 149.3 in sum; on the 14 T3 payers, median 5.80 and 118.2 in sum |
| a price past the mechanical T3 that was in hand at generation and was reached before the stop | 10 of 45; on 5 of them it was a key level the brief printed (420, 421, 443, 445, 451) |

Read the tier and product splits as no signal: one row moves a 15-row cohort by seven points.
The side split is larger than the sample resolution and is class H below. For scale, prior
finding 8.35 E measured 44.6% on the first leg over 157 resolved pairs since 07-08, from the live
record; this week's 51% is from the tape and over 45 rows, so the two are not the same
instrument and the gap between them is inside the noise.

## 2. What made the pipeline confident, answered once

The answer is the same for all 45, so it is given here and each per-signal block gives only the
arithmetic. **Mechanism**, from `pipeline-reference.md` §2 and §3, and **measured** on the 45
`decision_json` rows.

1. **A directional directive exists.** 207 hourly mech directives were written in the window, 24
   directional and 183 `WAIT`; every constructed signal sits under one of the 24. Nothing else in
   the window produced a constructed signal, and the loop wrote 1,111 `NO_SIGNAL` attempts.
2. **The trigger is a clock, not evidence.** The 10-minute loop runs when a large trade plus a
   stacking or pulling level fires. The trigger's side never enters the score: 23 of 45 signals
   carry a large trade on the opposite side to the signal, and those reached T1 first at 52%
   against 45% for the 20 whose trigger agreed. The trigger decides *when* a directive becomes a
   signal, and nothing more.
3. **Three components restate one number.** `net = E1 + E3 + E4 + P2 + TRANSITION_ALIGN`. E3
   and E4 are functions of the directive's conviction on all 45 rows: `(1.0, 0.25)` under WEAK
   (28 rows), `(1.5, 0.5)` under MODERATE (11), `(2.0, 1.0)` under STRONG (6). E1 is the aligned
   specialist dimensions minus the opposed ones, and it equals the conviction's rank (1, 2, 3) on
   41 of 45; the four exceptions (418, 420, 471, 473) differ by one, where the options specialist
   opposed or two dimensions aligned under WEAK. All three read the same panel, and the
   conviction word is set from that panel. `P1` never fired (no veto), `FRESH_FLOW` and
   `UOA_CONFIRM` are reserved at zero, `P2` fired on five rows at -0.5, `TRANSITION_ALIGN` on
   eight rows at plus or minus 1.0. `net` takes eleven distinct values over the 45 rows, and two
   of them, 2.25 (22 rows) and 4.0 (9 rows), cover 31.
4. **The tier is the conviction relabelled.** Net below 4.0 is LOW: all 28 WEAK rows and the
   two MODERATE rows (420, 478) that a -0.5 `P2` or a one-dimension E1 pulled under. Net 4.0 and
   above is MEDIUM: the other nine MODERATE rows and all six STRONG. 414 and 443 reached 7.0,
   which is HIGH by net, and were clamped to MEDIUM because the aligned count was three. HIGH
   needs four of six dimensions aligned, and no cycle this week had four.
5. **The floor is the only gate that ever said no.** H1 to H4 and B1 passed on all 45. H5 to H11
   returned `H5_NO_RECIPE`, `H9_TARGET_UNSOURCED` and stop `SKIPPED` on all 45 and are
   unenforceable by code on every product. `SCORE_BELOW_FLOOR` (`net < 2.5`) fired on 25
   attempts: two on GC, where enforce mode blocked them, and 23 on ES and NQ, where shadow mode
   recorded the block and sent the signal anyway.

So the honest sentence for "what made it confident" is: the hourly directive said LONG or SHORT
with a conviction word, and the score wrote that word down three times. Whether the directive
itself deserves its conviction is prior finding 8.37 and 8.39 (orders outcomes on thin evidence,
does not cross-validate), and this week's 50% against 53% by tier is consistent with those.

## 3. Failure classes

Each class carries its count over the 45, its mechanism, the evidence, and whether the prior
digest (`prior-findings.md`) already held it.

### A. Sent while the feed ran minutes behind the exchange (10 constructed, 7 `EP`). New.

**Measured** (`tasks/signal-review-2026-09-05.md` §7.1). `bridge.feed_age_seconds` climbed from
100 s at 09-04 13:30 to 3,451 s at 16:15, about 100 s every five minutes, identically on GC, ES
and NQ, with `feed.last_tick_age_seconds` at 0.1 to 0.5 s throughout and zero dropped ticks. The
stream never stopped; it ran late. A smaller episode on 09-03 13:35 to 14:50 peaked at 496 s.

Ten constructed signals were sent inside those windows. At the moment each message was sent, the
exchange was already through the stop on 482 and 485 (GC LONG, late by 25 and 30 minutes),
past T1 on six (459, 479, 480, 486, 487, 488), and between the two on 461 and 478. Six
`EP` emissions on 09-04 afternoon carried 4 to 29 minutes between the confirming episode and the
send, and 460 on 09-03 carried 7.

**Mechanism.** Nothing between the bridge and the Telegram send reads the feed age. The
directive, the panel, the specialist findings, the trigger, the geometry, and the live tracker all
consume the same delayed stream and each one is internally consistent with the others, so no
gate fires. The one component that does notice, the ATR provider, turns itself off (class C).

**What it did to the tape verdicts.** Of the ten, the tape scores five as T1 before the stop and
three as T3 before the stop, and every one of those verdicts is unreachable by a trader: the
entry price had already printed and left. The live record is worse than unreachable (class F).
Remove the ten and the week reads 18 of 35 T1 first (51%), unchanged, because the lag cut both
ways.

**Not in the prior digest.** The path-loss pattern is known as an infrastructure fact since the
08-24 to 08-28 episodes; its consequence for signals was not measured before.

### B. Shadow mode sent 23 signals the floor had refused (23). New measurement, prior premise.

**Measured** (§7.3). ES and NQ run `emission_decision: shadow`, so `emit=false
SCORE_BELOW_FLOOR` was recorded and the signal sent on 23 of their 27 rows. GC runs `enforce`
and blocked two.

**Measured, and it is the finding.** The refused 23 reached T1 first on 11 (48%) and T3 first on
7 (30%). The 22 the floor accepted: 12 (55%) and 7 (32%). The floor does not separate winners
from losers on this week's evidence. Flipping ES and NQ to enforce would have cut their signal
count from 27 to 4 and moved the hit rate by nothing measurable.

**Prior.** 8.32 (thresholds sit far above evidence supply) and 8.39 (no directional skill
survives cross-validation) both predict a floor that acts as a volume knob rather than a quality
gate. This is the first time it was measured on the emission path.

### C. The volatility floor failed open on a stale average (8). New.

**Mechanism** (§7.2). `geometry.py:246` sets the ATR staleness at 180 s, so under class A the
provider correctly returns `None`; `geometry.py:432-438` then drops the floor rather than the
signal. **Measured:** `atr_points` and `stop_floor_ticks` are null on exactly 478, 479, 480,
482, 485, 486, 487 and 488, and present on every other row. The stops that resulted: 1.8 points
of gold on 482 and 485 (18 ticks; GC's floor ran 28 to 70 ticks when present), 4.25 NQ points on
487. The two DOA rows are the two 18-tick rows.

### D. The score restates the directive and reads nothing else (45). New as stated.

Section 2 is the mechanism. The consequence for diagnosis: "overestimated" and "underestimated"
cannot be attributed to a component, because there is one input. What the score did not read
this week and could have: the feed age (class A), the trigger's side, the stop's distance in ATR
units (class G), and the fact that the same thesis had already been sent (class E).

**Prior**, in part: 8.37 and 8.39 are about the directive's own calibration. That the emission
score adds no information to the directive is new.

### E. Half the signals are re-emissions, and the repeats did better than the originals (23). New.

**Measured** (§7.4). 23 of 45 had a same-side constructed signal on the same instrument in the
previous 60 minutes: every cluster the recon noticed is one directive re-emitted at the 10-minute
cadence under a new trigger. The dedup window equals the cadence, so the time check never
catches a repeat on the next slot, and `MECH_POSITION_OPEN` guards only the mechanical-candidate
path.

**Measured, and it points the other way from "dedup harder".** First-of-thesis signals reached
T1 first on 7 of 22 (32%); repeats on 16 of 23 (70%). The first signal is sent at the directive
flip, the earliest and least confirmed moment; the repeats enter after the first hour has moved.
**Not measured and it matters:** one week, 22 against 23 rows. The prior history holds 157
resolved pairs since 07-08 and the same split can be run on them for the cost of one script.

### F. The live record disagrees with the tape on 19 rows, and labels the best trades as failures (19, and 9 of 14). New.

**Measured** (`scorer-report.md` §7, §7.5 of the task file). Eighteen disagreements are class A:
the tracker reads the same delayed stream, so on 09-04 afternoon every `STOP_HIT` and
`TARGET_HIT` it wrote was checked against prints 17 to 52 minutes old. 478 was stopped at
14:18:52 on a price the exchange printed at 13:59 to 14:03, before the signal existed. 486 and
487 were stopped within 30 s of being sent, on 14:37 and 14:51 prints. The nineteenth is 426:
the 11:43 bar low equals T1 exactly, and `main.py:6476-6482` samples one print per exchange
second, so a single-print touch can fall between samples.

**Mechanism, separate from lag.** `STOP_HIT` sets `status=INVALIDATED` and nothing sets a
terminal status on a T3 hit, so the tracker keeps checking the stop after the ladder is complete.
**Measured:** of the 14 signals whose tape verdict is T3 before the stop, 9 carry
`status=INVALIDATED` (416, 421, 446, 469, 472, 479, 480, 486, 487). The record the operator reads
calls nine of the week's fourteen best trades invalidated.

### G. The plan lives inside one hour of noise (45). New; 8.38 adjacent.

**Measured.** On the 37 rows with an ATR, the stop distance R is 0.65 (GC), 0.68 (NQ) and 0.80
(ES) of the hourly ATR at the median, with a minimum of 0.51 on every product, which is the 0.5
floor binding. T1 is one R by construction, so T1 sits two thirds of an hourly ATR from entry
and the stop the same on the other side. The median adverse excursion over 24 hours is 6.2 R,
the median favourable 6.7 R; both are several hourly ATRs, so the stop and T1 resolve inside the
first hour's oscillation and the directive's horizon, if it has one, is never reached by the
plan. A 51% T1-first rate on a 1:1 race at that distance is the expected value of a coin.

**Convention** the plan is built on: structure stop with a 0.5 ATR floor, ladder at 1R, 2R, 3R.
**Prior, adjacent:** 8.38 measured that an hourly ATR exists on a third of the tape and is RTH by
selection; this week it existed on 37 of 45 rows and was absent exactly where class C says.

### H. Shorts underperformed longs in an up week (18). Prior.

**Measured.** SHORT 44% T1 first against LONG 56%; SHORT median MFE 2.50 R and MAE 9.21 R,
LONG 9.65 R and 2.87 R. Across the window GC closed up from 4380 to 4480, ES from 7646 to 7726
and NQ from 29134 to 29540. The directive carries no trend input: DE-55 (may a price trend carry a regime) is blocked
on `trend_1h` not being persisted. This week's 18 shorts are what that block costs.

### I. `EP` emissions fire in bursts (31). New; thresholds are prior 8.32 and 8.34.

**Measured** (`per-emission.md`). The session budget of three emissions is spent inside one
impulse: 436 to 438 on ES at 13:32, 13:34 and 13:35 on levels spanning 3.75 points; 454 to
456 on ES at 13:30, 13:31 and 13:33 spanning 2.5 points; 457 SHORT at 29249.75 and 458 LONG at
29250.0 on NQ, the same level on opposite sides two minutes apart. The directional
call itself was the best-performing thing in the pipeline this week, 73% at 60 minutes, so the
defect is the shape of the output rather than its direction.

### J. Construction is inert on every product and cannot be turned on (45). Not in the prior digest.

**Mechanism.** `H5_NO_RECIPE` on 45 of 45 because no recipe anchor sits within
`entry_anchor_max_ticks` of the entry, which is the last print. `archetype_construction: enforce`
is refused by `profiles.py:220-225` for every product. So H5 to H11, P3 and P4 are computed,
persisted, and never read.

### K. The plan stops asking at the third target, and the tape kept going (14 of 45). New; the operator's second ask.

**Measured** (`capture.md` §1, §2, §6). Over the bars strictly after generation and before the
first bar that touches the stop, the tape's best excursion on the signal side ran past the last
target reached by a median 1.32 R over the 43 rows that have such a bar (482 and 485 do not: the
first bar after generation is the stop bar), 149.3 R in sum. On the 14 signals whose T3 was
reached before the stop the median is 5.80 R and the sum 118.2 R; ten of the fourteen ran 3 R or
more past T3, and the five largest (445 at 23.95 R, 443 at 22.67, 452 at 14.12, 451 at 13.82,
420 at 12.36) are 87 R between them. Read against the whole day rather than against the stop, the
ceiling is 338.9 R, and it is a ceiling: a plan with a resting stop does not get it. By side the
conditional figure is LONG 122.7 R over 27 rows and SHORT 26.6 R over 18, which is class H seen
from the far end.

**Measured, was there a way.** Four candidate families were in hand when each signal was
written: the `## KEY LEVELS & TRIGGERS` block of its own brief (VAH, POC, VAL, the call wall, the
put wall, and the liquidity levels), the trigger's stacking and pulling prices, ATR multiples, and
the prior day's and prior cash session's extremes. Every candidate on the signal side past entry was
raced against the stop with the scorer's own race. Hit rates by family: trigger 19 of 38 (50%),
key level 39 of 94 (41%), ATR 46 of 148 (31%), prior day and prior cash 13 of 69 (19%). Ten of
the 45 signals had a candidate past the mechanical T3 that the tape reached before the stop, and
on five (420, 421, 443, 445, 451) it was a level the brief itself printed: 420 the VAH, 421 the
VAL, 443 the call wall at 4500, 445 the POC, 451 the call wall, on whose price the put wall also
sat.

**Measured, the ladders** (`capture.md` §4). Each ladder scored as the mechanical one is, the R
of the furthest rung reached before the stop and -1 when none was, over the 45: mechanical
1R/2R/3R 39.3 R; the mechanical three plus a fourth rung at the nearest printed key level past
T3 50.7 R, falling back on no row; ATR 1/2/3 47.8 R, falling back to mechanical on the 8 rows
with no ATR; the nearest three key levels alone 38.3 R, falling back on 15. The fourth rung is
worth 11.35 R over the week, and 8.05 R of it is 443's call wall. By side the fourth rung adds
11.05 R on LONG and 0.29 R on SHORT.

**Mechanism.** `_target_prices` (`signals/geometry.py:375`) builds the ladder as multiples of the
stop distance and receives no level at all, while the same `plan_trade_geometry` call at
`ai/orchestrator.py:3760` already passes the structural level set in for stop selection. The
level set is machine-readable where the brief prints it (`ai/mech_directive.py:1045` formats a
float). And the pipeline already moves targets onto levels: `_clamp_targets_to_blocks`
(`ai/orchestrator.py:3822`) pulls a rung that lands on or inside a Tier-A or Tier-B heatmap block
to the block's front-run price, only ever toward the entry. It moved 11 rungs on 9 rows this week,
and 5 of the 11 discarded raw prices were reached before the stop, 0.93 R given up. So the one
place the pipeline reads a level when placing a target may only shorten the target.

**Not measured and it matters.** One week and 14 rows. Three of the 14 (446, 469, 472) were
stopped hours after T3, so a fourth rung on them is a race against a stop the plan never moved;
the ladder table scores that race as it happened. The gain from the fourth rung is concentrated
in one row.

**Prior.** 8.44 recorded the far end as not measured. Class G is the same finding from the near
end: the plan resolves inside the first hour's noise on both sides of entry.

## 4. Per-signal class table

Verdicts are the tape's, per target, `H` for touched before the stop and `S` for stop first. The
four-question blocks are in the per-product files. Times are UTC.

| id | product side | tier | sent | T1 T2 T3 | classes |
| --- | --- | --- | --- | --- | --- |
| 414 | GC SHORT | MEDIUM | 09-02 02:10 | S S S | |
| 415 | GC SHORT | MEDIUM | 09-02 02:30 | S S S | E |
| 416 | GC SHORT | MEDIUM | 09-02 02:40 | H H H | D, E, F-status |
| 418 | GC LONG | MEDIUM | 09-02 03:10 | S S S | |
| 420 | GC LONG | LOW | 09-02 03:40 | H H H | E |
| 421 | GC SHORT | MEDIUM | 09-02 09:10 | H H H | F-status |
| 422 | GC SHORT | MEDIUM | 09-02 09:30 | H S S | E |
| 423 | ES SHORT | LOW | 09-02 10:10 | S S S | B |
| 424 | NQ SHORT | LOW | 09-02 10:10 | S S S | B, D |
| 425 | ES SHORT | LOW | 09-02 11:20 | S S S | B |
| 426 | ES SHORT | LOW | 09-02 11:40 | H S S | B, D, E, F |
| 427 | ES SHORT | LOW | 09-02 12:00 | S S S | B, E |
| 439 | NQ SHORT | MEDIUM | 09-02 15:10 | S S S | D |
| 440 | NQ SHORT | MEDIUM | 09-02 15:30 | H H S | D, E |
| 441 | NQ LONG | LOW | 09-02 20:10 | S S S | B |
| 442 | NQ LONG | LOW | 09-02 20:40 | H H S | B, E |
| 443 | GC LONG | MEDIUM | 09-03 02:10 | H H H | |
| 444 | NQ LONG | LOW | 09-03 05:20 | S S S | B, D |
| 445 | NQ LONG | LOW | 09-03 05:30 | H H H | B, E |
| 446 | NQ LONG | LOW | 09-03 05:50 | H H H | B, D, E, F-status |
| 447 | NQ SHORT | LOW | 09-03 10:10 | S S S | B, D |
| 451 | ES LONG | LOW | 09-03 13:10 | H H H | B, D |
| 452 | NQ LONG | LOW | 09-03 13:10 | H H H | B, D |
| 459 | ES LONG | LOW | 09-03 13:40 | H H S | A-PAST-T1, E |
| 461 | NQ LONG | LOW | 09-03 13:50 | H S S | A, B, D, E |
| 463 | GC LONG | MEDIUM | 09-03 17:10 | S S S | D |
| 464 | NQ LONG | LOW | 09-03 19:10 | S S S | B |
| 465 | NQ LONG | LOW | 09-03 19:30 | S S S | B, E |
| 466 | NQ LONG | LOW | 09-04 06:10 | S S S | B, D |
| 468 | NQ LONG | LOW | 09-04 06:40 | S S S | B, D, E |
| 469 | NQ LONG | LOW | 09-04 07:00 | H H H | B, D, E, F-status |
| 470 | ES LONG | LOW | 09-04 07:10 | S S S | B, D |
| 471 | GC SHORT | LOW | 09-04 07:10 | S S S | D |
| 472 | NQ LONG | LOW | 09-04 07:20 | H H H | B, D, E, F-status |
| 473 | GC SHORT | LOW | 09-04 07:30 | S S S | D, E |
| 474 | GC LONG | LOW | 09-04 08:10 | S S S | D |
| 478 | GC LONG | LOW | 09-04 14:10 | H H S | A, C, D, F |
| 479 | GC LONG | MEDIUM | 09-04 14:20 | H H H | A-PAST-T1, C, E, F |
| 480 | GC LONG | MEDIUM | 09-04 14:30 | H H H | A-PAST-T1, C, E, F |
| 482 | GC LONG | MEDIUM | 09-04 14:40 | S S S | A-DOA, C, E, F |
| 485 | GC LONG | MEDIUM | 09-04 15:00 | S S S | A-DOA, C, E, F |
| 486 | NQ SHORT | LOW | 09-04 15:10 | H H H | A-PAST-T1, C, F |
| 487 | NQ SHORT | LOW | 09-04 15:30 | H H H | A-PAST-T1, B, C, E, F |
| 488 | NQ SHORT | LOW | 09-04 15:40 | H H S | A-PAST-T1, B, C, D, E, F |
| 489 | GC LONG | MEDIUM | 09-04 17:10 | H S S | A-marginal, D |

`F-status` marks a T3 payer the live record calls INVALIDATED without a lag disagreement.
Classes G and H apply to every row and every SHORT row and are not repeated. Class K applies to
the 14 rows whose T3 column reads `H` and is not repeated; `capture.md` §1 carries the
beyond-last-target figure for all 45.

## 5. Options

Each option names the class it addresses, the count behind it, the tradeoff, and the
simplification where one exists. No code is changed by this review. The ordering is a
recommendation, and it stays mine if taken.

### O1. Fail closed on a stale tape

Addresses classes A and C: 10 constructed signals and 7 `EP` emissions.

The pipeline already computes the fact it needs: the ATR provider returns `None` when the newest
live bar is more than 180 s old. Today `geometry.py:432-438` reads that as "no floor" and ships.
Reading it as "no signal" is a one-branch change and would have declined all eight class C rows.
The `EP` path and the two class A rows that kept their ATR (459, 461, at 298 and 340 s) need the
same test on the bridge feed age, which the monitoring service already writes every tick.

The live tracker needs the same guard: `check_signal_levels()` receives the print's exchange
timestamp and can decline to judge a level when that timestamp is more than N seconds behind the
wall clock, instead of writing a `STOP_HIT` on a 40-minute-old print.

**Tradeoff.** No signals during a lag episode. This week that is 8 of 45 and 6 of 31. Five of the
eight are tape winners, and none of the five was tradeable at the printed entry, so the count
lost is smaller than it looks. The root cause of the lag is upstream of the bridge and is not
addressed by this option; it makes the pipeline honest about the lag rather than removing it.

**Simplification:** yes. It removes the "fail open" branch and its comment rather than adding a
gate.

### O2. Stop tracking a signal at T3 and sample the whole second

Addresses class F: 9 mislabelled T3 payers and 1 missed touch.

A T3 hit is terminal for the trade. Setting a terminal status there (and skipping the stop check
once it is set) is one branch and turns nine INVALIDATED rows into completed ones on next week's
record. The one-print miss (426) is closed by sampling the second's high and low rather than its
last print, which the hot loop already sees.

**Tradeoff.** None on the first half. The second half touches the hot feed loop, which is the
one place a cheap change is worth a review.

### O3. Collapse the score to the one input it has

Addresses class D: all 45.

Options in order of how much they remove:

- **(a) Delete E1 and E4 and keep E3.** Net becomes 2.0, 1.5 or 1.0; the floor and the tier
  thresholds are renumbered to match; the persisted decision loses two columns that were copies.
  Nothing the trader sees changes, because the tier already is the conviction.
- **(b) Give the score an input the directive lacks.** The trigger's side, the feed age, R in
  ATR units and the re-emission count are all in hand at decision time and all unread. This is the
  path that could make the score discriminate, and the one that costs a plan.
- **(c) Leave it.** The score is harmless as a relabelling; the cost is that every future
  "why was this MEDIUM" question has the same answer and the components table keeps suggesting
  otherwise.

**Recommendation:** (a) now, as the prefactor that makes (b) possible later without the
double-counting hiding whatever the new input does. **Simplification:** yes, and it is the
largest one available.

### O4. Test whether the first emission of a thesis should wait

Addresses class E: 22 first emissions against 23 repeats.

Before any rule: run the same 60-minute re-emission split on the 157 resolved pairs since 07-08.
It is one script on the existing `signal_events` keyed on `(signal_code, instrument)`, a Sonnet
task. If the split holds, the rule to test is that the first loop after a directive flip records
and does not send. If it does not hold, this week's 32% against 70% was noise and nothing
changes.

**Tradeoff.** Fewer signals per thesis by one. The dedup window is not the lever: the repeats are
the better signals, so widening the window would remove the wrong half.

### O5. Decide what shadow mode on ES and NQ is for

Addresses class B: 23.

The floor does not separate outcomes, so this is a volume decision and not a quality one.
Three readings: enforce and accept 4 ES and NQ signals a week instead of 27; keep shadow and
stop describing the floor as a gate on those products; or replace the floor with O3(b). The
diagnosis does not favour one; what it rules out is expecting enforce to raise the hit rate.

### O6. Put the stop and T1 at the horizon the directive was scored on

Addresses class G: all 45.

The directive was validated at the research T3 distance over 60 minutes (D504 R1). The plan
measures itself at 0.65 of an hourly ATR either side of entry. Options: raise the floor from 0.5
to 1.0 ATR; set T1 at the research T3 distance rather than at 1R; or keep the geometry and
accept that the T1 race is a coin. This is a design decision for the operator, and the week's
excursions say what the tape offered: a median 6.7 R of favourable travel over the day against a
plan that cashes its first leg at 1 R. Class K puts a number on the far end: a median 5.8 R past
T3 on the fourteen that reached it.

**Tradeoff.** A wider stop is more risk per contract at the same size, and the risk manual's
sizing rule binds on that. A further T1 is fewer T1 hits per signal and more that pay.

### O7. Unblock the trend evaluation

Addresses class H: 18 shorts. The evaluation is DE-55.

Persist `trend_1h` on the directive, which the deferred evaluation already requires, and re-run
the split. Until then, nothing in the pipeline can tell a SHORT in an up week from any other
SHORT. No new option is added here; the cost of the block is now measured at one week.

### O8. One episode emission per level per side per hour

Addresses class I: 31 `EP` rows.

The session budget is spent by bursts. A dedup keyed on the level within the product's T3
distance, per side, would have held 436 to 438 to one emission and 454 to 456 to one. The
two-minute side flip (457, 458) is the ledger changing its mind inside its own freshness window;
requiring the side to hold for a few minutes before emitting is the simpler rule and covers both.

**Tradeoff.** Fewer emissions on the best-performing path. Keep the budget and dedup the bursts
rather than lowering the budget.

### O9. Delete the construction gates or make them reachable

Addresses class J: all 45.

They have never blocked, cannot be enabled, and `H5_NO_RECIPE` on 45 of 45 says the entry is
never at a recipe anchor because the entry is the last print. Either the recipe anchors become
the entry (a design change) or H5 to H11, P3 and P4 are removed with the config flag that cannot
be set. Replace, do not accumulate.

### O10. Add a fourth rung at the nearest printed key level past the third target

Addresses class K: 14 T3 payers, and the 10 signals that had a reachable price past T3 in hand.

The level set is already typed where the targets are built, and the ladder with a fourth rung at
the nearest key level past T3 scored 50.7 R over the week against the mechanical 39.3 R, falling
back on no row. The clamp's toward-entry rule stays as it is: it cost 0.93 R this week against the
11.35 R the extra rung would have taken, and a rung pulled onto a block's front-run price is a
rung that fills. The change is one more entry in the ladder, sourced from the same structural set
the stop already reads, so the card carries four targets instead of three.

**Tradeoff.** 8.05 of the 11.35 R is one signal, 443's call wall at 4500, so the week's gain is
one row and a rule cannot be calibrated on it. The card grows by a line. Three of the fourteen
(446, 469, 472) were stopped hours after T3, and a fourth rung changes nothing before T3 is
reached, so it neither helps nor harms the 31 rows that never got there. On SHORT it added 0.29
R, which is class H again. **Simplification:** no; it adds a rung. It sequences after O6, because
moving T1 out to the directive's horizon moves T3 and therefore which level is "past" it.

## 6. New against prior

| class | prior finding | status |
| --- | --- | --- |
| A feed lag at send | none in the digest; path loss known as infrastructure | new |
| B shadow floor sends the refused | 8.32, 8.39 predict it | first measurement on the emission path |
| C ATR stale, floor open | none | new |
| D score restates the directive | 8.37, 8.39 on the directive itself | new for the score |
| E repeats beat originals | none | new, one week |
| F live record | 8.35 E on the record's keying | new mechanisms |
| G plan inside hourly noise | 8.38 adjacent | new |
| H shorts in an up week | DE-55 | prior, cost now measured |
| I `EP` bursts | 8.32, 8.34 on thresholds | new shape |
| J construction inert | none in the digest | new for this review |
| K plan stops at the third target | 8.44 named the far end as not measured | new, the operator's second ask |

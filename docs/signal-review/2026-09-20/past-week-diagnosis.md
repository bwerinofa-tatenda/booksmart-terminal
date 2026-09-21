# Past-week diagnosis: the 30 signals since the 09-14 deploy

Written 2026-09-21. The operator narrowed the question to the signals since the last major
deployment (ruling in `tasks/operator-rulings.md`, 2026-09-21). The window is
`generated_at >= 2026-09-14T16:35:00Z`, the first minute after the running image was built.
The month-wide diagnosis in `diagnosis.md` stands as the comparison set. The measurements are in
`past-week.md` (Leg C); this file is the reading of them, plus three checks I ran on top.

## Verdict

The week has the same root fault as the month and two faults of its own.

1. **Same root: the side carries no information.** 13 of 30 reached T1 before the stop. A 1R stop
   against a 1R first target is a coin, and 13 of 30 is a coin. T2 and T3 land on the no-edge
   count as well (8 against 9.0 expected, 7 against 6.8).
2. **Week-specific, platform: ES and NQ ran the whole window on a contract the market had left.**
   That produced their 10 signals on Monday evening and then no signal at all for four days.
3. **Week-specific, construction: the plans are too small to trade.** The median signal was decided
   8 minutes after it was generated, and 12 of 30 inside 5 minutes.

So for this window the answer to "pipeline, analysis, or emission" is: the analysis has no edge
(unchanged), and the platform and the construction step each added a fault of their own. The
emission score is not where it goes wrong: it neither helps nor hurts.

## Layer by layer, against the month

| Layer | Past week (n = 30) | Month since 09-01 (n = 125) | Delta |
| --- | --- | --- | --- |
| T1 before stop | 13/30, 43% (null 44%, z -0.09) | 51/125, 41% (pre-deploy z -1.10) | same |
| From the emission close (2b null) | z -0.03 (n = 27) | pre-deploy z -2.82 | week sits AT the coin, month sat below it |
| Side right at 240 min | 19/27, 70%; GC 16/20 | 38% | better, but see "What the 70% is" |
| 1-sigma stop in place of the printed one | T1 50% (n = 30); 50% at 2 sigma, 48% at 3 | 36% | a coin at every stop width |
| Score and tier | LOW 8/18, MEDIUM 5/12 | no discrimination | same |
| Conviction | WEAK 3/11, MODERATE 9/18 | flat | the only lean, 11 rows |
| Born decided | 3/30, all three lost | 20/125 | same defect |
| Stop in one hour's noise | GC 0.34 to 1.04, median 0.55; ES and NQ 0.02 to 0.26 on 9 of 10 | median 0.49 | ES and NQ far tighter |
| After a stop: T1 or the adverse mirror within 240 min | 16/27 against 17/27 | 54% against 70% | the stop marks no level |
| Panel blind spots | `volume_profile` degraded 307/307; delta NEUTRAL on 26/30 signals | 892/892; 93/125 | delta voted less |
| ES and NQ emission | 10 signals, all within 3.5 hours of the deploy, then 927 `MECH_WAIT` and 0 `GATED` | emitting | new fault |

## The ES and NQ fault: the contract was already dead on Monday

Measured 2026-09-21, `public.minute_bars`, daily volume:

| Day | ESU6 | NQU6 | GCZ6 (control, not expiring) |
| --- | --- | --- | --- |
| Tue 09-08 to Fri 09-11 | 1.26M to 1.51M | 470K to 543K | 116K to 178K |
| Mon 09-14 | 713,835 | 295,768 | 150,504 |
| Tue 09-15 | 256,465 | 90,745 | 136,867 |
| Wed 09-16 | 159,515 | 85,254 | 227,120 |
| Thu 09-17 | 100,069 | 30,671 | 155,297 |
| Fri 09-18 | 7,074 (tape ends 13:29Z) | 2,783 | 123,292 |

There is no `ESZ6` or `NQZ6` bar in the table at all. Volume left September from Monday 09-14, the
day of the deploy, and both products stayed pinned to it. Gold, which was not expiring, kept its
volume, so this is the contract and not the week.

Mechanism, read in `ai/mech_dimensions.py` (`_svi_stale_class`): SVI runs on a volume clock, and
`stale_clock` means a bucket is taking longer than the stall limit to fill. On a contract that has
lost 83% to 93% of its volume the buckets stop filling, SVI goes degraded (`stale_clock` on 78 of
102 ES panels and 81 of 102 NQ panels, against 14 of 103 on GC), a continuation regime needs a live
SVI, and every attempt ends `MECH_WAIT`. The directive named a side on 1 of 35 ES panels that had
one. So the four-day silence was not the pipeline being selective. It was starved.

The 10 Monday signals came off the same thinning tape. Nine of the ten carry a stop under 0.3 of
one hour's noise, and seven were decided within 5 minutes.

This is the same root cause as the 09-18 expiry outage, starting four days earlier than that task
dates it. The repoint is owned by `tasks/platform-freeze-2026-09-18.md` (phase A), which is waiting
on the operator's go-ahead. Checked 2026-09-20T23:09Z: GC has bars to 23:07Z, ES and NQ have none
since 09-18T13:29Z. **ES and NQ are dark now and stay dark until that phase runs.**

## Where the 17 losses came from

| Group | Rows | What happened |
| --- | --- | --- |
| NQ longs, Mon 18:10 to 19:10Z | 554, 555, 556, 557 | Four longs in an hour while NQ fell 130 points. Regime `CONTINUATION_UP`. SVI and liquidity both voted long; price went the other way throughout |
| GC shorts, Wed 14:10 to 14:50Z | 577, 578, 579, 580 | Four shorts in 40 minutes while gold rose 21 points. Regime `CONTINUATION_DOWN`. SVI, liquidity, and options all voted short. Stopped in 1 to 19 minutes |
| ES and NQ reversal-top shorts, Mon | 549, 550, 552 | Stops of 0.07 to 0.15 of an hour's noise, hit in 1 to 5 minutes, targets reached minutes later |
| GC, single calls | 560, 566, 571, 584, 587, 588 | Stopped in 8 to 173 minutes; five of the six reached T1 later |

Eight of the 17 losses are two episodes. In both, the flow dimensions agreed with each other and
price moved against them for the whole run. Aggressive flow one way with price going the other way
is absorption, and the panel read it as continuation: nothing in the directive checks that price is
going the way the regime label says. The re-emission itself is not the fault (a run of three longs,
588 to 590, reached T3 on all three after 588's early stop). The fault is that a continuation call
is never tested against price, so a wrong one is re-sent until the flow reading changes.

This is the week's version of the month's finding. It does not show as a prior-60-minute-move
effect in this window (against the move: 10 of 17 losers, 7 of 13 winners), and at 30 rows it could
not.

## What the 70% is

GC's side was right at 240 minutes on 16 of 20, which looks like an edge that the stops waste. It
is not yet one. The 20 rows are about 12 separate calls. The mean 240-minute move is +0.42 of an
hour's noise, and the four shorts of 09-16 supply more than all of it (+12.1 of the +8.4 total):
they were stopped within 19 minutes, and gold then fell 48 points in the two minutes after the
18:00Z rate decision (4404.2 at the 18:00Z open to a 4356.3 low in the 18:01Z bar). Those four rows read "T1, T2, T3 reached at minute 231" for that reason alone.
Without them the mean is negative. Wider stops do not rescue it either: T1-first is 50% at a
1-sigma stop, 50% at 2, and 48% at 3.

## Measured and left alone: breakeven at T1

Five GC shorts took T1 and then the stop (561, 562, 567, 569, 586), none getting past 0.83 of the
way to T2. Moving the stop to entry at the T1 touch saves those five and scratches 10 of the 13
T1-first rows, including 7 of the 8 that went on to T2. It costs more than it saves.

## Work order for this window

| # | Item | Layer | Why it ranks here | Whose call |
| --- | --- | --- | --- | --- |
| 1 | Repoint ES and NQ to December (platform-freeze phase A) | platform | Two of three products emit nothing until it runs | operator go-ahead, already pending |
| 2 | Test a continuation call against price before it is sent (absorption check on SVI and liquidity) | analysis | 8 of 17 losses; it is also the month's one credible lead, since the only input that compares flow to price response (`cumulative_delta`, UNREWARDED) was the only one with a spread | design, then a plan |
| 3 | A floor on plan size in noise units, and re-anchor a plan whose entry the tape has already left | construction | Median life of 8 minutes; 3 born decided; ES and NQ stops at a tenth of an hour's noise | design, then a plan |
| 4 | Un-blind the panel: `volume_profile` never votes, delta rarely does, and SVI goes `stale_clock` without reporting a fault | analysis | The side is set by two or three votes. Item 1 removes this week's cause of the SVI stall, not the condition: GC still stalled on 14 of 103 panels, and the next expiry repeats it | plan |
| 5 | Edge screen per dimension state (the month's item 1) | analysis | Still the root-cause item and the only route past the coin; it is last here only because this week adds no evidence for it. It needs the month's data | plan |

Items 2 and 3 do not lower the number of emissions. Item 2 changes which way a call is read; item 3
changes how a plan is drawn.

Against the month's order in `diagnosis.md`: its item 1 is item 5 here, its item 3 is item 4, and
its items 4 and 5 (born decided, stop selection) are item 3. Its item 2, alignment with the prior
hour's move as an input, is not dropped: it did not replicate in this window (10 of 17 losers and 7
of 13 winners were against the move), so it rides with item 2 as a second price-response input and
is tested forward beside it.

## The 80% target, on this window

Unchanged from `diagnosis.md`. With no edge the hit rate is set by the ladder: 50% at 1R, 33% at 2R,
and 25% at 3R, and the week printed 43%, 27%, and 23%. Nothing in these 30 rows is a filter that
lifts it; the best cell is 9 of 18 for MODERATE conviction.

## What this window cannot show

Whether the 09-14 deploy changed signal quality. Thirty rows leave the T1 rate anywhere in the span
25% to 62%, and 20 of the 30 are one product while the other 10 are one evening. The three deploy changes on the signal path
(the break-accept fade D565, the expiration-ledger settle, the narrative shadow record) cannot be
told apart from noise at this n, and no `config/` or `skills/` commit landed in or after the window.

## Two corrections to `past-week.md`

- It says the repo has no macro calendar. It has one: `src/booksmart/news/calendar.py` and
  `booksmart_data.news_items`. No constructed signal was generated within 30 minutes of an impact-3
  USD release in the window; 577 to 580 were generated 3 hours 10 minutes to 3 hours 50 minutes
  before the rate decision.
- Found while checking that: **every stored calendar time is four hours late.** The store has the
  FOMC statement at 22:00Z on 09-16; the tape prints it at 18:00Z (2,517 lots and a 34-point bar in
  that minute, 77 lots at 22:00Z). The feed serves UTC wall times (`12:30pm` for US jobless claims,
  fetched 2026-09-21) and `_ff_to_utc` reads them as New York time. No rule, gate, or score reads
  the calendar, so no emission moved because of it. What it does reach is text: the directive's
  `CAUTION: <event> in N min, stand down into the print` line and the brief context, both of which
  therefore name a release four hours after it happened. Recorded as D575 with the fix shape and
  its trigger.

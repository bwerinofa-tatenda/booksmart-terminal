# Funded-account strategy for F1 and F3: pass the evaluation, then take payouts

Operator, 2026-10-21: *"the task was to find optimal conditions for the algo to pass evals and
secure payouts. first find the formulate a trading strategy for these algos, then pause before the
backtesting."* The firms' rules are in `tasks/prop-eval-rules-2026-10-21.md`.

## STATUS

- **STATUS:** formulated, and paused before the backtest as the operator asked. Nothing is bought,
  built or simulated.
- **LAST UPDATED:** 2026-10-22 (size-down rule measured, **Size down after a losing day**)
- **DONE:**
  - `c1ae64eb`: the firms' rules, `tasks/prop-eval-rules-2026-10-21.md`.
  - The commit that adds this file (`git log --oneline -1 -- tasks/prop-eval-strategy-2026-10-21.md`):
    this strategy, `tasks/prop-eval-strategy-2026-10-21/facts_probe.py` and `pass_math.py`, and the
    rules doc corrected (its size, day-limit and drawdown claims were wrong).
- **NEXT:** wait for the operator's go, in words, on the backtest. On a go, write
  `tasks/prop-eval-strategy-2026-10-21/account_sim.py` as **The backtest, after a go** describes,
  and run it from the repo root with
  `$env:PYTHONPATH="scripts;src;tasks/bias-backtest-optimise-2026-10-21"`.
- **DECIDED:**
  - The signal rules of F1 and F3 don't change for the evaluation (P1, P9).
  - 50K accounts only; 25K is out at 2 micros (P7).
  - F1 goes first at every firm; F3 runs only after F1 and never on an intraday-trailing account
    (P7, P8, P13).
  - 2 micros an entry is the size. 3 micros is a sensitivity row, not a candidate, because size is a
    bet on the sign of the edge (P14).
  - Topstep's consistency rule is read as the stricter of its two wordings, a hard cap of $1,650 on
    the best day (P16).
  - Funded stage: no payout before the drawdown locks, then keep a $2,000 cushion (P15, P19).
  - A variant is chosen under the holdout drift, never the in-sample drift (P10, P11).
  - Need check for a review: none now. The next step is a read-only measurement. A plan review is
    due before any money is spent or any product code is planned.
- **OPEN:**
  - The operator's calls: buy now or wait, which firm, and a go on the backtest
    (**Decisions for the operator**).
  - Tradeify's and MyFundedFutures' fees per micro were not found; the backtest runs them at Topstep's
    and at the engine's $1.00 (P5).
  - Whether a Topstep trader can decline the Live Funded call-up, which ends the automation (P20).
  - Topstep's 50K XFA scaling plan is published only as a chart image; its example is 20 micros at
    the start, so F3's peak of 7 fits if that is the first tier (P3).
  - MyFundedFutures' funded consistency rule, if any, is not known.
  - How many accounts each firm allows at once, and whether a copier is allowed, was not researched.
    It doesn't matter until the edge is shown (anti-goal 4).

## CONTRACT

Not frozen.

1. A strategy for F1 and F3 for the evaluation and the funded stage. Each rule cites a firm rule
   or a measured fact.
2. A variant grid and the criterion that picks from it, written before any result exists.
3. The backtest method that decides between the variants, run only after a go.
4. The engineering the strategy needs before it can trade, named but not started.

Done when: every rule in **The strategy** cites a Premises row; the grid and the criterion are in
this file before any backtest number; no simulation of the overlay has run.

Anti-goals are in their own section below.

## Premises

Moments are from `facts_probe.py` over 23 sessions, 09-21 to 10-21 (replayed runs to 10-19, live
runs after). Run it from the repo root with
`$env:PYTHONPATH="scripts;src;tasks/bias-backtest-optimise-2026-10-21"; python tasks/prop-eval-strategy-2026-10-21/facts_probe.py`.
`pass_math.py` runs with no path.

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | F1 and F3 trade 2 micros an entry: TP1 takes 1 at 2 ATR, TP2 takes 1 at 3 ATR, the stop is 1.5 ATR, breakeven after TP1, and the day stops per product at 3 losses or -3R | mechanism | `scripts/bias_backtest.py:95-103`, `_slots` at `:569` | 2026-10-21 |
| P2 | The first entry risks a median $111 on GC and $120 on NQ; p90 $171 to $190; the largest $280 | measured | facts_probe, risk table | 2026-10-21 |
| P3 | Peak open micros across GC and NQ: 4 for F1, 7 for F3 | measured | facts_probe, exposure table | 2026-10-21 |
| P4 | No trade was open at 16:10 ET or over a weekend; 1 trade in about 250 closed inside its fill minute | measured | facts_probe, exposure table | 2026-10-21 |
| P5 | Topstep charges $1.92 a round trip on MGC and $1.22 on MNQ, all in; the engine charges $1.00 | observed | [Topstep fees](https://help.topstep.com/en/articles/8284213-topstepx-commissions-and-fees), fetched 2026-10-21; `bias_backtest.py:100`, `:698` | 2026-10-21 |
| P6 | Daily P&L, one account: F1 mean $174, sd $420, worst -$569, best $1,127 (28% of the total), 12 days of $150 or more, 6 losing days. F3 mean $202, sd $551, worst -$640, best $1,610 (35%), 10 days of $150 or more, 10 losing days | measured | facts_probe, daily table | 2026-10-21 |
| P7 | With open positions marked at the adverse extreme each minute, the drawdown below the best end-of-day balance is $1,035 for F1 and $1,503 for F3 | measured | facts_probe, marked drawdown table | 2026-10-21 |
| P8 | Below the running close-marked high (a lower bound for intraday trailing), the drawdown is $1,316 for F1 and $1,982 for F3; the worst fall inside one session is $569 for F1 and $1,446 for F3 | measured | facts_probe, marked drawdown table | 2026-10-21 |
| P9 | At the engine's fees, F1's mean is +0.143R (clustered t 2.41) and F3's +0.156R (t 2.07); after 10-02 the means are +0.013R and +0.007R | measured | facts_probe, edge table | 2026-10-21 |
| P10 | At Topstep's fees, F1's mean is +0.131R (t 2.22) and F3's +0.143R (t 1.90); after 10-02 they are +0.001R and -0.006R | measured | facts_probe, edge table | 2026-10-21 |
| P11 | The Asia C1 and London K1 framing was picked on 10-21, after every session to 10-19 was seen, so no session before 10-21 is a clean holdout for F1 or F3 | observed | `git show -s --format=%cI d6b3a4f1`; `REPLAY_DISCOVERY_LAST` at `bias_backtest.py:105` | 2026-10-21 |
| P12 | The engine fills an entry one tick worse than the next bar's open, a stop one tick through its level, and a target on a touch with no slippage | mechanism | `bias_backtest.py:635`, `:646`, `:654-656` | 2026-10-21 |
| P13 | Under a continuous approximation, a 50K pass is 25% at Topstep, 24% at Tradeify Select and 22% with no lock when the drift is zero; F1 is 89% at its in-sample drift at Topstep's fees and 13% with no gross edge; F3 is 75% and 16% | mechanism | `python tasks/prop-eval-strategy-2026-10-21/pass_math.py` | 2026-10-21 |
| P14 | Smaller size passes more often when the drift is positive and less often when it is negative; at zero drift size doesn't change it | mechanism | pass_math, 2-micro and 3-micro rows | 2026-10-21 |
| P15 | At zero drift, a Topstep XFA's expected total withdrawals equal the loss the firm absorbs, D/e = $736 before the split, if no payout is taken before the MLL locks | mechanism | martingale argument in pass_math's docstring and last line | 2026-10-21 |
| P16 | Topstep's Combine consistency article says the best day must stay at or below 55% of the profit target ($1,650 on a 50K) and gives a formula that divides by total profit instead | observed | [Topstep consistency](https://help.topstep.com/en/articles/8284208-consistency-at-topstep), fetched 2026-10-21 | 2026-10-21 |
| P17 | Topstep's funded standard payout needs 5 winning days of $150 or more and pays up to 50% of the balance, at most $2,000 on a 50K; each payout moves the MLL to $0 for good | observed | [Topstep payout policy](https://help.topstep.com/en/articles/8284233-topstep-payout-policy), fetched 2026-10-21 | 2026-10-21 |
| P18 | Tradeify Select Flex 50K funded: $2,000 end-of-day trailing that locks at $50,100 once the end-of-day balance reaches $52,100; no daily loss limit and no consistency; 5 winning days of $150; up to 50% of profit, at most $2,500; split 90/10; 20 micros at the start | observed | [Tradeify Select payouts](https://intercom.help/tradeify/en/articles/12853966), fetched 2026-10-21 | 2026-10-21 |
| P19 | With drift mu and sd sigma, ruin from a cushion c is exp(-2 mu c / sigma^2): for F1 at its in-sample drift at Topstep's fees, 2.6% from $2,000 and 16% from $1,000 | mechanism | arithmetic on P6 and P10: 2 x 161 / 420^2 = 0.00183 per dollar | 2026-10-21 |
| P20 | Topstep doesn't allow automation on Live Funded and bans running a bot from a VPS, VPN, or remote server | observed | [TopstepX API Access](https://help.topstep.com/en/articles/11187768-topstepx-api-access) | 2026-10-21 |
| P21 | Tradeify forbids using the same automated strategy at another firm, may ask for a live video of the trader enabling it, and on a funded account pays only if over 50% of trades and of profit come from holds over 10 seconds | observed | [Tradeify guidelines](https://intercom.help/tradeify/en/articles/10468318-guidelines-for-traders) | 2026-10-21 |
| P22 | MyFundedFutures' funded accounts must be flat from 2 minutes before to 2 minutes after FOMC, FOMC minutes, NFP, and CPI | observed | [MFFU news policy](https://help.myfundedfutures.com/en/articles/8230009-news-trading-policy) | 2026-10-21 |
| P23 | The news guard flattens 300 s before a high-impact USD calendar event and blocks entries within 300 s of one; 2 legs of each case closed on it | measured | `NEWS_GUARD` at `bias_backtest.py:101`, `EVENTS_SQL` at `:77`; facts_probe exit-reason table | 2026-10-21 |
| P24 | The calendar holds no USD event in the week of 09-21; the weeks around it hold 4 to 11 | measured | `select date_trunc('week', event_time)::date as week, count(*) filter (where impact = '3') as impact_3, count(*) as all_usd from booksmart_data.news_items where kind = 'econ_event' and country = 'USD' and event_time >= '2026-09-14' group by 1 order by 1`: weeks 09-14, 09-28, 10-05, 10-12, 10-19 hold 4, 5, 7, 11, 5 rows; 09-21 is absent | 2026-10-21 |
| P25 | Nothing in `src/` or `services/` places an order | observed | Grep for `NewOrder\|new_order\|PlaceOrder\|place_order\|RequestNewOrder\|OrderPlant` over `{services,src}/**/*.{cs,py}`: no files | 2026-10-21 |
| P26 | At a fixed mean and per-session variance, the clustered t grows with the square root of the sessions: F1 at Topstep's fees reaches t 2.0 in about 19 forward sessions if +0.131R is real, and about 75 if the real mean is half that | mechanism | (2 / 2.22)^2 x 23 and (2 / 1.11)^2 x 23, on P10 | 2026-10-21 |

## The situation

F1 and F3 made $4,002 and $4,638 over 23 sessions at 2 micros (P6), which is more than a 50K
target. That is the in-sample result. The framing was chosen after these sessions were seen (P11),
and the sessions after 10-02 averaged +0.001R for F1 and -0.006R for F3 at Topstep's fees (P10).

So two things are true at once, and the strategy is built for both:

- **If the edge is real**, F1 passes a Topstep 50K about 89% of the time (P13), and the job is to
  not fail on a rule that isn't the drawdown.
- **If it isn't**, no overlay lifts the pass rate much above the 22 to 25% that the firm's
  structure gives a zero-drift account, and the fees pull it to 13 to 16% (P13). The job then is to
  lose as little as possible finding out.

A strategy can make the bot rule-proof and spend the drawdown well. It can't create edge.

## The strategy

### 1. The signals don't change

F1 and F3 run as tested: the bias trigger, the 1.5 ATR stop, both targets, breakeven, the flip exit,
the per-product limit of 3 losses or -3R, the news guard, Asia C1 and London K1, US off (P1). Tuning
them to the 23 sessions to raise the pass rate would select on the same sessions the framing came
from (P11).

### 2. Where to run it

| | Topstep 50K | Tradeify Select Flex 50K | MyFundedFutures Rapid EOD 50K | MyFundedFutures Rapid 50K |
|---|---|---|---|---|
| Zero-drift pass | 25% | 24% | 22% (no lock found) | 22% |
| Consistency in the evaluation | best day at most $1,650 (P16) | best day at most 40% of profit | 30% | 50% |
| F1's best day, $1,127 | fits | fits at the $3,000 target | needs $3,757 of profit | fits |
| F3's best day, $1,610 | fits, $40 to spare | needs $4,025 of profit | needs $5,367 | needs $3,220 |
| Drawdown that breaches | end of day, trailing | end of day, trailing | end of day, trailing | end of day in the evaluation; **intraday, trailing, when funded**: F3's lower bound is $1,982 of $2,000 (P8) |
| Order route | TopstepX API | Tradovate, NinjaTrader and others (third-party list) | Tradovate, NinjaTrader and others (third-party list) | the same |
| Constraint | no VPS; automation ends at Live Funded (P20) | the bot can't run at any other firm (P21) | flat around Tier 1 news when funded (P22) | the same |

**My recommendation: F1 on a Topstep 50K first.** Its structure gives the best zero-drift pass, its
consistency rule is a fixed cap that a profit stop handles without stretching the evaluation, it
has one documented API to build against, and an abandoned attempt costs a month's fee. Tradeify is
an either-or with the other two (P21), so it's the second choice. MyFundedFutures' Rapid EOD 30%
rule binds on F1's ordinary good days. The choice of firm, and whether to buy, are the operator's.

**F3 waits for F1.** At every drift F3 passes no more often than F1 (P13), one F3 session fell
$1,446 on marked equity, 72% of the drawdown (P8), and its mean after 10-02 at Topstep's fees is
negative (P10).

**25K is out at this size.** F1's drawdown below its best end-of-day balance, $1,035, is over a
25K account's $1,000 (P7). One micro an entry would fit but has no TP2 runner (P1), so it is a
different strategy with no test behind it.

### 3. Evaluation stage: the account overlay

These rules sit on top of the signals and act on the whole account, both products together.

| Rule | Setting | Why |
|---|---|---|
| G1 day loss stop | flatten both products and stop for the session when realized plus marked P&L reaches -$600 | One session can't take more than 30% of the $2,000 drawdown. It wouldn't have fired on F1's observed path, whose worst session fell $569 (P8); it fires on F3's add-on swings, up to -$1,446 (P8). Topstep's optional $1,000 pause is never reached |
| G2 day profit stop | flatten and stop when the session's marked P&L reaches the cap: Topstep $1,450; Tradeify Select $1,050; MyFundedFutures Rapid $1,350; Rapid EOD $800 | Keeps the best day under the consistency limit with about $200, $150, $150 and $100 of room for a runner that moves past the cap before the flatten fills (P16). At Topstep it is required, because the rule reads as a hard cap; at the ratio firms it is a variant (G2 off means trading on until the ratio holds) |
| G3 target stop | stop trading once the profit is at least $3,050 and the minimum days and consistency are met | Each trade after the target can only fail the account |
| G4 flat time | flat by 16:05 ET every day and by 16:55 ET on Friday | A backstop. No trade crossed 16:10 ET or a weekend (P4), and Topstep's day ends at 16:10 ET |
| G5 news | keep the 300 s guard, and add the Tier 1 events (FOMC, FOMC minutes, NFP, CPI) as a fixed schedule beside the calendar feed | The guard already exceeds MyFundedFutures' 2-minute window (P22, P23), but it is only as complete as the calendar, which missed a whole week (P24) |
| G6 size | 2 micros an entry; F3's add-ons as tested | The firms' caps are 20 micros and up (P3, P18); size is a bet on the sign of the edge (P14) |

Tradeify's 10-second rule needs nothing: 1 trade in about 250 closed inside its fill minute (P4).

### 4. Funded stage: the payout policy

1. **The same signals and G1, G4, G5, G6.** G2 comes off where the payout path has no
   consistency rule: Topstep's standard path (P17) and Tradeify Select Flex (P18). F1 had 12 days of
   $150 or more in 23 sessions (P6), so the 5-day gate opens about every 10 sessions.
2. **No payout before the drawdown locks**: a Topstep balance of $2,000 (the MLL then sits at $0),
   or Tradeify's end-of-day balance of $52,100. A Topstep payout moves the MLL to $0 (P17), which
   throws away whatever trailing room is left. At zero drift the expected total withdrawal equals
   the loss the firm absorbs (P15), so an early payout lowers it; with a real edge, a bigger cushion
   lives longer (P19).
3. **After the lock, keep a $2,000 cushion and withdraw the excess** at each eligibility, within the
   cap: at Topstep, min(balance - $2,000, half the balance, $2,000), on the XFA balance, which
   starts at $0. At a real edge this cuts the
   ruin chance from 16% at $1,000 to 2.6% (P19). At zero drift the cushion doesn't change the
   expected total (P15), so the choice costs nothing if the edge is absent.
4. **Topstep ends the automation at Live Funded** (P20). The Express Funded account is the bot's
   whole Topstep life unless the call-up can be declined (OPEN).

### 5. What it is worth with no edge

At zero drift a Topstep attempt is worth about
0.25 x (0.9 x $736 - $149 activation) - $49 per month of the attempt = $128 - $49 per month (P13,
P15). That is positive for an attempt of one or two months, below zero from about three, and below
zero throughout once the fees turn a zero gross edge into a negative drift (P13). So with no edge an evaluation is a
priced test of the edge, not income.

## Variants, named before any result

Two settings vary. Everything else is fixed as written above.

| Firm | Algo | G1 | G2 | Cells |
|---|---|---|---|---|
| Topstep 50K | F1, F3 | -$600, off | on (required) | 4 |
| Tradeify Select Flex 50K | F1, F3 | -$600, off | on, off | 8 |
| MyFundedFutures Rapid EOD 50K | F1, F3 | -$600, off | on, off | 8 |
| MyFundedFutures Rapid 50K | F1 only | -$600, off | on, off | 4 |

Each cell runs under three drifts: as measured; shrunk to the mean after 10-02 at the firm's fees;
and no gross edge, where only the fees remain. Size at 3 micros runs once, for the chosen cell, as a
sensitivity row.

## Size down after a losing day: measured after the grid, a candidate only

Operator, 2026-10-21: *"consider the approach of sizing down after a drawdown day (floor = 1
micro), how would f1-3 perform from september to now"*. Measured 2026-10-21 with
`tasks/prop-eval-strategy-2026-10-21/size_down.py` (same `PYTHONPATH` as **NEXT**). The data starts
09-21, so 23 sessions; bars to 10-21 15:52Z.

A losing day is the account's net for the CME session, GC and NQ together. A 1-micro trade is each
entry's TP1 leg alone (2 ATR target or the stop, no runner). The trade list is the 2-micro one, so
the per-product limit of 3 losses or -3R fires where it fired at 2 micros. Drawdown is on day
closes, so it reads lower than the trade-by-trade figures in Premises.

| Algo | Rule | Days at 1 micro | To 10-02 | After 10-02 | 10-19 on | Total | Worst day | Max DD |
|---|---|---|---|---|---|---|---|---|
| F1 | always 2 | 0/23 | +$4,346 | -$343 | -$708 | +$4,002 | -$569 | $1,035 |
| F1 | back to 2 after a winning day | 6/23 | +$4,002 | -$115 | -$288 | +$3,887 | -$447 | $614 |
| F1 | back to 2 at a new equity high | 11/23 | +$4,002 | -$297 | -$288 | +$3,705 | -$328 | $614 |
| F2 | always 2 | 0/23 | +$4,675 | -$1,311 | -$1,050 | +$3,364 | -$790 | $2,077 |
| F2 | back to 2 after a winning day | 9/23 | +$4,558 | -$795 | -$567 | +$3,763 | -$489 | $1,370 |
| F2 | back to 2 at a new equity high | 17/23 | +$3,421 | -$1,105 | -$567 | +$2,316 | -$489 | $1,198 |
| F3 | always 2 | 0/23 | +$5,146 | -$508 | -$953 | +$4,638 | -$640 | $1,503 |
| F3 | back to 2 after a winning day | 8/23 | +$5,308 | -$484 | -$501 | +$4,824 | -$447 | $889 |
| F3 | back to 2 at a new equity high | 13/23 | +$4,827 | -$670 | -$501 | +$4,156 | -$328 | $717 |

- "Back to 2 after a winning day" cuts the drawdown 35 to 40% at about the same total.
- After 10-02 every row is still negative: the rule caps losses and adds no edge.
- Re-run 2026-10-22 with session 10-22 in progress: it was a strong winning day (2 micros: F1
  +$516, F2 +$1,427, F3 +$990), traded at 1 micro under both rules because 10-21 lost. After 10-02
  the rules then trail always-2 (F1 +$39 against +$173, F3 -$51 against +$481). The cost of the rule
  is sizing down into the rebound; 24 sessions can't say which effect dominates.
- Both rules were chosen after seeing these 23 sessions, with no holdout. If the backtest gets a
  go, this enters the grid as a G7 setting (off, after-a-winning-day) and is judged on the forward
  sessions only.

## How a variant is chosen

The criterion is the highest expected net value per attempt (expected payouts after the split, less
the evaluation and activation fees) **under the drift shrunk to the mean after 10-02**, among the
cells that breach no rule other than the drawdown on the observed 23-session path. Ties go to the
cell with fewer active rules. The in-sample drift is reported and never used to choose, because it
comes from the sessions the framing was chosen on (P11).

## The backtest, after a go

`tasks/prop-eval-strategy-2026-10-21/account_sim.py`, read-only, writing a report next to itself.

- **Input.** The F1 and F3 trades from `extend_probe` and every open position marked each minute
  with `bias_backtest._marks`, the marking `account_touches` already uses. 3 micros reruns the
  engine with `CONTRACTS = 3`.
- **G1 and G2 are truncations of a session.** At the first minute the session's marked P&L touches
  -$600 (adverse extreme) or the cap (close mark), the session ends at that value and takes no
  further trades. That is exact except for the flatten price, which takes the adverse extreme for
  G1 and the close less one tick for G2.
- **Each firm's rules as a state machine** over end-of-day balances with an intraday breach check:
  trailing threshold, lock, target, minimum days, consistency, and in the funded stage the payout
  gate, cap, split and the post-payout MLL reset (P16 to P18).
- **Paths.** First the observed 23 sessions in order, reported as its own row. Then a stationary
  block bootstrap over sessions, mean block 3 so runs of losing sessions survive, 10,000 paths a
  cell with a fixed seed. An attempt ends at a pass, a breach, or 60 sessions. A funded account runs
  120 sessions or to a breach.
- **Drift.** Shift every trade's net by a constant times its risk, so the pooled mean R equals the
  target mean.
- **Fees.** Topstep's per micro (P5). Tradeify and MyFundedFutures at Topstep's and at $1.00,
  both reported, until their schedules are found.
- **Report.** Per cell and drift: pass probability with its bootstrap interval, median sessions to
  pass, breaches by rule, fees per funded account, payouts in the first 120 funded sessions,
  survival at 120. The timing ruling of 2026-09-24 applies through the session axis: the longest
  losing run on the observed path and its bootstrap distribution, and where G1 and G2 fire by phase
  (Asia, London). No 30-minute slot reading: this is an account question and 23 sessions are thin.
- **Controls, run first.** With every overlay rule off and no drawdown, the sim's total on the
  observed path equals facts_probe's $4,002 and $4,638. Its end-of-day trailing drawdown equals
  $1,035 and $1,503 (P7). At zero drift Topstep's pass lands near pass_math's 25% (P13); the gap is
  the effect of discrete days.

## Engineering before it can trade

None of this exists, and all of it is product code that needs its own plan and a go:

1. An order route to the chosen firm: the TopstepX API for Topstep. Nothing places an order today
   (P25). It is not a Rithmic path, so the no-second-Rithmic-path rule doesn't apply to it.
2. F1 and F3 as a live module. The bias runs live, but the trigger, stops, targets, flip exit, news
   guard, per-product limit and phase framing exist only in a research script,
   `scripts/bias_backtest.py`.
3. The overlay (G1 to G6) and the payout policy as a module with each firm's rules as data.
4. The fixed Tier 1 news schedule beside the calendar feed (P24).
5. Reconciliation of the firm's positions against the bot's, and a kill switch.
6. Feed parity is not measured and it matters: the signals come from Rithmic through the bridge,
   while the firm fills on its own feed, and the backtest fills a target on a touch (P12).

## Anti-goals

1. No retuning of the signal rules, stops, targets or framing to raise the pass rate.
2. No sizing up after losses to reach the target.
3. No variant chosen by the in-sample drift.
4. No parallel evaluations or copied accounts before the forward sessions show an edge: they share
   one signal, so they fail together.
5. Nothing any firm bans: no hedging across accounts and no exploiting simulated fills.
6. No 25K at 1 micro.
7. No purchase and no product code from this task.

## Decisions for the operator

1. **Buy now or wait.** I recommend waiting. The sessions after 10-21 are the first clean holdout for
   F1 (P11). The forward reading due about 11-03 is a first look; reaching the edge bar takes about
   19 forward sessions if F1's mean is real and about 75 if it is half (P26). The order route can be
   built meanwhile, since it is weeks of work either way.
2. **Which firm.** I recommend Topstep 50K for F1 (section 2). Tradeify excludes the other two.
3. **A go on the backtest**, which is a read-only measurement script.
4. **A go on planning the engineering**, separately, when you want it.

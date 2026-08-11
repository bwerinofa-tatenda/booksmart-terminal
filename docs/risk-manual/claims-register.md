# Risk manual claims register

**The gate. Nothing enters a chapter without an entry here.**

Opened 2026-08-07. IDs run `RM-nnn`, because `R` alone is this manual's unit of risk. Claims
imported from the trader manual keep their `C-nnn` IDs
and are listed in the import table at the bottom rather than restated.

---

## The evidence classes

Eight of the nine are the trader manual's. One is new.

**You can lean on these.**

| class | meaning |
|---|---|
| `ARITHMETIC` | Follows from the account terms by calculation. Checkable with a calculator. No assumption about skill, and no measurement |
| `SPECIFICATION` | A contract or platform fact. Verifiable from a published document |
| `TESTED` | Measured here, on our own data, and descriptive rather than directional |

**These organise what you see. They do not justify a bet.**

| class | meaning |
|---|---|
| `MECHANISM` | How something works, from a reliable source |
| `CONVENTION` | Widely used, not tested here |
| `EXTERNAL` | A firm's published rule, or a figure from an outside source. Only as good as the source, and firms change rules |
| `ASSERTED` | A judgement from trading experience rather than from measurement. Admissible. **Never carries a number** |

**These are stop signs.**

| class | meaning |
|---|---|
| **`SIMULATED`** | **NEW, and it exists because this manual needs it.** A model whose inputs were assumed rather than measured. It can compare two choices at a held-constant assumption. It cannot establish that either choice makes money. **No figure carrying this label may be quoted as a chance of success** |
| `NOT MEASURED AND IT MATTERS` | A named gap |

### Why `SIMULATED` had to be added

The pass-probability table is the most persuasive thing this manual contains. Nobody measured its
two most important inputs, which are the win rate and the payoff. The trader manual's twelve
labels have no slot for that. Without a label it would read as `TESTED`, which would make it the
single most dangerous page in either manual.

---

## Measured here

### RM-001
**Claim:** On trades that reached their target, maximum adverse excursion runs to a median of
**0.25 to 0.28** of the stop. The p90 is **0.72** and the p95 is **0.87**. This holds across ES, GC
and NQ. Gold's worst winner reached 0.991.
**Class:** TESTED
**Source:** `findings/adverse-excursion-2026-08-07.md`, query `findings/harness/mae.sql`
**Sample:** GC 628 winners over 86 days, ES 169 over 27, NQ 183 over 30
**Control:** trade-weighted long win rates reproduce `research.day_base` exactly on ES (44.0) and GC
(45.5). NQ reads 45.5 against 43.96, and one extra trading day explains all of it. See the findings
document
**Testable:** YES, re-runnable from the recorded query
**Notes:** Construction bounds these values below 1.0, because a first-touch winner never touched
the stop. The bound is arithmetic. The distribution inside it is the finding. **Pre-registered at
0.30 to 0.50 and came in slightly better at 0.25 to 0.28.** The practical consequence matters. A
stop tightened to three quarters of the measured floor turns about one winner in ten into a loser.
That is the measured form of Part 9.2's rule.

### RM-002
**Claim:** On trades that hit the stop, price traded **past** it by a median of **0.065 to 0.086**
of the stop distance. The p90 is **0.30 to 0.38** and the p95 is **0.45 to 0.70**. Gold's worst
overshoot was **3.05** stops beyond the stop, a total draw of 4.05.
**Class:** TESTED
**Source:** as RM-001
**Sample:** GC 751 losses, ES 215, NQ 219
**Testable:** YES
**Notes:** **This is the correct number for the equity-limit question and it is exact for that
purpose.** An equity snapshot inside the resolving minute can read any price in that bar. **It is NOT slippage.** A stop order triggers at the stop and fills at the next available
price. Price reaching the bar low does not mean you filled there. Overshoot is an **upper bound** on
slippage. C-057 records slippage as permanently unmeasurable from fills and that remains true.
**Regular hours only.** C-060 measured a much thinner overnight book on **ES** and measured nothing
on gold, so the extension to gold is an inference. Nobody measured overnight overshoot. Pre-registered at 0.05 to 0.15 median, which held. The
pre-registration also said a p95 above 0.5 would surprise, and **ES reached 0.697**.

### RM-003
**Claim:** The short side reproduces RM-001 and RM-002 closely. Winners' MAE median 0.284 to 0.294
against the long side's 0.254 to 0.276. Losers' overshoot median 0.048 to 0.086 against 0.065 to
0.086.
**Class:** TESTED
**Source:** as RM-001
**Notes:** **This is a control and it earns its place.** The sample period fell 22.6 percent on gold,
which flatters short results throughout this research programme. It does not flatter these, so the
figures are properties of how price moves around a barrier rather than of the direction the sample
travelled.

---

## Simulated

> Every claim in this section carries assumed inputs. Read the limits section of the source document
> before quoting any of them.

### RM-004
> **SUPERSEDED 2026-08-08 by RM-034, as the evidence behind a chapter. Not withdrawn as a
> measurement.** Every figure below scores a **constant** fraction of equity, and the v2 rule is not
> constant. RM-035 measures what that difference is worth and it is about fifteen points of pass
> probability. This entry stays because it is the only record of what a flat fraction does, and
> because chapter 6 of the v2 manual cites it as the control.

**Claim:** Simulated over both evaluation phases of a **2-Step Pro** account, the rule's own size of
**0.200 percent** scores **57.5 percent** in the worst column of a 40 to 50 percent win-rate sweep,
and **84.3 percent** over 1000 days. 0.50 percent gives 50.6, 1.00 percent gives 10.8 and 2.50
percent gives **7.0**. **The simulation does not choose the number. RM-027 chooses it, and this
entry records that the simulation raises no objection.**
**Class:** SIMULATED
**Source:** `findings/sizing-simulation-2026-08-07.md`, script `findings/harness/sizing_sim.py`,
Pro run
**Assumed inputs:** win rate (swept), payoff 1.67R, up to 3 trades a day, a 200-day deadline, no
costs, independent trades, risk taken on current equity
**Measured inputs:** the draw distributions from RM-001 and RM-002
**Notes:** At 20,000 paths the standard error near 60 percent is about 0.35 points. **The 40 percent
floor of the sweep is itself an assumed edge**, because breakeven at a 1.67R payoff is 37.5 percent.

**One result cuts against the rule and the manual prints it.** Over 200 days, **0.25 percent scores
64.8 against the rule's 57.5**, which is seven points. Over 1000 days the order reverses, at 75.9
against 84.3. Three things answer the 200-day column and the first settles it. RM-013 records that
this plan sets **no time limit**, so a deadline column models a pressure the reader does not have.
Chapter 00's ratchet rule forbids a simulated number arguing the reader **larger**. And RM-006 shows
what the seven points are made of, which is paths that ran out of days rather than paths that
survived.

**REBUILT 2026-08-07 for 2-Step Pro. The previous version of this entry is void.** It published a
band of **0.33 to 0.50 percent at about 73 percent**, derived on 2-Step **Standard** terms of 5 and
10. It also said three independent routes agreed on that band. **On Pro terms they do not agree.**
The arithmetic route gives 0.200 percent, which sits below the toy model's band. Chapter 04 section
4.1 states the disagreement and says why the arithmetic route wins: it reads your own floor, and the
toy model does not.

### RM-005
**Claim:** A check on **equity** rather than on closed trades costs pass probability. On Pro terms
it costs 0.5 points at 0.20 percent risk, 1.1 at 0.33, 2.7 at 0.50, 4.7 at 0.75 and **27.6 at 1.00
percent**. At 1.50 it is 24.4 and at 2.50 it is 21.8.
**Class:** SIMULATED
**Source:** as RM-004
**Notes:** **This is the strongest argument in the manual for a small size.** It is also the one a
trader is least likely to reach alone, because a profit and loss statement never shows it. The
trades that break an account this way can be trades that won. The mechanism is not subtle. A
1.5-stop trough is a small number when one stop is a fifth of a percent of the account. It is a
fatal number when one stop is one percent.

**Halving the distance to the floor multiplied the penalty by about ten.** The same 1.00 percent row
cost 2.8 points on Standard terms and costs 27.6 on Pro. **The cliff moved down to between 0.75 and
1.00 percent**, where on Standard it sat well above. A reader who carries a Standard-era sizing habit
onto a Pro account walks into it.

**Read the 0.25 percent cell as noise.** It came out at minus 0.6, and a negative cost is not
possible. The standard error is about 0.35 points, so the true cost there is near zero.

### RM-006
**Claim:** The two failure modes pull in opposite directions. On Pro terms, at **0.200 percent** and
a 40 percent win rate, **17.6 percent of phase 1 paths run out of trading days** and only 6.7 percent
breach. At 2.50 percent, **73.2 percent breach** and none run out.
**Class:** SIMULATED
**Source:** as RM-004
**Notes:** **This entry explains RM-004's awkward result.** The seven points that 0.25 percent wins
over 200 days are almost all timeout, not survival. Its split is 11.7 breach and 7.9 timeout, so it
trades ten points of timeout for five points of breach. **A path that runs out of days loses the
evaluation fee. A path that breaches loses the account, and when funded it loses the balance too.**
Those two costs are not the same, and a reader who reads only the pass column will optimise the
wrong one. RM-013 records that the plan sets no deadline, which removes the timeout failure mode
from the real account altogether.
**Correction, 2026-08-07:** the first version of this entry quoted a balance-triggered split against
an equity-triggered headline table. The figures above are equity-triggered.
**Rebuilt the same day for Pro.** The previous figures were 24.0 timeout against 2.3 breach at 0.25
percent on Standard terms.

### RM-019
**Claim:** The 200-day deadline is a modelling input and this plan sets no time limit. On Pro terms
the 1000-day column prefers **0.10 percent**, which moves from 14.0 to **97.0 percent**, while 0.50
percent moves only from 50.6 to 50.3.
**Class:** SIMULATED
**Source:** as RM-004, the horizon sweep block
**Notes:** **A deadline only ever argues a size smaller. Its absence argues one smaller still.** At
0.50 percent the two horizons differ by 0.3 points, so that row does not notice the question at all.
At 0.10 percent they differ by 83 points, so that row is nothing but the question.
**This manual does not follow the 1000-day column down to 0.10 percent, and the reasons sit outside
the simulation.** RM-028 records the broker's minimum lot, which stops the rule long before that
size. And unlimited calendar time is not something a trader owns: RM-029 records a 30-day inactivity
rule, and no model here prices a life.
**Rebuilt 2026-08-07 for Pro.** The Standard-era version of this entry said the answer was still the
0.33 to 0.50 band. That band no longer exists. **It also said "the deadline never argues for a
larger size", which is false on Pro**: the 200-day column prefers 0.25 percent over the rule by seven
points. RM-004 and RM-006 handle that result and the manual prints it in chapter 04 section 4.6.
**SCOPED 2026-08-10 by the firm switch, and the premise is no longer settled.** The claim's second
half, that the plan sets no time limit, was read off RM-013. RM-061 supersedes RM-013 and **leaves
the time-limit row unsettled**, because nobody read the new plan page. The simulation half of this
entry is untouched, since the 200-day and 1000-day columns are the script's own inputs. What is
untouched too is the direction: a deadline only ever argues a size smaller, so an unread deadline
cannot argue one larger. RM-006's closing sentence and RM-004's first answer both read the same
premise off RM-013 and both carry the same doubt.

---

## Arithmetic

### RM-007
**Claim:** Because the maximum limit is fixed in dollars and the daily limit is a percentage of a
falling balance, the two converge. On a **3 and 6** account the crossover is **3.09 percent below the
starting balance**, which is $24,226.80 on a $25,000 account. Below it, one fully permitted day
breaches the account.
**Class:** ARITHMETIC
**Source:** `findings/barriers-arithmetic-2026-08-07.md`
**Notes:** The general form is a drawdown of `(M-D)/(1-D)`, which in units of the daily limit is
`(M-D)/(D(1-D))`. **When the maximum limit is exactly twice the daily limit this is always just over
1**: 1.03 on the 3 and 6 plan, 1.05 on the 5 and 10 plan. The plan this manual works has that shape
and so does most of the industry. **So the firm's daily limit stops protecting the account after one
maximally bad day.** It is a limit that permits ruin, and a personal daily stop is the only daily
limit that is actually a limit.
**EXTENDED 2026-08-07 by RM-030.** On any account where the maximum limit is exactly twice the daily
one, this crossover and RM-027's halving balance are **the same balance**, by identity.
**RESCOPED 2026-08-10 by the firm switch.** The sentence above used to read "Both FundingPips plans
have that shape". The worked plan is now an Alpha Capital Pro 6%, per RM-061, and it is a 3 and 6, so
**the 1.03 figure and every dollar computed from it are unchanged**. The 5 and 10 row stays as
arithmetic on a shape a reader may meet at some firm. It is no longer a second plan at the same firm,
and this register makes no claim about the other plans Alpha sells.

### RM-008
**Claim:** A rule of the form "risk 50 percent of the daily loss limit" gives three different
answers. On a 3 percent limit it risks 1.50 percent of the account. On a 5 percent limit it risks
**2.50 percent**. On an 8 percent limit it risks 4.00 percent.
**Class:** ARITHMETIC
**Source:** as RM-007
**Notes:** **A firm with a more generous limit makes the rule bet more**, which is backwards. The
defect is structural rather than numerical. The daily limit states how much the firm tolerates
before it closes the account. It says nothing about how much to bet. The rule looks conservative,
because 50 percent of a limit sounds like a margin. It is a margin against the wrong barrier.

### RM-009
**Claim:** Taking 50 percent of the **remaining** daily budget on each successive trade makes the
daily limit asymptotic: $375, $187.50, $93.75, $46.88 on a **$750** limit, cumulating to $738 after
six trades. The recovery cost rises steeply: 1.2 winning trades to reach flat after one loss,
**3.6 after two**, 8.4 after three, 18.0 after four, at 1.67R. **The recovery column is
plan-invariant**, because it is a ratio of trade sizes and both halve together.
**Class:** ARITHMETIC
**Source:** as RM-007
**Notes:** The ladder is anti-martingale and correct for survival. **The day is mathematically
unrecoverable after about the second loss.** The manual must print that. A trader who does not know
it keeps trading a day that arithmetic already closed, and that chase produces the fourth and the
fifth trade.

### RM-010
**Claim:** Size anchors to the **maximum** limit, not the daily one. Remaining MLL headroom divided
by thirty gives **0.200 percent** on a fresh 3 and 6 account, which is 6.7 percent of the daily
limit. **That last figure is plan-invariant.** A trade is always `2/n` of the firm's daily line for
divisor `n`, on any account whose maximum limit is twice its daily one.
**Class:** ARITHMETIC
**Source:** as RM-007
**Notes:** Two properties the original rule lacked. **It corrects itself.** Headroom shrinks after
losses, so size shrinks with it. That makes Part 9.3's deliberate step down automatic and removes
the trigger question that the section names as the hard part. **It scales correctly after profit.**
A static maximum limit means banked profit permanently increases headroom. The arithmetic therefore
produces the risk ramp rather than the manual adding it. **It also agrees with RM-004**, reached
independently.
**CORRECTED 2026-08-07, before any chapter used it.** The first version added "every trade after it
risks half the remaining daily budget", which carried the ladder across from the rule this manual
rejects. That is incoherent against the firm's daily limit. Half of the remaining 4.5 percent is
2.25 percent, which is over four times the first trade. **RM-020 replaces the second half of the
rule** with the day the simulation actually modelled.
**EXTENDED 2026-08-07 by RM-027, then corrected the same day by the council gate.** Read this claim
with the cap. **Headroom over thirty is the rule going down, and the cap is the rule going up.** The
cap is **equity over five hundred** and it binds at exactly the initial balance, so the divisor stops
being the operating form the moment the account is in profit.
**Rebuilt the same day for Pro.** The Standard-era version of this entry gave 0.33 percent and named
0.50 percent, from a divisor of twenty, as a ceiling. **This manual no longer carries a ceiling
above the rule.** RM-004 no longer supports one.

### RM-020
**Claim:** The daily stop is **three trades of 1R**, which is 0.60 percent of the balance. The firm's
3 percent limit is exactly 15R, so the trader stops at 20 percent of the firm's line.
**Class:** ARITHMETIC, over the simulation's own parameters
**Source:** `findings/harness/sizing_sim.py`, the `MAXTRADES` constant and the `budget` clamp
**Notes:** **Under RM-010 the day has two clean forms and RM-027 gives the boundary between them.**
Below the initial balance, three trades of headroom over thirty is exactly one tenth of headroom. At
or above it the cap binds and the day is 0.60 percent of equity, which is a fifth of the firm's line.
The 0.60 percent figure is what both equal at a fresh account. **Do not carry the tenth upward**: at
$33,571 a tenth of headroom already equals the firm's entire daily limit, and that is only 1.34 times
the starting balance. That error stood in five places for part of 2026-08-07 and the council gate
found it. **The trap is nearer on Pro than on Standard**, where the same collision sat at $45,000. No separate daily cap is needed in
either regime, and RM-026 was withdrawn for trying to add one.
**This is not a new choice. It is the trade count RM-004 assumed**, so chapter 04's number
is only true inside it. In the script `budget` clamps each trade against the firm's daily room, and
at 0.50 percent risk that clamp never binds. The modelled day is therefore a flat 3R and not a
ladder. A reader who takes 0.50 percent from chapter 04 and then trades six times a day is not
running the tested rule. **The ladder in RM-009 stays as a true statement about the operator's
original rule, and this manual does not carry it forward as the operating rule.**

### RM-021
**Claim:** A trader commits R when he **opens** a position. A winning trade does not refund it.
**Class:** REASONED, from RM-014
**Source:** this manual
**Notes:** The account reads equity on touch, so a winner that first went 0.9R against the trader
put 0.9R of draw on the day. A count of closed losses misses that draw completely. **Worked case: one
closed loss of 1R, then a winner that drew 0.9R first. The book shows plus 0.67R and the day's worst
equity was minus 1.9R.** This is REASONED and it carries no number of its own. RM-001 supplies the
measured draw distribution that makes it bite.

### RM-022
**Claim:** One open position at a time.
**Class:** REASONED, from RM-014 and C-093
**Source:** this manual
**Notes:** Equity reads the sum of open positions, so two correlated positions are one position in
double size. Part 9.4 measured ES and NQ resolving the same way 80 percent of the time, which is the
evidence. The rule is stated for the account rather than for correlation, because the account adds
the reason Part 9.4 does not have.

### RM-023
**Claim:** The one deliberate step is **downward**, to 0.100 percent. Its trigger is the crossover at
3.09 percent down, and the way back is the crossover.
**Class:** REASONED, from RM-007 and RM-008
**Source:** this manual
**Notes:** Part 9.3 asks for a trigger, a reduced fraction and a way back, and refuses to supply the
numbers. This completes that section. **The trigger is not arbitrary.** It is the point where the
firm's daily limit stops protecting the account. A 3 percent trigger would fire on ordinary weather.
RM-024 prices a run of six losses at 1.19 percent and a run of ten at 1.98. **The step-down size is
not arbitrary either**, and on Pro it is exact. Once funded the floor is far away, so Part 9.3's
peak-based measurement becomes the live trigger at the same distance.
**RECLASSIFIED 2026-08-07. This step is no longer a rule and no longer needs a trigger.** At the
crossover balance of $24,226.80 the headroom is $726.80, so RM-010 gives $24.23. That is **0.100
percent of equity**, which is exactly half the starting fraction. **Arithmetic therefore answers the
trigger question that Part 9.3 names as the hard part.** The manual tells the reader to know the
crossover exists and never to act on it.
**The halving is exact on any plan, and on Pro the arithmetic is clean as well.** R falls to **half**
its starting fraction at the crossover, on any account whose maximum limit is twice its daily limit,
at any account size. On Standard the manual had to add a caveat, because half of 0.333 landing on
0.167 was a coincidence of rounding. **On Pro half of 0.200 is exactly 0.100 and the caveat is
gone.** Chapter 07 section 7.4 states the identity and cites RM-030.

### RM-024
**Claim:** At 0.20 percent per trade, a run of 6 losses costs 1.19 percent and a run of 10 costs 1.98
percent. **30 consecutive losses leave the account at 94.17, and the 31st breaches.**
**Class:** ARITHMETIC, over the run lengths in C-094
**Source:** compounding at 0.998 per loss against a static floor
**SCOPED 2026-08-07 by RM-027.** Every figure here prices a **flat** 0.20 percent, which is the
rule's value at a fresh account only. Under the rule itself each loss is a fraction of what remains,
so the true figures are smaller at every row: 1.10 percent at 6 losses, 2.39 at 15, 3.83 at 30, and
**the floor is never reached at any number of losses**. The flat figures stay in the manual because
they are the pessimistic side and a reader can compute them at the screen. Every chapter that prints
them now says which they are.
**Notes:** **The account does not die by attrition at this size.** The ordinary bad run costs 1.19
percent and the crossover sits at 3.09. So the account dies from one instant, one rule break, or one
operational failure. C-094 also records that same-day trades correlate and that real runs run longer
than the arithmetic says, and that correction runs against the reader.
**Rebuilt 2026-08-07 for Pro.** The **count of losses barely moved**, from 31 to 30 before the
breaching one, because the rule and the floor shrink together. Only the percentages changed.

### RM-025
**Claim:** Under the flat three-trade day, a payoff of 1.67R closes the day after the **second**
loss. Two losses need 1.20 winning trades to reach flat and one trade remains, so one win reaches
minus 0.33R. A full-loss day costs 0.60 percent, and **eleven consecutive full-loss days reach the
floor**. That count is the same on a 5 and 10 plan as it is on the 3 and 6 this manual works.
**Class:** ARITHMETIC, over RM-020 and the assumed payoff
**Source:** this manual, chapter 05
**Notes:** **This is the flat-day form of RM-009 and it fails for a different reason.** RM-009's day
closes because the ladder shrinks the size. This day closes because the trade budget runs out. Both
land on the second loss, which is why the manual can print one number. **The payoff is assumed, not
measured.** At a payoff above 2.0R the second-loss row reopens, so the claim is only as good as the
operator's 200-pip against 120-pip example. The manual states the rule as "the day is decided" and
explicitly does **not** tell the reader to skip the third trade, because that would be a size change
driven by the two trades before it.

### RM-026
**WITHDRAWN 2026-08-07, on the day of the first draft. Do not cite it.**
**The withdrawn claim:** the daily stop is the smaller of 3R and one fifth of remaining MLL
headroom.
**Why it is wrong:** it can never bind. Under RM-010, R is headroom over thirty, so 3R is exactly
one tenth of headroom at every balance. One tenth is always smaller than one fifth. The worked
example that appeared to make it bind priced three trades at a **fixed** 0.33 percent of equity.
That is the fixed-percentage shorthand, not the rule. **Still true on Pro**, for the same reason.
**Replaced by RM-027**, which states the tenth as a property rather than as a second rule.

### RM-027
> **SUPERSEDED 2026-08-08 by RM-036. The operator replaced this rule.** He judged 0.200 percent far
> too small to reach a target, and set the size from the daily limit instead of from the maximum
> one. RM-033 shows why the old size was safe: at fifteen stops of absorption it sits outside the
> entire observed draw distribution on all three products.
>
> **Two things in this entry survive the supersession and both are still cited.** The identity that
> the cap divisor is `n/M`. It does not depend on the fraction chosen and it is still cited.
> **CORRECTED 2026-08-08: the four arithmetic consequences do NOT survive.** All four are computed
> over the 0.200 percent rule and all four are void. One of them reverses on safety and is restated
> as RM-044. The **third reason** below, that nobody simulated a moving fraction, is also now false,
> because `rule_sim.py` does exactly that.

**Claim:** R is the **smaller** of remaining MLL headroom divided by thirty and **equity divided by
five hundred**, which is 0.200 percent. On a fresh 25,000 account both give **50.00**. The cap
binds at **exactly the initial balance**, so the fraction never rises above its starting value. It
falls below it during a drawdown, automatically. **The cap divisor is thirty divided by the maximum
loss fraction.** That gives 500 on a 6 percent floor and 300 on a 10 percent one.
**Class:** ARITHMETIC for every figure, REASONED for the choice not to ramp upward
**Source:** `findings/barriers-arithmetic-2026-08-07.md` section 4, RM-004 and RM-019 for the
fraction, RM-005 for the ratchet rule the decision turns on
**Notes:** **The headroom form is primary and 0.333 percent is what it equals at a fresh account.**

**The cap point is an identity, not a chosen round number.** Solve `(E - F)/30 = E/500` with
`F = 0.94B`. Then `500(E - 0.94B) = 30E`, so `470E = 470B`, so `E = B`. **The general form is the
reason the divisor is not a taste.** Put the floor at `(1-M)B` and the headroom divisor at `n`. The
two halves then meet at the initial balance if and only if the cap divisor is `n/M`. Any other
divisor puts the seam at an arbitrary balance. A divisor of 300 on this plan would let the fraction
**climb**, from 0.200 to 0.333 percent, as the account grew. That is the one direction the ramp
forbids.

**Three reasons the fraction does not climb, and the first settles it alone.**
**One.** Chapter 00's ratchet rule says a simulated number may never justify a **larger** size than
the reader already takes. Every argument for climbing runs through RM-004, which is simulated, and
there is no other source for one. An upward ramp would be the only place in either manual that used
a simulated number in the forbidden direction.
**Two, and it is weaker on Pro than it was on Standard.** **One tested horizon does prefer a larger
fraction.** Over 200 days, 0.25 percent scores 64.8 against the rule's 57.5. Over 1000 days the order
reverses, at 75.9 against 84.3. RM-013 records that the plan has **no time limit**, so the longer
horizon is the closer analogue. RM-006 shows the 200-day gap is mostly timeout rather than
survival. **Reason one settles this on its own** and this reason does not have to carry it.
**Three. Nobody simulated a moving fraction at all.** `sizing_sim.py` runs
`np.minimum(risk * eq, budget)` with `risk` constant, over equity from 0.90 to 1.08 of a phase's
opening balance. It never runs a funded account either. Holding the fraction still keeps the reader
on the best-scoring row the script actually executed.

**Four consequences, all arithmetic.**
- **The day has two forms.** Below the initial balance it is a tenth of headroom. At or above it, it
  is one percent of equity, which is a fifth of the firm's line at every balance.
- **The rule cannot reach the floor by losing.** Each full-loss day costs a tenth of what remains,
  so the drawdown decays geometrically. Fourteen consecutive maximally bad days leave equity at
  23,843.15, which is 4.63 percent down with 343.15 in hand.
- **A single trade needs a 15-stop draw** to consume the firm's whole daily limit, at every balance,
  forever. RM-002 measured p95 at 1.49 and a worst case at 4.05.
- **A withdrawal cannot change R** above the initial balance, because the cap depends on equity
  alone. RM-031 now answers the question that sat behind this consequence, and the answer does not
  change it.

**SUPERSEDES two earlier versions, both written on 2026-08-07.** The first capped at 0.50 percent of
equity and had the cap bind at 26,470.59. Two defects killed it. It used RM-004 to argue the reader
**upward**, which chapter 00 forbids. And a fraction climbing from 0.33 to 0.50 passes through 0.42
and 0.45, which are **not rows** of RM-004's table, so the claim that the climb stayed on tested
ground was false. **The second priced 2-Step Standard**, at a cap of equity over three hundred and a
fraction of 0.333 percent. The operator confirmed 2-Step Pro the same day.
**Not measured:** what a still fraction costs in forgone compounding. Nobody quantified it, and
nobody quantified the alternative either.

### RM-011
**Claim:** A fixed 120-pip gold stop was 47 percent of a typical 30-minute bar in March 2026 and 119
percent in July. At a fixed $125 risk, sizing from the current floor gives 0.049 lots in March and
0.124 in July.
**Class:** ARITHMETIC, over the measured floors in C-053
**Source:** as RM-007
**Notes:** **A stop that does not move with the floor is a different trade every month while looking
like the same one.** So a fixed pip number cannot give you a size. The monthly floors carry
C-053's plus or minus 15 percent and its false-precision warning: 31 trading days cannot support four
significant figures.

### RM-012
**Claim:** One XAUUSD lot is 100 ounces. One GC futures contract is 100 ounces. One pip at $0.10 per
ounce is one GC tick.
**Class:** SPECIFICATION
**Source:** contract specifications, checked against the operator's worked example, where 0.30 lots
times 100 ounces times 120 pips times $0.10 gives $360
**Notes:** **The whole measured layer of the trader manual therefore transfers to gold CFD trading
with no conversion loss.** The futures chapter later is a note rather than a rewrite. This register
**withdraws** an earlier observation that the operator's 120-pip stop matched the measured floor by
instinct. He confirmed that 120 was an arbitrary example, so the agreement is coincidence.

---

## The firm's rules

> **EXTERNAL and partly unverified. Firms change rules. Every entry here is a step the reader
> performs, not a fact he inherits.**

### RM-013
> **SUPERSEDED 2026-08-10 by RM-061. The operator changed firms.** The worked account is now an
> Alpha Capital Pro 6% at the same $25,000. **No money figure in this entry moves**, because both
> plans are 3 and 6 static from the initial balance, so every arithmetic entry computed on these
> terms stands exactly as written. **Three things here do not transfer.** The "no time limit" line is
> unsettled on the new plan rather than answered. The contrast plans and the trailing-floor variant
> belong to the old firm, and nothing equivalent was sourced for this one. And the source itself
> changes, which RM-061 states. This entry stays as the record of the terms the whole of Part A was
> built against.

**Claim:** The account is a **FundingPips 2-Step Pro**. It runs a **3 percent** daily loss limit and
a **6 percent static** maximum loss limit from the initial balance. Both phase targets are **6
percent**. There is **no time limit**. For contrast, 2-Step Standard runs 5 and 10 with targets of 8
and 5. The Zero account's 5 percent limit is **trailing** from highest equity.
**Class:** EXTERNAL, operator-confirmed on the plan name
**Source:** the operator, 2026-08-07, for the plan. Two independent published summaries of the Pro
plan for the figures, retrieved 2026-08-07
**Status:** **The plan name is confirmed. The figures are still UNVERIFIED against the dashboard.**
The firm's own pages returned 403 and 429 to every automated read attempted for this manual. No
number in this entry comes from a FundingPips page.
**Notes:** **The Zero account would invert the risk ramp entirely**, because a trailing floor follows
the high-water mark and banked profit stops being a permanent cushion. If the account is ever moved
to Zero, RM-010 and the whole of chapter 07 are wrong for it.
**REBUILT 2026-08-07.** The previous version of this entry assumed 2-Step Standard and recorded Pro
as "3 and 6 with a 45 percent consistency rule". **The plan is Pro and the 45 percent figure did not
survive.** See RM-015.

### RM-014
**Claim:** The firm closes the account when **equity, including floating profit and loss, touches
either limit at any instant for any length of time.**
**Class:** EXTERNAL, operator-confirmed
**Source:** Breakout's published program rules state this form explicitly. The operator confirmed it
applies to his account
**Notes:** **This is the finding that reshapes the sizing chapter.** The stop does not protect the
account. The worst adverse excursion does. A trade that runs against you and then reaches its target
still breached the account if the excursion touched a limit. RM-001, RM-002 and RM-005 exist because of
this entry.
**DOWNGRADED 2026-08-10 by the firm switch. See RM-064.** The operator's confirmation was about the
FundingPips account and **it does not transfer to the new firm**. Breakout's published rules are
still a real source for the form of the rule, and they are still somebody else's rule sheet. Part A
continues to assume this everywhere, which is the harsher of the two readings; what changed is that
nothing supports it for the plan the reader will actually trade.

### RM-015
> **SUPERSEDED 2026-08-10 by RM-062. The operator changed firms and this entry's whole subject went
> with him.** Three sources giving three answers, a cap tied to a payout cycle, and the question of
> whether the Pro plan carried one at all were all facts about FundingPips. **The new plan publishes
> one threshold with one scope.** What survives, and RM-062 restates it, is the 2026-08-08 reversal
> below: under RM-036 a single winning day can be the whole phase, so the manual does contain a rule
> that can put a reader over a consistency threshold. That reversal is the reason this entry is
> superseded rather than simply retired.

**Claim:** FundingPips applies no consistency rule during evaluation. At payout it caps the best
single day as a share of total profit. **On 2-Step Pro the sources disagree about whether a cap
applies at all**, and the answer appears to depend on the payout cycle. Typical industry thresholds
run 20 to 40 percent.
**Class:** EXTERNAL, **unsettled**
**Source:** as RM-013
**Status:** **UNSETTLED. Three sources give three answers.** One records no consistency rule for the
Pro plan. One records **35 percent**, tied to an optional "Daily 80 percent" payout cycle rather than
to the default weekly one. One records **45 percent**. The operator recalls a figure near 40 percent
and states he does not think Pro carries one.
**Notes:** So a plan of three large winning trades is **not** blocked during evaluation, and **may
be** blocked at payout. **Breaching a consistency rule delays a payout rather than failing an
account.** That is why the manual can leave this open without leaving the reader exposed. Chapter 11
section 11.6 prints all three answers. It also tells the reader that the deciding fact, which cycle
he bought, sits on his own dashboard.

**CORRECTED 2026-08-08. The reassurance at the end of this entry died with RM-027 and it reversed.**
It read: this manual contains no rule that could breach such a cap, because a three-trade day at
0.200 percent cannot produce a dominant single day. **Under RM-036 a single day can be the entire
phase.** One winning opener at a 2R payoff banks 2.4 percent of the balance, which is **40 percent
of a whole phase target**. Three winning trades in one day bank 10.46 percent, which is **174
percent of the target**, because a win credits the day's headroom and the next position is sized
against it.

**So a reader who passes a phase in one good day has a best-day share of 100 percent**, against
recorded thresholds of none, 35 percent and 45 percent. The v2 manual must tell him this. It is not
an account risk, because a consistency breach delays a payout rather than closing an account, and it
does not apply during evaluation on any reading of the three sources. It is a payout risk and it is
now a live one. **Owed: chapter 12 (The three stages of an account) states it, and chapter B3
carries the three thresholds.**

**The owed half is discharged differently, 2026-08-10.** Chapter 12 states the reversal, which is
what was asked for. Chapter B3 carries **one published threshold of 40 percent and its scope**, not
three, because the three belonged to the old firm. See RM-062. **The reassurance in the Notes above
is now weaker as well**: that a consistency breach delays a payout rather than failing an account is
the reading chapters B2 and 12 take, and neither is a statement about this firm. What a breach costs
here was never sourced.

### RM-016
**Claim:** The daily limit resets at 00:00 platform time, UTC+3. **Whether that tracks 17:00 ET
through both daylight settings is unresolved and the sources contradict the arithmetic.**
**Class:** EXTERNAL
**Source:** as RM-013
**Status:** **The baseline is RESOLVED. The local time is not.** Two independent published summaries
of the Pro plan agree on the baseline. The daily limit measures from **the higher of the day's
opening balance and its opening equity**, fixed at 00:00 platform time. **This is the good answer of
the three that were possible.** Giving back an intraday profit does not breach the account. A
peak-equity rule breaches the account for exactly that. The operator states that 00:00 platform time
is **midnight where he sits**. Verify that at each clock change, because the two readings below
differ by an hour.
**CORRECTED 2026-08-07 by the council gate, which caught the arithmetic.** A **fixed** UTC+3 offset
puts 00:00 platform time at 21:00 UTC. That is 17:00 ET under daylight saving and **16:00 ET** under
standard time, so a fixed offset cannot track 17:00 ET through both. The original claim was
self-contradictory. **Two readings survive and the operator must settle it from his own dashboard.**
Either the platform holds a fixed UTC+3 and the local reset moves by an hour twice a year, or it
shifts between UTC+2 and UTC+3 to hold 17:00 New York, which several retail platforms do. Chapter 09
section 9.2 now states both and tells the reader to re-check at each clock change. Desk rule 5 in
chapter 08 hard-coded 17:00 and no longer does.
**Rebuilt 2026-08-07 for Pro**, which changed nothing here. The reset mechanics are the same on both
plans.
**Notes:** 17:00 ET is the CME daily maintenance break, so the reset lands in the hour the futures
market is closed. Part 9.6 already tells the reader to be flat across that hour. **On this account
"flat by the break" and "flat at the reset" are the same rule**, which is a convenient alignment
rather than a hazard.
**SPLIT 2026-08-10 by the firm switch. See RM-066.** **The reset half survives whole.** The new plan
resets at 00:00 platform time at GMT plus three, the daylight-saving question is exactly as this
entry left it, and the arithmetic the council gate corrected still holds. **The baseline half only
half survives.** "The higher of the day's opening balance and its opening equity" came from two
published summaries of a FundingPips plan. The new firm's help centre fixes the limit to the balance
and equity at the start of the trading day, so **the day's-open baseline transfers and the "higher
of" tie-break was not sourced.** That is the half chapter 6's win term depends on, and RM-066 records
what the page says on both sides of it.

### RM-017
**Claim:** Of traders who buy an evaluation, 16.8 percent complete a challenge. Of funded traders,
33.3 percent receive a payout. Of one firm's Express Funded accounts, 0.71 percent reach Live.
**Class:** EXTERNAL, weak
**Source:** `sources/Breakout 100k Risk Geometry.pdf`, Marin Trades, 31 July 2026
**Notes:** **Single secondary source, no methodology given, and the firms publishing such numbers
have an interest in them.** Carried because the order of magnitude is the honest context for chapter
11, not because the decimals are trustworthy. Do not print a figure from this entry without saying
where it came from.

---

## From the operator

### RM-018
**Claim:** The operator judges, from experience rather than from measurement, that BookSmart's data
and analytics show him things most participants cannot see. He judges that this converts into trades
with a higher probability of success.
**Class:** ASSERTED
**Source:** the operator, 2026-08-07, in his own words
**Notes:** **Admissible, and registered in his name so a reader can weigh it knowing what it rests
on.** It does not acquire a percentage, and the sentence "a very high probability of being
profitable" is not written anywhere in either manual. The reason is not doubt about the operator. It
is that a reader three losing days in would use such a sentence as the reason to size up. It would
be the only sentence in either manual that permitted him to. The operator's own framing makes the
point. He says the advantage "is not something you can measure from historical data". A thing that
nobody can measure also cannot be written down as a high probability.
**Scope correction 2026-08-07, by the council gate.** The sentence above says the declined phrasing
"is not written anywhere in either manual", and it is written on this line and at `PLAN.md:161`. The
intended and operative scope is **no chapter of either manual**, which holds. Both surviving
occurrences quote it in order to decline it, in register and planning documents a trader does not
read at the screen.
**Carried in the manual at:** chapter 00 section 0.1, the README's closing section, and the trader
manual's front page. **Registered on that side as C-109**, which carries the fuller note, including
what would settle it and why the historical route cannot.

---

## Added by the Pro rebuild, 2026-08-07

### RM-028
**Claim:** The broker's minimum lot is 0.01, which is one ounce of gold. It becomes binding at **4.8
percent below the initial balance**, on gold's July noise floor of 10.10 points. On March's wider
floor of 25.60 points it binds at **2.9 percent down**.
**Class:** ARITHMETIC, over the floors in C-053 and the rule in RM-027
**Source:** `findings/barriers-arithmetic-2026-08-07.md`
**Notes:** **This is a real limit on the rule and the manual treats it as the design working.** The
account cannot reach the floor by losing, per RM-027, so something else has to stop the reader
first, and this is it. On a Standard account the same two checks arrived at 8.8 and 6.9 percent, so
**the wall is much closer on Pro**. It is also the reason RM-019 does not follow the 1000-day column
down to 0.10 percent: at that fraction the wall arrives almost immediately.

**RESCOPED 2026-08-08. Every figure above is computed over RM-027, which RM-036 superseded.** The
wall is a real feature of both rules and it moves. Under RM-036, R near the floor is a fifth of the
distance to it rather than a thirtieth, which is six times larger, so the reader can trade closer to
the floor before the minimum lot stops him. On gold's July floor the wall moves from **4.800 percent
down to 5.800 percent down**, and the floor itself sits at 6 percent. **So under the v2 rule the
wall arrives with only two tenths of a percent of headroom left.** Read that as the reverse of a
comfort: what stopped the v1 reader a long way above the floor barely stops the v2 reader at all.
**The March check at the wider floor recomputes to about 5.5 percent down** under RM-036, against
2.9 under RM-027. Both checks therefore land within a few tenths of a percent of the floor itself,
which is the point.

### RM-029
> **SUPERSEDED 2026-08-10 by RM-063. Every clause in this entry is a FundingPips term.** The new plan
> requires **three trading days per phase**, which is a different rule with a different trigger, and
> **no inactivity clause was sourced for the new firm at all**. Read the closing sentence below
> against that: this was the only rule in the register that could end an account with no loss, and
> the register no longer knows whether the reader has one. **Do not carry the 30 days across.**

**Claim:** The plan requires **one profitable trading day per phase** and a fully closed trade at
least once every **30 calendar days**. It has no other activity requirement and no time limit.
**Class:** EXTERNAL, operator-corroborated
**Source:** two independent published summaries of the Pro plan, retrieved 2026-08-07. The operator
recalled the 30-day rule independently and was not certain of it
**Notes:** **The inactivity rule interacts with the method and nothing else here does.** The trader
manual says a day with no trade is the normal outcome, and chapter 10 tells the reader not to force
one. Thirty calendar days is roughly twenty-two trading days, so the rule is very unlikely to bite.
The cost of watching it is one line in the weekly review. **It is the only rule in this register
that can end an account with no loss at all.**

### RM-030
**Claim:** Take any account whose maximum loss limit is exactly twice its daily loss limit. On such
an account the crossover in RM-007 and the halving balance in RM-027 are **the same balance**.
**Class:** ARITHMETIC
**Source:** `findings/barriers-arithmetic-2026-08-07.md`
**Notes:** The crossover sits at `(1-M)B/(1-D)` and the halving balance at `(1-M)B/(1-M/2)`. Those
are equal if and only if `D = M/2`. **Verification gives 0.969072 twice on the 3 and 6 plan, and
0.947368 twice on the 5 and 10 plan.** A 4 and 10 counter-example separates them, at 0.937500
against 0.947368. **The 3 and 6 and the 5 and 10 both have the doubling shape**, so on either of them
the reader has one number to know rather than two. The plan this manual works is the 3 and 6, per
RM-061. The sentence used to name both as plans of one firm; it is stated as a property of the two
shapes from 2026-08-10, and no figure in it moves.

**RESCOPED 2026-08-08 after review, and the control no longer fails.** Every figure above is
computed over RM-027's halving balance. **Under RM-036 the identity holds on any plan, doubling or
not.** The opener's fraction of equity is the smaller of `0.4D` and `(E-F)/5E`. Setting that to half
its starting value gives `E = F/(1-D)`, which is the crossover, and the derivation never uses
`M = 2D`. Checked on the same 4 and 10 counter-example: the crossover is 0.937500 and the v2
opener's fraction there is 0.008 against a starting 0.016, which is exactly half. **So the identity
survives and its explanation does not.** The doubling shape is no longer doing the work, and chapter
2 of the manual says so.

### RM-031
**Claim:** A withdrawal lowers the static maximum loss floor by the amount withdrawn, so headroom
survives the withdrawal.
**Class:** ASSERTED, operator
**Source:** the operator, 2026-08-07
**Notes:** **This closes the last load-bearing open question in chapter 07.** It is his statement
rather than a published page, and the firm's own pages refused every automated read. The answer
happens not to change the rule either way: above the initial balance the cap binds, and the cap
reads equity alone. See RM-027's fourth consequence.

### RM-032
> **SUPERSEDED 2026-08-10 by RM-065, and the entry says on its own face why.** It was a judgement
> made once, and it recorded that it would stop being current the day the plan changed. The plan
> changed. **The list it judged was the old firm's**, the manual no longer prints a
> prohibited-strategy list, and the section number below points at a v2 section that no longer holds
> that subject. Nothing here is carried forward, and nothing about the new firm's prohibitions is
> known. RM-065 records that as a gap rather than filling it.

**Claim:** No item on the generic prohibited-strategy list in chapter 11 section 11.9 touches a
method of this type.
**Class:** ASSERTED, operator
**Source:** the operator, 2026-08-07, having read the list
**Notes:** **Registered as a judgement, not as a reading of the contract.** Nobody read one item of
that list off a FundingPips page. It is also a judgement made once, so it stops being current the
day the plan or the method changes. Chapter 11 section 11.9 states both limits in the reader's own
words and tells him when to run it again.

---

## Added by the v2 rebuild, 2026-08-08

Eight claims. The operator replaced the sizing rule on this date and these entries carry the
replacement. **RM-033 is the one to read first**, because it needs no assumption about skill and the
other seven lean on it.

### RM-033
**Claim:** A position sized at one Nth of the remaining budget survives every adverse excursion
below N stops and ends the day above it. Call N the position's **stops of absorption**. The
percentage of **losing** trades that travels past each value is: at **2.50 stops**, ES 0.00, GC
**0.40**, NQ 0.00. At **2.00**, ES 2.33, GC 0.80, NQ 0.00. At **1.88**, ES 2.79, GC 1.07, NQ 0.00. At
**1.43**, ES **9.30**, GC 7.06, NQ 5.48. At **1.06**, ES 53.49, GC 63.12, NQ 58.90. At 15.00, all
three are 0.00.
**Class:** TESTED
**Source:** `findings/sizing-rule-2026-08-08.md` section 1, script `findings/harness/rule_sim.py`
**Sample:** 215 losing ES trades, 751 GC, 219 NQ. The same draws as RM-002
**Assumed inputs:** **none.** This is a marginal count over losing trades. No win rate, no payoff,
no horizon
**Testable:** YES, and it needs no database. The six draw files are committed beside the script
**Notes:** **This is the most load-bearing measured claim in the v2 manual and it replaces an
argument that was simulated.** The reciprocal relation is the whole of it: a rule stated as a
fraction of a budget is a rule stated in stop distances, and the draw distribution is measured.

**Three readings.** The divisor is not a linear dial: moving from 2.50 to 1.43 multiplies gold's
figure by about eighteen. **ES and GC carry different risks and a trader who knows one will be
surprised by the other**, because ES is worst in the body at 1.43 stops and clean at 2.50, while
gold is the reverse. And RM-027's 0.200 percent sat at fifteen stops, outside anything a
1,185 losing trades ever produced, which is exactly why it was both safe and too small.

### RM-034
**Claim:** Under the v2 rule, at a **60 percent win rate and a 2R payoff**, the model **scores**
**ES 93.0, GC 93.9, NQ 96.9** over both evaluation phases. The breach rate of a single phase
is 3.6, 3.1 and 1.6. At 40 percent and 1.5R the same rule scores 16.5, 17.0 and 18.4.
**Class:** SIMULATED
**Source:** `findings/sizing-rule-2026-08-08.md` section 2, script `findings/harness/rule_sim.py`
**Assumed inputs:** win rate, payoff, three trades a day always taken, a 400-day horizon, no costs,
independent trades, one stop and no exit management
**Measured inputs:** the draw distributions from RM-001 and RM-002
**Notes:** **The 40 percent and 1.5R cell is exactly breakeven before costs**, so the 17 percent
there is what this rule scores with no edge at all. It is the honest floor of the grid and every
other cell assumes some edge. **Chapter 0's ratchet rule applies with full force**: this table may
argue the reader smaller and may never argue him larger.

**Two structural readings.** Below a 50 percent win rate the payoff moves the answer more than the
win rate does, and above it the reverse. And **about one evaluation in sixteen ends on a breach at
the operator's assumed skill**, because a 3.1 percent single-phase rate applied across two phases is
6.1 percent. That is the cost line and no chapter may soften it.

### RM-035
**Claim:** The decay is worth about **fifteen points of pass probability** and it divides the single
phase breach rate by between three and seven. At 60 percent and 2R: a flat opener-sized position
every trade scores ES 78.3, GC 77.5, NQ 79.0, against the rule's 93.0, 93.9 and 96.9. The same rule
at a 50 percent fraction scores 97.1, 97.5 and above 99.9.
**Class:** SIMULATED
**Source:** `findings/sizing-rule-2026-08-08.md` section 3, same script and same assumptions as
RM-034
**Notes:** **This is the entry that answers RM-004.** v1 scored a flat 1.00 percent at 10.8 percent
pass and argued the reader down to 0.200 on that basis. The flat model was never the rule, and v1's
own limits section said so and was not acted on. The decay makes no single position safer. It makes
the sequence of positions fit inside the barrier, because a three-loss day costs about 94 percent of
the daily limit by construction.

**The 50 percent row is the road not taken and it is cheaper by every measure here.** The operator
chose 70 and his reason is that the larger later positions are what let a bad day be recovered.
Recorded as a decision, not as a finding. **Read the NQ figure of 100.0 in the source document as
"no failures in 50,000 paths".** A simulation cannot produce a probability of one.

### RM-036
**Claim:** The v2 rule. The first position of the day risks **two fifths of the daily loss limit**.
Every position after it risks **70 percent of the headroom left today**. No position risks more than
**one fifth of the distance to the floor**. Headroom left today is the daily limit, minus every
closed loss at its real size, minus every open position **at its stop**. Three trades a day, taken
not lost.
**Class:** ASSERTED, operator, over ARITHMETIC that the operator supplied
**Source:** the operator, 2026-08-08, with his own worked example on a 3,000 daily limit
**Notes:** **This replaces RM-027 and the replacement is a decision rather than a finding.** The
operator judged RM-027's 0.200 percent far too small: on a 25,000 account needing 1,500 to pass a
step, it sizes about 0.05 lots on gold. The v2 opener is **1.20 percent of the day's opening
balance** on 2-Step Pro terms, which is 0.297 lots at gold's July noise floor. His own instinct
before any calculation was 0.3 lots.

**One consequence the manual must print rather than hide, and it has two regimes.** Seventy percent
of the headroom left after a full first loss is **0.420 of the limit** and the opener is 0.400, so
on the first two clauses alone the second trade of a losing day is slightly larger than the first.
**The third clause changes that below a threshold and not above it.**

**The threshold is 1.0162 times the initial balance**, and it is arithmetic. Set the 70 percent
clause equal to the floor clause after a full first loss. That is `0.7(D - 0.4D)S = (S - 0.4DS -
(1-M)B)/5` with `M = 2D`, and at D of 3 percent it solves to `S = 1.016216B`.

**CORRECTED AGAIN 2026-08-08, second review.** `S = B(1-M)/(1-2.5D)` is a function of D, not of the
ratio `M/D`, so 1.0162 is specific to a 3 percent daily limit and 1.0105 and 1.0286 are the same
threshold at 2 and 5 percent. **The portable coordinate is the distance to the floor counted in daily
limits**, and on that scale the threshold is exactly **2.5** with no firm constant in it, because the
condition is `D_0 - 0.4L = 2.1L`. A plan with `M = 2D` starts a fresh account at **2.0**. Chapter 6
of the manual now uses the distance scale throughout.

- **At a distance of 2.0 the floor clause binds trade two.** The size is **0.320** of the limit,
  smaller than the opener, and it carries about **1.88** stops of absorption.
- **Above a distance of 2.5 the 70 percent clause binds trade two.** The size is **0.420**, larger
  than the opener, and it carries about **1.43** stops.
- **Below a distance of 2.0 the floor clause binds trade one as well**, and **below 35/19 = 1.8421
  it binds all three**, so all three trades shrink together and each is four fifths of the one
  before. The opener is the distance divided by five. Days run 0.300, 0.240 and 0.192 at a distance
  of 1.5, and 0.100, 0.080 and 0.064 at a distance of 0.5. **A reader who takes 0.320 for trade two
  while in drawdown is oversized, by a factor that grows without bound as the distance falls.** The
  first version of this entry said 0.320 held at or below the threshold, which is false below a
  distance of 2.0.
- **Between 1.8421 and 2.0 the 70 percent clause takes trade three back**, so the four-fifths
  sequence holds for the first two trades only. The threshold is where the two clauses meet on the
  third trade, `16d/125 = 0.7(1 - 9d/25)`, giving `d = 0.7/0.38 = 35/19`. The second version of this
  entry scoped the four-fifths sequence to the whole of `d < 2.0`, which over-states trade three by
  **30.6 percent** as `d` approaches 2.0 (0.256 offered against 0.196 allowed). The chapters print
  the threshold rounded **down** to 1.84 so the printed scope stays inside the safe region.
- **Trade three is not monotone in the distance.** Inside that band it grows as the distance falls,
  0.196 at 2.0, 0.2212 at 1.9, 0.2355 at 1.84, and it grows in money too because the balance moves
  0.5 percent across the band while the share moves 20. Its absorption is pinned at `1/0.7 = 1.43`
  stops wherever the 70 percent clause binds, which is why this is a feature and not a leak.

**Read the cost, because it is measured.** Against the committed draws, the exceedance at 1.88 stops
is 2.79 percent on the S&P index and 1.07 on gold. At 1.43 stops it is 9.30 and 7.06. **So the rule
is at its most careful at and below the starting balance and loosens once the account is ahead.**
The phase target is 6 percent, so the reader crosses the threshold early and spends most of the
account's life above it. **CORRECTED 2026-08-08 after review.** The first version of this note
stated the larger-second-trade consequence unconditionally, and chapter 2 of the manual then stated
the opposite unconditionally. Each was right in one regime only.

**Where the number comes from is the account, not the model.** RM-034 and RM-035 score this rule.
Neither chose it, and under chapter 0's ratchet rule neither could have.

### RM-037
> **CORRECTED 2026-08-08, twice, and every figure in the first version is void.** The sizes were
> computed without RM-036's floor clause. The correlated arm shared only the percentile and not the
> win-or-loss outcome, which understated it by more than half at three positions. **The class was
> also wrong.** It read `TESTED`, which the register reserves for a measurement, and this entry
> assumes a win rate and a joint structure.

**Claim:** Opening a second position beside a live one takes the pair from **2.50 stops of
absorption to 1.39**, and the chance of losing the day from about **0.14 percent** to **0.42 to 1.74
percent** when the two draw independently. A third takes it to **1.09 stops** and **4.79 to 6.21
percent**. When every position shares one percentile and one outcome, those figures become **2.52 to
4.01** and **16.19 to 19.24 percent**.
**Class:** SIMULATED
**Source:** `findings/concurrent-positions-2026-08-08.md`, script sections 4a and 4b
**Sample:** as RM-033
**Assumed inputs:** a 60 percent win rate, that the positions are live together, and the joint
structure itself, which is bounded rather than measured. **No horizon, no payoff, no career.** The
payoff is irrelevant here, because a target does not change a trough
**Notes:** **The second position costs between seven and twenty-five times the first.** The third
carries under half the opener's size and still multiplies the chance of losing the day by between
four and six, because what a small third position removes is the last of the absorption rather than
a share of the money.

**The three products do not keep one ranking across the rows.** ES is the worst at two positions.
Gold is the worst at three, and on the correlated reading ES becomes the **best** of the three. ES
has the fattest body in its draw distribution and gold has the fattest tail, and adding positions
moves the deciding region from the body toward the tail. **Do not carry RM-033's ranking into this
entry.**

**Two consistency checks that pass.** Row one reads 0.14 percent for gold here and RM-033 reads 0.40
for the same position. Forty percent of trades lose at this win rate, and 0.40 times 0.40 is 0.16.
The bottom row reads 19.24 for gold under correlation, RM-033 reads 47.54 at the same 1.09 stops,
and 0.40 times 47.54 is 19.02. Both agree inside sampling error.

### RM-038
> **CORRECTED 2026-08-08 and the direction of the finding reversed.** The first version shared the
> percentile between positions but drew a fresh win-or-loss outcome for each, so a set described as
> correlated could hold one winner and one loser. The outcome is the dominant term, because the
> losing distribution is far fatter than the winning one. The class was also wrong, for the reason
> given in RM-037.

**Claim:** Correlation is a **secondary effect at two open positions and the main effect at three**.
At two it adds about two points, which roughly triples the independent figure. At three it adds
**10.2 points on ES, 12.4 on NQ and 13.0 on gold**, and it takes gold from about one day in sixteen
to about one day in five.
**Class:** SIMULATED
**Source:** as RM-037, the ind and same columns
**Notes:** **A trader who avoids concurrency only when the two products are related has solved the
smaller half of the problem at two positions and most of it at three.** ES against NQ is the worst
case, because the trader manual measured them resolving the same way about 80 percent of the time,
which is C-094's territory. Gold against an index sits nearer the independent column. **Neither
column is safe**, and the two columns bound the truth rather than describe it.

### RM-039
**Claim:** An open position reserves at its **stop**, which is 1.0 stops. The account breaches on
the **trough**, which on a losing trade runs to a median of **1.065 to 1.086** stops and a 95th
percentile of **1.447 to 1.697**. So the reserve is short by about a twelfth at the median and by
between a half and seven tenths at the tail, on every open position at once. **ES carries the worst
tail of the three at 1.697, not gold.**
**Class:** ARITHMETIC over the RM-002 draws, applied to the ruling in RM-036
**Source:** `findings/concurrent-positions-2026-08-08.md`. The percentiles are read directly off the
committed draw files, because RM-002 reports overshoot past the stop and this entry needs the total
draw, which is one plus the overshoot
**Notes:** **This entry exists so that a decision is visible rather than buried.** The
recommendation was to reserve at 1.5 stops. **The pricing of that recommendation was wrong and is
corrected here.** A 1.5-stop reserve costs the opener 0.600 of the limit on its own, leaving 0.400.
Seventy percent of that is a risk of 0.280, but a 0.280 risk reserves 0.420, which is more than the
0.400 left, so the second position is capped by the reserve at **0.267** and there is **no third
position at all**. The pair then absorbs **1.50 stops**, not the 1.87 first published, against the
1.39 the rule gives it. So the alternative buys less than was claimed and it also forbids a third
concurrent position, which RM-036 does not. **The operator heard the recommendation and ruled
otherwise.** His reasoning is that once a position is open the full stop is already accepted,
so reserving more is pretending to a control he has given up.

**The disagreement is real and it is measured, not rhetorical.** The firm reads equity including
floating profit and loss, on touch, at any instant, which is RM-014. RM-037 is the price of the
ruling, priced. Chapter 8 of the manual prints it.

### RM-040
**Claim:** Two positions absorb as many stops as the opener does when they **together** risk two
fifths of the limit, so **a fifth each**. Three do it at **two fifteenths each**. The opener's 2.50 stops
is a property of total open exposure, not of the opener, and it survives splitting.
**Class:** ARITHMETIC
**Source:** `findings/concurrent-positions-2026-08-08.md`
**Notes:** **This is not the rule and the manual must not let a reader mistake it for one.** RM-036
shares headroom rather than absorption, and it accepts the first position's full stop before the
second is sized. This entry records what the alternative would have been, so that a reader can see
which of the two he is following.

### RM-041
**Claim:** Write the daily loss limit as `D` and the maximum loss limit as `M`, both as fractions of
the starting balance. The crossover of RM-007 sits at a drawdown of `(M - D) / (1 - D)`. **On any
plan where `M = 2D`, that same crossover expressed in units of the daily limit is exactly
`1 / (1 - D)`**, which is just over one daily limit on every such plan.
**Class:** ARITHMETIC
**Source:** `chapters/02-the-two-barriers.md` section 2.5. Verified 2026-08-08 across
`D = 0.02, 0.03, 0.04, 0.05`
**Control:** a plan with `M != 2D` breaks the identity at once. On `D = 0.04, M = 0.10` the
crossover balance is 0.937500 and the halving balance is 0.947368
**Notes:** **This is the general form of RM-007 and it is what let chapter 2 drop every firm
number.** The drawdown form is exact but hard to carry. The daily-limit form is one sentence and it
holds for the whole doubling family, which is most of this industry. **Lose a little more than one
full daily allowance in total, over any number of days, and the firm's own limit has become
lethal.**

### RM-042
**Claim:** Take the full permitted loss every day from the starting balance. On a plan where
`M = 2D` the account breaches on the **third** day. On that day the loss the account can actually
survive is **exactly `D` squared** of the starting balance, and the firm permits `(1 - D)² / D`
times that amount.
**Class:** ARITHMETIC
**Source:** `chapters/02-the-two-barriers.md` section 2.6. Verified 2026-08-08 across
`D = 0.02, 0.03, 0.04, 0.05`, where the permitted multiple runs 48.02, 31.36, 23.04 and 18.05
**Notes:** **The `D` squared result is exact, not an approximation.** Day three opens at `(1 - D)²`
and the floor sits at `1 - 2D`, and those differ by `D²` identically. RM-007's chapter carried the
worked figure for one plan and never noticed the identity behind it.

**The consequence points the opposite way to intuition.** `D` sits in the denominator of the
permitted multiple, so **a tighter plan is harsher here, not safer.** Halving the daily limit roughly
doubles the ratio between what the firm authorises on day three and what the account survives. A
trader who reads smaller percentages as a gentler account has it backwards.

### RM-043
**Claim:** A measurement expressed as a fraction of the stop distance transfers from an exchange
futures contract to a contract for difference on the same market. The reason is that such a
measurement is dimensionless, so the question of what one lot represents in each wrapper cancels
before it is asked. What remains is a claim about the shape of price movement, and shape is a
property of the market rather than of the wrapper.
**Class:** REASONED. **Carries no number, and must never be given one**
**Source:** `chapters/03-one-unit-every-vehicle.md` section 3.2
**Notes:** **This argument is what lets RM-001, RM-002, RM-033 and RM-037 say anything at all about
the vehicle the operator will actually trade first.** Part B trades contracts for difference and
every measurement in this manual was made on futures. Without this argument the entire measured half
of the manual is about an instrument the reader does not hold.

**Four failure modes, all of them NOT MEASURED and all pushing the same way.** The bid-to-ask spread
is usually wider than the exchange's and the stop fills on the wrong side of it. The measurements
are regular trading hours only, and a contract for difference trades nearly around the clock. The
price is the broker's own and two brokers can print different extremes for the same minute. And
financing debits equity with no price movement.

**The manual must not estimate the size of any of them.** It is tempting to argue that the
wrapper-to-exchange gap is smaller than the measured gap between gold and the Nasdaq index. Nobody
measured the first quantity, so that comparison would put a number on a reasoned claim, which
chapter 0 forbids. Section 3.3 states the direction only, and the direction is certain: **every
measured figure in this manual is optimistic for a contract for difference, by an unknown amount.**

### RM-044
**Claim:** Under RM-036 the account still cannot reach the floor by losing, because each position
takes a fixed share of what is left and the drawdown decays geometrically. **The margin it leaves is
no longer a protection.** Fourteen consecutive maximally bad days end at **13 cents above the
floor**, at 5.999 percent down against a floor at 6 percent. The same fourteen days under RM-027
ended **343 dollars above it**, at 4.63 percent down.
**Class:** ARITHMETIC
**Source:** the three clauses of RM-036, applied day by day at D = 3 percent and M = 6 percent on a
25,000 balance. Checkable with a calculator, and the v1 figure is quoted from RM-027 as recorded
**Notes:** **This entry exists because RM-027's second consequence read as a safety property and it
does not survive as one.** Both rules decay rather than breach, so the headline sentence is
unchanged. What changed is the size of what the decay preserves. Thirteen cents is at the floor in
every sense except the arithmetic one, and RM-028 says the minimum lot has already stopped the
reader two tenths of a percent earlier.

**The three days that matter are the first three.** The v2 account is 2.748 percent down after one
maximally bad day, 4.335 after two and 5.148 after three. RM-042 is the general form of the same
fact. **The fourteen-day figure is a limit calculation, not a scenario**, and no reader should treat
surviving to day fourteen as a plan.

**The other three consequences of RM-027 are void and are not restated.** The two-form day and the
15-stop single trade are properties of the 0.200 percent rule, and RM-033 replaces the second of
them directly. The withdrawal consequence is void because RM-036 does not read equity through a cap,
and RM-031's answer to it stands on its own.

---

### RM-045
**Claim:** A trade that has already gone a measured distance against the trader is worth much less
than an average trade. Against an unconditional win rate of **44.0 percent on ES, 45.5 on GC and 45.5
on NQ**, the chance of still winning falls to **28.8, 31.9 and 29.8 percent** at a quarter of the
stop, to **16.7, 17.7 and 18.0** at half, to **6.9, 7.2 and 6.8** at three quarters, and to **3.6,
3.0 and 2.2** at nine tenths.
**Class:** MEASURED
**Source:** `findings/early-exit-2026-08-08.md` section 1, script `findings/harness/rule_sim.py`
section 5
**Sample:** 384 trades on ES, 1,379 on GC, 402 on NQ. Regular trading hours, front-month. The
denominator at each distance is the winners still alive plus every loser, because a loser reaches
every distance below one stop by construction
**Notes:** **The three products agree closely and they are three different markets.** ES owns the
body of the loss distribution and gold owns the tail, and neither difference appears here. **There is
no plateau in the fall**, so no distance exists at which a trader can tell himself the trade has
stopped deteriorating.

**The mirror reading, from the same winners.** A stop tightened from the start to 0.75, 0.50 and 0.25
of the original would have killed **about 9, about 26 and about 52 percent of the winning trades**.
Half of all winners spent time past a quarter of their stop.

---

### RM-046
**Claim:** At a 2R payoff, **cutting a trade before half its stop is worse than holding it**, and from
half onward the two choices are worth the same. Cutting costs the distance travelled. Holding costs
**0.136 on ES, 0.044 on GC and 0.106 on NQ** at a quarter of the stop, against a cut cost of 0.250.
At half, three fifths, three quarters and nine tenths every gap between the two is **between 0.000
and 0.046**.
**Class:** MEASURED, with one assumed input
**Source:** `findings/early-exit-2026-08-08.md` section 3
**Assumed inputs:** the payoff, at 2R
**Measured inputs:** the conditional win rates of RM-045
**Notes:** **Gold establishes the first row on its own and the manual says so.** The standard error
on the cost of holding is `(k+1)` times the standard error on the win rate, which at 2R is three
times it. The margin is **about five standard errors on gold**, about 1.5 on ES and about 1.9 on NQ.
**Three products agreeing is not three products each proving it.**

**Every other row is inside about one standard error.** That is a result and not a failure. Chapter 9
declines to invent a tiebreak there, and section 9.5 gives the two non-expectancy reasons that do
decide it.

**The answer past halfway moves with the assumed payoff.** At 1.5R cutting at halfway is better by
0.05 to 0.08. At 2.5R holding is better by 0.08 to 0.13. **So the one open place in the decision is
also the place that depends most on the input nobody measured.**

**Chapter 0's ratchet rule does not bite here**, because this claim argues the reader toward holding
a planned risk rather than toward a larger one. Nothing in it permits a larger position.

---

### RM-047
**Claim:** Under RM-036, closing the opener early hands headroom back and the second trade of the day
gets **both a larger size and more absorption**. At a fresh account the second trade runs **0.320,
0.340, 0.360 and 0.380** times the daily limit when the opener ends at 1.00, 0.75, 0.50 and 0.25 of
its stop, carrying **1.88, 2.06, 2.22 and 2.37** stops of absorption.
**Class:** ARITHMETIC
**Source:** `findings/early-exit-2026-08-08.md` section 4, script section 5
**Notes:** **Size and absorption normally move against each other and here they do not**, because the
reader has released reserved room rather than accepted more risk. The floor clause decides every row.

**The second consequence is the trough and it is not in the table.** A position closed at half its
stop cannot produce a trough past half its stop, which removes the mechanism behind every figure in
RM-037 and RM-038. **Those two effects, and not expectancy, are the reasons chapter 9 permits an
early exit past halfway.**

---

### RM-048
**Claim:** **The move to breakeven cannot be priced from the data collected.** The study records one
adverse excursion per trade with no time ordering, so a winner whose worst moment fell before its
favourable move cannot be told apart from one whose worst moment fell after.
**Class:** NOT MEASURED, and it matters
**Source:** `findings/early-exit-2026-08-08.md` section 5
**Notes:** **This is the action the operator asked about most directly and it is the one the manual
cannot answer.** RM-045's tightened-stop figures are the nearest measurable neighbour and they are
not a substitute. What they support is the direction and the steepness, not any specific trigger.

**The measurement that would close it** is the same query with the favourable excursion and the time
of each extreme recorded alongside the adverse one. That is a change to an existing study rather than
a new one. **Owed: nobody has run it.**

---

### RM-049
**Claim:** **How often a losing run of a given length arrives**, computed exactly over independent
trades and swept across four win rates. Over about a hundred trades, which is roughly seven weeks at
three trades a day, a run of five arrives 97 percent of the time at a 40 percent win rate, 81 percent
at 50, 46 percent at 60 and 15 percent at 70. The expected longest run over the same horizon is about
eight, six, five and three and a half.
**Class:** ARITHMETIC, over an assumed win rate
**Source:** `scratchpad/runs2.py`, an exact recursion over the trailing loss streak. Chapter 10
sections 10.3 and 10.4
**Notes:** **The method is checked against the manual's own first version.** The same recursion
reproduces v1 chapter 6's published run table to the last percentage point at both win rates that
version printed. What changed for v2 is that the table now sweeps four win rates instead of printing
gold's measured one, because D14 requires all three products and no single win rate serves them.

**The horizons are trade counts and not evaluation lengths.** Twenty-one trades and ninety-nine
trades, which is seven and thirty-three trading days at chapter 7's ceiling of three a day. **An
earlier draft called ninety-nine trades "the length of an evaluation" and that is unsupported**: the
model chapters 6 and 11 run on gives each phase far more trades than that, and the expected longest
run grows with the horizon without bound. Corrected 2026-08-09 at the Part A gate.

**The measured win rates are NOT a no-edge baseline, and an earlier draft of RM-049 said they were.**
See RM-054, which corrects it.

### RM-050
**Claim:** **How often a maximally bad day arrives, and how often two or three arrive in a row.** A
day of three losses arrives about one day in five at a 40 percent win rate, one in eight at 50, one
in sixteen at 60 and one in thirty-seven at 70. Two in a row inside about seven weeks arrive 73, 37,
12 and 2 percent of the time. Three in a row arrive 22, 5, under 1 and under 1.
**Class:** ARITHMETIC, over an assumed win rate
**Source:** the same recursion as RM-049, applied at the day level. Chapter 10 section 10.5
**Notes:** **This closes the gap chapter 7 declared.** Chapter 7 section 7.3 gave the cost of a run of
maximally bad days and its own foot block said it had given no frequency. RM-044 is the cost and this
is the frequency, and the pair should be read together.

**Read the two-in-a-row row rather than the three-in-a-row row.** Two is the event that actually
happens, it arrives in more than a third of evaluations at a 50 percent win rate, and RM-044 says it
costs about three quarters of the distance to the floor.

**The day-level figures improve much faster with the win rate than the trade-level ones**, because a
whole bad day needs three losses together and its frequency moves with the cube of the loss rate.

### RM-051
**Claim:** **The risk ramp is worth more than the within-day decay, on all three products.** Deleting
the floor clause and leaving the rest of the rule intact takes the pass rate from 93.0 to 71.5 percent
on ES, 93.9 to 73.1 on gold and 96.9 to 76.0 on NQ. That is 21.5, 20.8 and 20.9 points, against the
decay's 14.7, 16.4 and 17.9 in RM-039.
**Class:** SIMULATED
**Source:** `findings/sizing-rule-2026-08-08.md` section 3b, added 2026-08-09.
`findings/harness/rule_sim.py`, the `use_floor` arm. Chapter 11 section 11.6
**Notes:** **The proposed mechanism is memory, and it is reasoned rather than measured.** The decay
works on a daily limit that resets each morning and the floor clause works on a distance to a line
that never moves, so across a campaign of many days the clause that remembers does more. Nothing in
the harness tests that explanation. It tests only the gap.

**The two clauses overlap and neither figure is an independent contribution.** Removing both costs
27.1, 28.2 and 30.9 points, well short of the 36.2, 37.2 and 38.8 that adding the two separate effects
would predict.

**It carries every limit RM-034 carries**, being the same two assumed inputs, and section 0.4's veto
rule binds it. **What makes it safer than an absolute claim** is that it is a paired comparison with
one clause deleted and every other input held fixed.

**Reproducibility, checked rather than assumed.** The new arm appends to the seed key instead of
extending it for every cell. Every previously published figure in the findings folder prints
unchanged, and that was verified by re-running the whole script.

### RM-052
**Claim:** **Under the v2 rule the balance where the rule has halved your size is the balance where
the firm's daily limit turns lethal**, on any plan whose total loss limit is at least twice its daily
one. The crossover is, by definition, the balance at which the distance to the floor equals exactly
one daily limit, and that is true on every plan without condition.
**Class:** ARITHMETIC
**Source:** `scratchpad/ramp.py`, checked on six plan shapes. Chapter 11 section 11.4
**Notes:** **This is stronger than the same identity was under the v1 rule, and in a narrower form.**
Under v1 it held only on a doubling plan, and the finding in `barriers-arithmetic-2026-08-07.md`
section 5 prints a four-and-ten counter-example that broke it. **Under v2 the four-and-ten plan
satisfies the identity.** What breaks it now is the opposite shape, a plan whose total limit is less
than twice its daily one, because such an account starts below the ramp's corner and its starting
size is already reduced.

**Chapter 2 overstates this and the wording has not been changed.** Chapter 2 section 2.5 says the
identity holds on any plan. It holds on any plan that starts at or above the corner. Chapter 11's
foot block prints the correction, and the open items table below carries the choice.

### RM-053
**Claim:** **After two losses the third trade of the day cannot make the day flat, at any payoff this
manual models.** The third trade would need a payoff of six and a half times its risk past the
handover, three and two thirds at a distance of two, and two and four fifths at a distance of one and
a half or below. Chapter 6's grid stops at two and a half. **After one loss the second trade needs
only about one and a quarter times its risk**, so one loss is recoverable and two are not.
**Class:** ARITHMETIC, over an assumed payoff
**Source:** `scratchpad/green.py`, over the verified day tables. Chapter 13 section 13.3
**Notes:** **The cliff between one loss and two is the finding, not the individual figures.** A trader
who feels the same after both will act the same after both, and only one of the two actions is
supported by the arithmetic.

**Section 6.7's ratchet rule binds it**, because the payoff is assumed. It may argue a reader into
stopping and never into reaching for a larger third trade, which is the direction a reader under
pressure will want to take it. **The chapter's wording was tightened at the Part A gate** from "one
loss is recoverable and comfortably so", which was an endorsement in the forbidden direction, to "one
loss needs a payoff the grid models and two need one it does not".

### RM-054
**Claim:** **The 44.0, 45.5 and 45.5 percent are the LONG side only, over a three-hour horizon, in a
sample period that fell.** The barriers are symmetric, so the short side is 56.0, 54.5 and 54.5 and
the pair sums to the whole by construction. A trade that reached neither barrier inside three hours
was dropped from the sample.
**Class:** MEASURED, and it does not measure what an earlier draft said it did
**Source:** `findings/harness/mae.sql`. The classifier is `long_out`, set to `long_win` when the up
barrier came first, and the sanity block at the foot of the file prints the column as `long_win_pct`.
Chapter 10 section 10.4
**Notes:** **This corrects RM-049 and the first draft of chapter 10 section 10.4**, both of which
called the figure a no-edge baseline and read the three products agreeing to within a point and a half
as a replication. Neither survives.

**Why it is not a no-edge baseline.** Somebody who took every trade in both directions wins half by
construction. The 44 against 56 split reports which way the sample period went, and chapters 4 and 5
both already say that window fell heavily.

**Why the three-product agreement is not a replication.** All three products fell over the same
window, so the agreement has one common cause rather than three independent confirmations. This is
the inflation mechanism recorded in the screen-margin work: correlated arms read as separate
observations.

**What survives, and the advice is unchanged.** No study in this project measures the win rate of any
method, so a reader who has not shown an edge should still read the 40 and 50 percent columns. **That
instruction now rests on the absence of any measurement rather than on this row**, which is a stronger
ground and a less comfortable one.

### RM-055
**Claim:** **A position held across the daily reset arrives having already spent part of the new day's
limit**, not carrying a clean one. Today's limit is measured from the higher of the opening balance and
the opening equity, so a floating loss puts equity below balance, the balance sets the line, and the
floating loss is charged to today at the moment today begins.
**Class:** ARITHMETIC, over the daily-limit baseline in RM-016
**Source:** chapter 14 section 14.1, corrected at the Part A gate 2026-08-09
**Notes:** **The first draft said the opposite**, that the position "sits inside a fresh daily limit
that it did not consume". That is wrong under the manual's own assumed baseline and it errs
optimistic, which is the direction that makes holding across the reset look survivable.

**It depends on a baseline that is assumed rather than confirmed.** If a firm measures the daily limit
from opening equity alone, the floating loss is not charged to today and the corrected section is too
harsh instead of too kind. **The rule that follows is unaffected either way**, because it says do not
hold across the reset.

### RM-056
**Claim:** **A no-edge trader running a fixed position size passes both phases about 6.6, 6.5 and 6.8
percent of the time, and breaches about 74 percent of the time.** With the full rule, the same cell
passes 16.5, 17.0 and 18.4 and breaches 13.1, 10.9 and 6.5. **The control keeps the three-trade day
and a flat two fifths of the daily limit**, removing only the decay and the ramp, so it is a
disciplined trader without adaptation rather than an undisciplined one.
**Class:** SIMULATED
**Source:** `findings/harness/rule_sim.py`, the cell at a 40 percent win rate and a 1.5 payoff with
`frac=None, use_floor=False`. Run 2026-08-09. Chapter 12 section 12.3
**Notes:** **This refutes chapter 12's original reconciliation.** The chapter observed that the
zero-expectancy cell reproduces the industry base rate of about 17 percent and read the agreement as
telling you the base-rate population has no edge. If that population also lacks the adaptive clauses,
and it does, the model puts it near 7 percent. **A population with even less discipline than the
control would score lower still, so 7 percent is the generous reading**, and the two figures therefore
describe different populations and neither confirms the other.

**It also breaks the chapter's claim that every simplification favours the model.** The model grants a
perfect risk rule that the base-rate population lacks, and RM-051 prices that clause at about twenty
points. The direction of the combined error is therefore unknown.

**The coincidence is still printed**, with the control beside it, because a reader holding both
numbers will compare them and omitting it would look like hiding it.

### RM-057
**Claim:** **A standard lot of gold as a contract for difference is a hundred ounces, one pip is ten
cents of price, and one pip is therefore worth ten dollars per standard lot.** The index contracts for
difference carry no equivalent convention: the value of one point per lot is set by the broker and
varies by an order of magnitude between brokers.
**Class:** CONVENTION for gold, NOT MEASURED for the indices
**Source:** Chapter B1 sections B1.3 and B1.4. The gold convention was checked against a worked example
the operator supplied from his own platform: 0.8 lots over a 150-pip stop for a $1,200 budget, which
requires exactly $10.00 per pip per standard lot
**Notes:** **The futures multipliers in section B1.4 are exchange-set and do not vary**, which is the
one place in Part B where a number needs no verification. The index contract for difference is the
opposite case, and chapter B1 refuses to print a figure for it and gives a measurement procedure
instead.

### RM-058
**Claim:** **On a $25,000 account under RM-013's plan terms, the distance to the floor on day one is
exactly 2.000 daily limits**, which is the hinge of the opener's ramp. The worst possible day costs
$687.00 of a $750 daily limit. **The crossover sits at an equity of $24,226.80**, which is 3.093
percent below the starting balance; one maximally bad day leaves the account at $24,313 and a distance
of 1.115, just short of it, and the second day crosses.
**Class:** ARITHMETIC
**Source:** `scratchpad/b3fix.py`, run 2026-08-09. Chapter B3 sections B3.2, B3.3 and B3.4
**Notes:** **The starting coordinate is exact rather than approximate**, and it follows from the total
limit being exactly twice the daily one. RM-052 shows that same ratio is what makes the halving
identity hold, so this plan sits on the boundary of two separate results in Part A.

**CORRECTED 2026-08-09 at the Part B gate, and the correction is the reason this entry exists in this
form.** The first draft of chapter B3 held the daily limit at $750 at every equity, while chapter 2
section 2.4 and chapter 11 section 11.5 both say it is a percentage of a balance that moves. That
error mislabelled every row of B3.3's ramp table and every distance in B3.4's walk, and it put the
crossover at the post-day-one equity of $24,313 rather than at its true $24,226.80. **The dollar
figures survived intact**, because every row below the fresh account sits at a distance of 1.523 or
less, where the floor clause binds all three trades and that clause contains no daily limit. Only
the labels were wrong. The scope matters: the same sentence written as "below a distance of two"
would be false between 1.8421 and 2.0, and it happens to be safe here only because the table steps
straight over that band.

**Every figure here inherits RM-013's status**, which is unverified against the dashboard. Chapter B3
section B3.8 states that plainly rather than presenting the arithmetic as settled.

**REPOINTED 2026-08-10 by the firm switch, and no figure moves.** The plan terms are now RM-061's
rather than RM-013's. They are the same 3 and 6 static from the initial balance, so $750, $23,500,
$1,500 and the starting distance of 2.000 are all unchanged, and so is the crossover at $24,226.80.
**The status is inherited from RM-061 instead, and it is no better**: unverified against a dashboard,
and now with no firm page behind it either.

### RM-059
**Claim:** **The account stops being tradeable twelve days before the arithmetic reaches the floor.**
On a walk of consecutive maximally bad days from a fresh $25,000 account, the first trade of the day
falls to $11.17 on day six, which is under one hundredth of a lot at a 150-pip stop on gold. The floor
itself is not reached until day eighteen.
**Class:** ARITHMETIC
**Source:** `scratchpad/b3fix.py`, run 2026-08-09. Chapter B3 section B3.4
**Notes:** **This corrects two figures from earlier drafts of chapter B3.** The first said forty-two
days to the floor, which was not reproducible; the recomputation gives eighteen. The second put the
tradeability wall at day seven, which used a 100-pip stop on gold. **No month the manual measured
permits a 100-pip stop**: the five floors are 256, 147, 120.5, 125.5 and 101 pips. At the smallest
stop that is legal in four of the five months, the wall arrives on day six.

**The wall is the figure that matters and it is new.** Chapter 7 section 7.3 and chapter 11 section
11.7 both argue in general terms that the ramp converts a fast failure into a slow one. This puts a
date on it, and the date arrives well before the floor does. **The threshold depends on the platform's
minimum lot, on the stop distance and on the account size**, none of which scale together: chapter B3
section B3.6 gives day eight on a $100,000 account and day five on a $10,000 one.

### RM-060
**Claim:** **Nine facts about a prop firm's rule sheet change what Part A tells a reader to do**, and
three of them change something structural rather than a number: a trailing total loss limit, whether
the firm reads equity on touch, and whether there is a time limit.
**Class:** REASONED
**Source:** Chapter B2 sections B2.1 and B2.2
**Notes:** **The nine are derived, not surveyed.** Each is on the list because a different answer
changes a specific thing in Part A, and the chapter names what. **Nobody checked a set of firms to
confirm these nine are the ones that vary in practice**, so the list is complete with respect to this
manual and not with respect to the industry. Chapter B2's foot block says so.

---

## Added by the Alpha Capital switch, 2026-08-10

Six claims. The worked account moved from a FundingPips 2-Step Pro to an **Alpha Capital Pro 6%**, at
the same $25,000, and chapter B3 was rebuilt for it. **RM-061 is the one to read first**, because it
carries the plan terms and it explains why no money figure in the register moved. The other five are
the places where the new firm is known less well than the old one was, and each of them records a
gap rather than closing it.

**Every entry in this section is weaker evidence than the entry it replaces.** The old plan had two
independent published summaries behind its figures. This one has a plan comparison and a help centre
page, and nothing at all behind several rows. That is the honest position and the register states it
rather than presenting a clean sheet.

### RM-061
**Claim:** The account is an **Alpha Capital Pro 6%** at **$25,000**. It runs a **3 percent** daily
loss limit and a **6 percent static** maximum loss limit measured from the initial balance. Both
phase targets are **6 percent**. The activity requirement is **three trading days per phase**.
**Whether the plan carries a time limit is not settled.**
**Class:** EXTERNAL. **Settled** on the plan's identity, because it was chosen rather than found
**Source:** the operator, 2026-08-09, for the choice of firm and plan. The plan comparison this
manual was rebuilt against, for the figures. `chapters/B3-alpha-capital-pro-6.md` section B3.1
**Status:** **The plan is settled. Every figure in it is UNVERIFIED.** No row has been read off a
live dashboard, and none of the figures comes from a firm page. Section B3.8 lists each row with its
own status and with the check that closes it. RM-013's old status line said no number in it came
from a FundingPips page; **the same sentence is true here about Alpha**, and it is now true of more
rows.
**Notes:** **The money does not move, and that is the whole reason Part A needed no edit.** Both
plans are 3 and 6, static from the initial balance, so on $25,000 the daily limit is still $750, the
floor is still $23,500, each phase target is still $1,500, and the distance to the floor on day one
is still exactly **2.000** daily limits. Every entry in this register computed "on Pro terms" or "on
the 3 and 6 plan" carries over with its figures intact, and those entries keep their original
wording as the record of when the work was done.

**The doubling shape is not a coincidence of the variant chosen.** All three Pro variants are built
to the same 2:1 ratio, so RM-030's identity is a property of the family rather than of one product.
RM-052 needs only a total limit **at least** twice the daily one, so this plan sits exactly on the
boundary of that condition and a fresh account starts precisely on the ramp's corner. RM-058 records
that starting coordinate and it is unchanged at 2.000.

**Three things RM-013 carried that this entry does not, and each of them is a loss.** The **no time
limit** line: nobody read the new plan page, so this is unsettled rather than answered, and RM-019,
RM-006, chapter 6 section 6.7 and chapter B2 all lean on there being none. The **contrast plans**:
this register makes no claim about Alpha's other products, its account-size ladder, or whether it
sells a trailing-drawdown variant. RM-013's warning that a trailing floor would invert the risk ramp
is still true as a general fact and chapter 11 section 11.9 owns it; it is no longer attached to a
named plan the reader could be moved onto. And the **source**: two independent published summaries
have become one plan comparison.
**SUPERSEDES RM-013.**

### RM-062
**Claim:** The plan carries a published consistency requirement of **40 percent**, and it is
**scoped to on-demand performance fees**. That scope makes it a condition on taking money out rather
than on whether a phase counts. **What a breach of it costs was never sourced.**
**Class:** EXTERNAL for the threshold and the scope. **NOT MEASURED AND IT MATTERS** for the
consequence of breaching it
**Source:** the plan comparison this manual was rebuilt against. Chapter B3 sections B3.7 and B3.8
**Notes:** **One threshold with one scope replaces three sources giving three answers.** RM-015's
whole subject was FundingPips: no rule during evaluation, a payout cap of 35 or 45 percent or none,
and a dependence on which payout cycle the account was bought on. None of that transfers, and the
payout-cycle question that decided it is closed with it.

**The 2026-08-08 reversal survives and it is sharper against a published number.** Under RM-036,
three winning trades in one session bank **174 percent of a phase target**, so a reader can finish
the money side of a phase in a day and hold a best-day share of **100 percent** against a published
**40**. That is a rule this manual contains, arguing a reader into exactly the shape the threshold is
aimed at.

**The reassurance is thinner than it was.** Chapter B2 section B2.3 and chapter 12 section 12.6 both
say a consistency rule usually delays a payout rather than failing an account. **Neither is a
statement about this firm**, and chapter B3 section B3.7 says so in the same breath as it prints the
threshold. If a breach here can do more than delay a fee, the section is the wrong shape. **Owed, and
both are in the open items table:** what a breach delays, and whether this account takes performance
fees on demand at all, which is what decides whether the threshold reaches the reader.
**SUPERSEDES RM-015.**

### RM-063
**Claim:** The plan requires **three trading days per phase**. **No inactivity clause was sourced for
this firm.**
**Class:** EXTERNAL, unverified
**Source:** the plan comparison this manual was rebuilt against. Chapter B3 section B3.1
**Notes:** **Where three trading days bites is the good day, not the quiet one.** RM-062's winning
session clears the money side of a phase before the close, and the phase still wants its three days,
so the target arrives before the phase does. That is the only place this row touches RM-036. The
quiet day is unaffected, and chapter 10's instruction not to force a trade stands.

**The 30-day inactivity clause does not come across, and the gap is worse than the rule was.**
RM-029 recorded a fully closed trade at least once every 30 calendar days, and called it the only
rule in this register that could end an account with no loss at all. **Nothing equivalent was sourced
here, so the register does not know whether this reader has such a clause.** A rule you know about
costs one line in the weekly review. A rule you have not read costs an account. Do not carry the 30
days over on the assumption that firms are alike.
**SUPERSEDES RM-029.**

### RM-064
**Claim:** **Whether this firm reads equity, including floating profit and loss, on touch and at any
instant, is unverified for this plan.**
**Class:** NOT MEASURED AND IT MATTERS
**Source:** chapter B3 section B3.8, and the chapter's closing block, which names this as one of two
rows carried over from the old plan without being re-sourced
**Notes:** **The claim is unchanged in content. What changed is that nothing supports it here.**
RM-014 was EXTERNAL and operator-confirmed, and the confirmation was about the FundingPips account.
Breakout's published rules remain a real source for the *form* of such a rule and remain somebody
else's rule sheet.

**Part A assumes it everywhere and should keep assuming it, because it is the harsher reading.**
RM-001, RM-002, RM-005, RM-021, RM-022 and RM-039 all exist because of it. If the firm turned out to
read closed trades only, every one of those entries would be conservative rather than wrong, and no
chapter would become unsafe. **So this gap is expensive in size and cheap in risk**, which is the
opposite way round from RM-063.

**It closes for the price of one written question**, which is what section B3.8 tells the reader to
send. Until it is answered, no chapter may describe the on-touch reading as confirmed.

### RM-065
**Claim:** **Nothing about this firm's prohibited strategies, its restrictions around scheduled news,
its payout schedule, its profit split or its ladder of account sizes was sourced**, and none of it is
in the manual. RM-062 adds what a consistency breach costs and RM-063 adds any inactivity clause, so
the count of unsourced firm facts is seven.
**Class:** NOT MEASURED AND IT MATTERS
**Source:** chapter B3's closing block, "What this chapter leaves out, and why"
**Notes:** **This entry replaces RM-032 rather than updating it.** RM-032 was a judgement the
operator made after reading a generic prohibited-strategy list, and it recorded on its own face that
it would stop being current the day the plan changed. The list it judged belonged to the old firm and
the manual no longer prints one, so the judgement has nothing left to attach to.

**The first two of the five belong to a class chapter 12 section 12.1 names**: rules that end an
account for something other than losing money. Good risk management cannot survive one; it can only
know about it. That is why they are registered as a gap and not as a low-priority errand.

**A half-remembered prohibition is worse than a stated gap**, which is the chapter's own reason for
leaving them out. **Do not fill any of these in from an industry norm, from the old firm's answers,
or from what a comparable plan usually does.** An invented Alpha figure here would be indistinguishable
from a sourced one three months from now.
**SUPERSEDES RM-032.**

### RM-066
**Claim:** The daily limit's baseline is **the day's open**. The firm's help centre fixes the limit
to the balance and equity at the start of the trading day. **Which of the two it takes was not
sourced**, and the same page also summarises that realised gains do not increase capacity, which does
not follow from a baseline fixed at the open. **So whether a closed win widens the rest of the day is
unverified.**
**Class:** EXTERNAL, **partly resolved**
**Source:** chapter B3 sections B3.7 and B3.8, reporting the firm's help centre. Chapter B3's closing
block prints both sentences rather than choosing between them
**Notes:** **Half of RM-016's baseline transfers and half does not.** "The higher of the day's
opening balance and its opening equity" came from two published summaries of a FundingPips plan. The
day's-open half is the half chapter 6's win term needs and it is now sourced here; the "higher of"
tie-break is not. **The reset half of RM-016 transfers whole**, at 00:00 platform time and GMT plus
three, with the daylight-saving question exactly where the council gate left it.

**This is the row that sits under the closed-win ruling.** The open items table records that ruling
as closed on the manual's side: a closed win widens today's headroom, which is what the harness and
the chapters already ship. **On the firm's side one page carries a sentence each way**, and chapter
B3 section B3.7 prints both. On the crediting reading a three-win session banks **$2,616** and the
third trade is $588. On the other reading the third trade is **$525** and the day banks **$2,490**.

**Both readings clear a whole phase target in one session**, so RM-062's payout problem survives the
answer and does not wait on it. What does wait on it is the size of the second and third trades of a
winning day, which is not a small thing to leave open.

---

## Imported from the trader manual

Referenced, never restated. Read them in `../trader-manual/claims-register.md`.

| ID | What this manual uses it for |
|---|---|
| C-053 | The noise floors, and the monthly drift underneath RM-011. ES 15.50 / GC 11.60 / NQ 100.25, each ±15% |
| C-054 | Which hours actually move, for the session chapters |
| C-055 | The random-entry baseline. 42% at 1R among resolved trades |
| C-056 | Three-hour travel against the session's stop. **Provisional**, do not quote without its warning |
| C-057 | Slippage is permanently unmeasurable from fills. Bounds what RM-002 may claim |
| C-060 | Spread and depth by hour. Why overnight overshoot is likely worse than RM-002 measured |
| C-086 | Gold's drift-adjusted directional baseline, 46.9%. There is no free long |
| C-087, C-089 | Two directional nulls. Why the manual assumes no edge |
| C-093 | The day-matched comparator. The bar any claimed edge must beat |
| C-094 | Run lengths. Chapter 06 references these and does not restate them |
| C-106 | The no-day-effect control |

---

## Open items

| item | blocks | owner |
|---|---|---|
| **Verify RM-061 against the live dashboard**, starting with the daily limit and the total limit | v1 chapters 01, 04 and 05, and **the whole of Part B**. RM-058 and RM-059 are exact arithmetic on top of an unverified plan sheet, so every dollar figure in chapter B3 inherits the doubt. **The firm switch made this row worse, not better**: the old figures had two independent published summaries behind them and these have a plan comparison. Chapter B3 section B3.8 lists each figure and its status, and says which two dashboard readings would close most of them | operator |
| **Whether the total loss limit is really static**, or trails the highest equity reached | **chapter 11 in its entirety, and with it the risk ramp and the whole idea of banked profit as a permanent cushion.** RM-061 records it as static and unverified. Chapter B2 section B2.2 calls it the most important question on any rule sheet and section B2.5 says not to buy an account before answering it | operator |
| **Which shape the daily loss limit takes**: measured from the day's open, or trailing from the highest equity reached today | **PARTLY RESOLVED 2026-08-10 by RM-066.** The firm's help centre fixes the limit to the balance and equity at the start of the trading day, so on the one page that was read the baseline is the day's open rather than a trailing high. **That is a help centre page and not a dashboard**, and two things under it are still open: the tie-break between balance and equity, which was not sourced, and whether a closed win widens the day, which sits in the closed-win row below | operator |
| ~~**Which payout cycle the account is on**, weekly or daily~~ **CLOSED 2026-08-10 by the firm switch.** It was a FundingPips question and its only job was to decide RM-015, which RM-062 supersedes. The new plan publishes one threshold, so no cycle has to be identified to read it | | |
| **Whether this account takes performance fees on demand**, which decides whether the 40 percent consistency threshold reaches the reader at all | RM-062, chapter B3 section B3.7 and chapter 12 section 12.6. Chapter 12 resolves the direction without the answer, because spreading profit over more days is an argument for a smaller size and section 0.4's ratchet rule admits it either way | operator, from the dashboard |
| **What a breach of the 40 percent consistency requirement actually costs.** Chapters B2 and 12 say a consistency rule usually delays a payout rather than failing an account, and neither is a statement about this firm | RM-062, chapter B3 section B3.7 and chapter 6 section 6.8. **If a breach here can do more than delay a fee, section B3.7 is the wrong shape** | operator, in writing to support |
| **Whether the plan carries a time limit.** Nobody has read the plan page | RM-061, and through it RM-019 and RM-006, whose "no deadline" premise came off RM-013. Also chapter 6 section 6.7's honest floor and chapter B2. **A deadline only ever argues a size smaller**, so the direction of the doubt is known even while the answer is not | operator |
| **Whether the firm reads equity including floating profit and loss, on touch** | RM-064, and behind it RM-001, RM-002, RM-005, RM-021, RM-022 and RM-039. Part A assumes it everywhere. **It is the harsher of the two readings**, so being wrong here costs size and not safety | operator, in writing to support |
| **Nothing about this firm's prohibited strategies, its restrictions around scheduled news, its payout schedule, its profit split, its account-size ladder or any inactivity clause was sourced** | RM-065 and RM-063. The first two belong to the class chapter 12 section 12.1 names, rules that end an account for something other than losing money. **Do not fill any of them in from an industry norm or from the old firm's answers** | operator |
| Overnight overshoot is not measured | a stated gap in chapters 04 and 09 | research |
| Confirm the reset's local time in summer and in winter | RM-016 and RM-066, chapter 08 rule 5, chapter 09.2, chapter B3 section B3.1 and chapter 14 section 14.1. **The firm switch changed nothing here**: the new plan resets at 00:00 platform time on a GMT plus three offset and the daylight-saving question is exactly as it was | operator |
| **The rng is shared across tables in `sizing_sim.py`**, so adding a risk row moves later figures by about 0.3 points | reproducibility of RM-004 to RM-006 and RM-019 only | **CLOSED for v2.** `rule_sim.py` seeds every cell from its own coordinates, so RM-033 to RM-040 do not carry it. `sizing_sim.py` still does and stays as the v1 record |
| **Nothing measures the win rate or the payoff on this system.** It is the largest limit on RM-034 and RM-035 by a wide margin | how much weight chapter 6 may put on its own grid | operator, from live results |
| **Overnight excursion and the contract-for-difference spread are still unmeasured**, and Part B trades contracts for difference | RM-033 and RM-037 transfer to the real vehicle only by the argument in chapter 3 | research |
| ~~**May a simulated result retire an argument FOR a smaller size?**~~ **RULED 2026-08-09. Yes, on one condition: the argument being retired must itself be simulated, so the retirement is a correction of that simulation rather than a new result.** That is what RM-035 is against RM-004. A simulation may NOT retire a *measured* reason for caution, which is the case chapter 0's ratchet exists for. **The operator attached a second half to the ruling**: his sizing rule is a recorded decision, not a simulated finding, so no simulation may move it in either direction. RM-035 already records the 70-versus-50 choice on that basis | chapter 6 section 6.2 may now state the principle instead of calling the question unsettled | **CLOSED** |
| **`gc_win.csv` and `nq_win.csv` carry negative draws**, at a minimum of -0.3276 and -0.0175, meaning the recorded trough sat above the entry. Harmless, because a negative draw cannot breach, but RM-001 does not mention it | nothing. A disclosure gap in RM-001 | research |
| ~~**The harness credits closed winners into the day's headroom** and the stated rule does not say it does~~ **RULED 2026-08-09. A closed win DOES widen today's headroom.** The crediting reading is now the rule, which is what the manual and the harness already shipped, so no published figure moves and no chapter needed recomputing. **The operator also declined a cap on later positions**, offered as a fourth clause capping any trade at the size of the first: the rule stands at three clauses exactly as written, and the winning day's third trade stays at 0.784 of the daily limit | chapter 6 section 6.1 and chapter B3 section B3.7 now state it as a ruling rather than an assumption | **CLOSED on the manual's side.** D16 in `PLAN-v2.md`. **A separate and still-open question sits underneath it**: the ruling is correct only if the firm measures the daily limit from the day's opening balance, which is unverified. **REOPENED on the firm's side 2026-08-10 by RM-066**, and it got sharper rather than vaguer: one page of the new firm's own help centre fixes the limit at the day's open and also summarises that realised gains do not increase capacity. Chapter B3 section B3.7 prints both readings, at $2,616 banked and at $2,490 |
| ~~**RM-028's March check has not been recomputed** under RM-036~~ **CLOSED 2026-08-08, second review.** Recomputed: the March floor of 25.60 points puts the smallest-size wall at five times that above the floor, which is about 5.5 percent down and about one twelfth of the distance unspent. Chapter 7 section 7.4 already prints it | | research |
| ~~**RM-015 reversed.** Under RM-036 a single winning day can bank 174 percent of a phase target, so the manual now does contain a rule that could breach a payout consistency cap~~ **WRITTEN 2026-08-10, and the reversal is now against a published number.** Chapter 12 states it and chapter B3 section B3.7 works it against the 40 percent threshold RM-062 records: a best-day share of 100 percent against a published 40. **The finding is unchanged and the register is no longer owed the writing.** What stays open is the consequence of a breach, which has its own row above | chapter 12 and chapter B3, both edited | **CLOSED** |
| **Chapter 9 section 9.8's five-line rule list omits chapter 9.4's third band.** Section 9.4 rules "past nine tenths, hold". The rule list says only "past half, cut if…", with no upper bound, so a reader working from the list cuts at nine tenths against the ruling. Chapter 15 was corrected at the Part A gate to carry all three bands, so chapter 9 is now the only place with the gap. One line fixes it | chapter 9 section 9.8, a committed and reviewed chapter outside the Part A section 3 scope | **operator ruling owed** |
| **Nobody has measured how long an evaluation takes**, in trades or in days. Chapter 10 needed a horizon and used ninety-nine trades, and the model chapters 6 and 11 run on gives each phase far more than that. The chapters now state trade counts instead of calling any of them an evaluation | the headline run figure in chapter 10 section 10.3 and the inoculation in chapter 13 section 13.4, both of which grow with a longer horizon | research, or operator from live results |
| ~~**Chapter 2 section 2.5 overstates the halving identity**~~ **RULED 2026-08-09, amend.** Section 2.5 now states the condition (a maximum limit at least twice the daily one), says it is satisfied by nearly every plan the reader will meet, names the failing shape and hands the worked case to section 11.4. **The operator noted that every plan he has seen sets the total at exactly twice the daily limit**, and the wording carries that: the condition is presented as near-universal rather than as a caveat. Chapter 11's foot block has softened from a correction to a hand-off, as planned | chapter 2 section 2.5 and chapter 11's foot block, both edited | **CLOSED** |
| ~~Confirm whether a withdrawal lowers the static MLL floor~~ **CLOSED 2026-08-07** by RM-031 | | operator |
| ~~Confirm the plan is 2-Step Standard and not Zero~~ ~~**CLOSED 2026-08-07.** It is 2-Step Pro, per RM-013~~ **SUPERSEDED 2026-08-10.** The account is an Alpha Capital Pro 6% at the same $25,000, per RM-061, and the row it answered belongs to a firm the manual no longer works | | operator |
| ~~Ask whether the plan has a minimum trading day count or an inactivity rule~~ ~~**CLOSED 2026-08-07** by RM-029~~ **HALF REOPENED 2026-08-10 by RM-063.** The trading-day count is answered for the new plan, at three per phase. **No inactivity clause was sourced for this firm**, and RM-029's 30 days does not carry over | | operator |
| ~~Read the firm's prohibited-strategy page and log it~~ ~~**RULED 2026-08-07** by RM-032, which is a judgement rather than a reading~~ **REOPENED 2026-08-10 by RM-065.** RM-032 judged the old firm's list, the manual no longer prints one, and nothing about this firm's prohibitions is known | | operator |
| ~~NQ's 1.5-point win-rate gap against the register~~ **CLOSED 2026-08-07.** Explained in full as a data-vintage artefact | | `findings/adverse-excursion-2026-08-07.md` section 2 |

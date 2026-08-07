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
| `ASSERTED` | Stated by the operator from experience. Admissible. **Never carries a number** |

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
1**: 1.03 on the 3 and 6 plan, 1.05 on the 5 and 10 plan. Both FundingPips plans have that shape and
so does most of the industry. **So the firm's daily limit stops protecting the account after one
maximally bad day.** It is a limit that permits ruin, and a personal daily stop is the only daily
limit that is actually a limit.
**EXTENDED 2026-08-07 by RM-030.** On any account where the maximum limit is exactly twice the daily
one, this crossover and RM-027's halving balance are **the same balance**, by identity.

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
floor**. That count is the same on both FundingPips plans.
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

### RM-015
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
he bought, sits on his own dashboard. **This manual contains no rule that could breach such a cap**,
because a three-trade day at 0.200 percent cannot produce a dominant single day.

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

### RM-029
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
against 0.947368. **Both FundingPips plans have the doubling shape**, so on both of them the reader
has one number to know rather than two. On a plan without it the two separate, and chapter 07
section 7.4 needs redoing.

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
**Claim:** No item on the generic prohibited-strategy list in chapter 11 section 11.9 touches a
method of this type.
**Class:** ASSERTED, operator
**Source:** the operator, 2026-08-07, having read the list
**Notes:** **Registered as a judgement, not as a reading of the contract.** Nobody read one item of
that list off a FundingPips page. It is also a judgement made once, so it stops being current the
day the plan or the method changes. Chapter 11 section 11.9 states both limits in the reader's own
words and tells him when to run it again.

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
| Verify RM-013 and RM-016 against the live dashboard | exact figures in chapters 01, 04, 05 | operator |
| **Which payout cycle the account is on**, weekly or daily. It decides RM-015 | the gap in chapter 11's table | operator |
| Overnight overshoot is not measured | a stated gap in chapters 04 and 09 | research |
| Confirm the reset's local time in summer and in winter | RM-016, chapter 08 rule 5, chapter 09.2 | operator |
| **The rng is shared across tables in `sizing_sim.py`**, so adding a risk row moves later figures by about 0.3 points | reproducibility of RM-006 only | operator to rule |
| ~~Confirm whether a withdrawal lowers the static MLL floor~~ **CLOSED 2026-08-07** by RM-031 | | operator |
| ~~Confirm the plan is 2-Step Standard and not Zero~~ **CLOSED 2026-08-07.** It is 2-Step Pro, per RM-013 | | operator |
| ~~Ask whether the plan has a minimum trading day count or an inactivity rule~~ **CLOSED 2026-08-07** by RM-029 | | operator |
| ~~Read the firm's prohibited-strategy page and log it~~ **RULED 2026-08-07** by RM-032, which is a judgement rather than a reading | | operator |
| ~~NQ's 1.5-point win-rate gap against the register~~ **CLOSED 2026-08-07.** Explained in full as a data-vintage artefact | | `findings/adverse-excursion-2026-08-07.md` section 2 |

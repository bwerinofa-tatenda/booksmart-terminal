# Chapter B1. The vehicles you trade

Part A never told you how many lots to buy. That was deliberate, and this chapter is where the debt
is paid.

**Every rule in Part A produces a fraction.** Two fifths of the daily limit, seventy percent of the
headroom, a fifth of the distance to the floor. A fraction is not an order. **This chapter turns a
fraction into a position size on the instrument in front of you**, and it does so with one division
that never changes, whatever you trade.

**Read this chapter once for the vehicle you actually trade and skip the rest.** It covers two
families of instrument, and most readers will use one of them for a year before they touch the other.

---

## B1.1 The one division

Everything in this chapter is an application of a single line.

> **position size = the money you are willing to lose, divided by what one unit of the instrument
> loses over your stop distance.**

**The top of that fraction comes from Part A** and it is a money amount by the time you reach here.
Chapter B3 works it out for a real account. **The bottom comes from the instrument** and it is the
only thing this chapter has to teach you.

**So the whole problem is the bottom of the fraction.** How much money does one contract, or one lot,
gain or lose when the price moves by the distance of your stop? Answer that and the division is
arithmetic.

**Round the answer down, always.** Rounding up puts you over the budget Part A computed, and the
budget is the thing that keeps the guarantee in chapter 7 (The size of one day) true.

---

## B1.2 The two families, and why you start with one of them

**A contract for difference** is an agreement with your broker that pays you the change in a price.
You choose the size in lots, and a lot can usually be divided into hundredths. **Nothing expires.**

**A futures contract** is a standardised agreement traded on an exchange. The size is fixed by the
exchange and you buy whole contracts, never a fraction of one. **It expires**, which is what chapter
14 section 14.6 is about.

| | contract for difference | futures |
|---|---|---|
| smallest step | usually one hundredth of a lot | one contract |
| set by | your broker | the exchange |
| expires | no | yes |
| the instruments in this manual | XAUUSD, NAS100, US500 | GC, NQ, ES, and their micros |

**The difference that decides which one you trade is the smallest step.** A contract for difference
divides finely, so a small account can size correctly. A futures contract does not divide at all, so
a small account often cannot buy even one without breaking its own budget. **Section B1.5 puts a
number on that**, and the number is larger than most readers expect.

**Normal prop firms trade contracts for difference. Futures prop firms trade futures.** That is the
practical reason you will meet the first family first.

---

## B1.3 The unit of a contract for difference

**A standard lot of gold is one hundred ounces**, and the price is quoted in dollars per ounce.

**One pip on gold is ten cents of price.** So a one-pip move is worth ten dollars on a standard lot,
because a hundred ounces times ten cents is ten dollars.

| | XAUUSD, one standard lot |
|---|---|
| contract size | 100 ounces |
| one pip | $0.10 of price |
| value of one pip | **$10.00** |
| value of one pip, at the usual minimum of 0.01 lots | $0.10 |

**Work an example, because the arithmetic is easier to trust once you have seen it.** Suppose your
budget is one thousand two hundred dollars and your stop is a hundred and fifty pips away. One
standard lot loses ten dollars per pip, so it loses one thousand five hundred dollars over that stop.
Divide twelve hundred by fifteen hundred and you get **0.8 lots**.

**Now the warning, and it is the most expensive sentence in this chapter.** **The index instruments
are not standardised the way gold is.** One broker's NAS100 pays one dollar per index point per lot.
Another broker's pays ten. **The same order at the same broker-quoted price can carry ten times the
risk you intended**, and nothing on the chart tells you which one you have.

| | you must read this off your own platform |
|---|---|
| NAS100 or US100 | value of one point, per lot |
| US500 or SPX500 | value of one point, per lot |
| minimum lot size | usually 0.01, sometimes 0.1 |

**How to check it in one minute, with no arithmetic.** Open the instrument's contract specification on
your platform. Find the contract size. Then open a position of the minimum size on a demonstration
account, note the profit figure, let the price move by ten points, and note it again. **The difference,
divided by ten, is your value per point.** If that does not match the specification, trust the
demonstration account, because that is the one that pays you.

---

## B1.4 The unit of a futures contract

**These are set by the exchange and they do not vary by broker.** That is the good half of trading
futures. The bad half is section B1.5.

| contract | what one point or one dollar of price is worth |
|---|---|
| **ES**, the full S&P 500 | $50 per index point |
| **MES**, the micro S&P 500 | $5 per index point |
| **NQ**, the full Nasdaq | $20 per index point |
| **MNQ**, the micro Nasdaq | $2 per index point |
| **GC**, full gold | $100 per dollar of price, because a contract is 100 ounces |
| **MGC**, micro gold | $10 per dollar of price, because a contract is 10 ounces |

**A micro is one tenth of its full contract in every case.** That is the only relationship you need to
remember, and it is why the micros exist.

---

## B1.5 The wall, in real money

Chapter 3 (One unit, every vehicle) argued that a futures contract can be too large for an account to
size correctly. **This section is that argument with the numbers filled in**, and the numbers are
harsher than the argument sounded.

**Take a reader on the account chapter B3 works through.** His first trade of the day may risk three
hundred dollars. Put his stop exactly at the measured noise floor for each product, which chapter 4
(The stop is a measurement) says is the narrowest defensible stop there is.

| contract | risk of one contract, stop at the floor | contracts he can afford |
|---|---|---|
| ES, full S&P 500 | $775 | **none** |
| MES, micro S&P 500 | $77.50 | 3 |
| NQ, full Nasdaq | $2,005 | **none** |
| MNQ, micro Nasdaq | $200.50 | 1 |
| GC, full gold | $1,160 | **none** |
| MGC, micro gold | $116 | 2 |

**Not one of the three full-size contracts is available to him.** A single ES contract at the tightest
defensible stop risks more than twice his whole daily limit. **This is not a preference. It is
arithmetic**, and no amount of confidence in the trade changes it.

**Now widen the stop to something realistic.** A stop sitting exactly on the noise floor is the
narrowest one the measurement permits, and chapter 4 recommends going wider. At one and a half times
the floor:

| contract | risk of one contract | contracts he can afford |
|---|---|---|
| MES, micro S&P 500 | $116.25 | 2 |
| MNQ, micro Nasdaq | $300.75 | **none** |
| MGC, micro gold | $174 | 1 |

**The micro Nasdaq has just fallen off the table too.** At seventy-five cents over budget, it fails by
a quarter of one percent. **That is the wall chapter 3 warned about**, and it does
not announce itself. It appears as a rounded-down size of zero.

**So the rule is that you take no trade.** Chapter 3 section 3.4 ruled on this and chapter 15 item 5
repeats it. A position you cannot size correctly is not a smaller position. It is not a position.

---

## B1.6 The balance at which each contract opens up

**The wall moves as the account grows**, so it is worth knowing where each contract becomes available.
These are the balances at which a first trade of the day can afford exactly one contract with its stop
at the noise floor.

| contract | becomes tradeable at about |
|---|---|
| MES, micro S&P 500 | $6,500 |
| MGC, micro gold | $9,700 |
| MNQ, micro Nasdaq | $16,700 |
| ES, full S&P 500 | $65,000 |
| GC, full gold | $97,000 |
| NQ, full Nasdaq | **$167,000** |

**Read the Nasdaq row twice.** The full contract needs an account of about a hundred and sixty-seven
thousand dollars before this manual's own first trade can pay for one of them. **The Nasdaq is the
most expensive instrument in the manual by a wide margin**, because it combines the largest noise
floor with a substantial multiplier.

**These are thresholds for one contract, which is the worst place to sit.** At exactly one contract
you have no ability to size at all: every trade is the same size, and the rule's three clauses have
nothing to work with. **Chapter 11 (The risk ramp) stops functioning at that point**, because a ramp
that can only choose between one contract and none is not a ramp. **Prefer the vehicle that still
divides**, and treat these thresholds as the point where a contract becomes possible rather than the
point where it becomes sensible.

---

## B1.7 The lot size moves even when nothing else does

**Chapter 4 measured the noise floor and found that it moves.** Gold's floor was measured five times
over five months. Put those five measurements through the division in section B1.1, at the same
account, the same budget and the same rule.

| when the floor was measured | the floor, in pips | lots, at a $300 budget |
|---|---|---|
| March | 256 | 0.117 |
| April | 147 | 0.204 |
| May | 120 | 0.249 |
| June | 126 | 0.239 |
| July | 101 | **0.297** |

**Your correct position size in July is two and a half times your correct position size in March**,
with no change to your account, your rule, your confidence or your method. **The only thing that
changed is the market.**

**This is the whole case for remeasuring, expressed as the number you actually type into the
platform.** A trader who measured his floor in March and never looked again would have been trading
at forty percent of his correct size in July. He would not have breached anything. **He would simply
have made less money than his own rule permitted**, for four months, without ever seeing the error.

**And read the March row for the other failure.** A gold stop outside March's floor needed two hundred
and fifty-six pips. **A reader who has decided that his widest acceptable stop is a hundred and fifty
pips had no gold trade available to him in March at all**, and the correct response was to trade
something else or nothing.

---

## B1.8 Cost, and where it lands

Chapter 14 section 14.5 explained that every cost falls on the same equity the firm reads. **This
section says only where to find the numbers**, because they belong to your broker and not to this
manual.

**Three things to look up and write down**, once, for each instrument you trade.

1. **The spread**, in pips or points, at the times of day you actually trade. Not the advertised
   average.
2. **The commission**, per lot or per contract, charged on both entry and exit.
3. **The financing charge**, per lot, per night. This applies to contracts for difference only and it
   is charged for holding rather than for trading.

**Compare the spread against your stop distance and you will see whether it matters.** A two-pip
spread against a hundred-pip stop is two percent of your risk. The same spread against a twenty-pip
stop is ten percent, and chapter 4 already told you not to use a twenty-pip stop.

**The financing charge is the one that surprises people**, because it arrives on days you did not
trade. Chapter 14's instruction to reconcile equity rather than results exists mostly to catch it.

---

## What is established and what is not

**Convention, and it does not vary:** every figure in section B1.4. Contract sizes and multipliers for
the six futures contracts are set by the exchange, published, and stable over the life of this manual.

**Convention, with one qualification:** the gold contract for difference in section B1.3. A hundred
ounces to a standard lot is close to universal, and the arithmetic was checked against a worked
example the operator supplied from his own platform. **The index instruments carry no such
convention**, which is why section B1.3 refuses to print a number for them and tells you to measure it
instead.

**Measured:** the noise floors used throughout, which come from chapter 4 and are the rebuilt
thirty-minute figures. The five gold measurements in section B1.7 are five separate monthly
measurements from the same study, on between seven and twenty-one days each. **March rests on seven
days and is the weakest of the five.**

**Arithmetic:** every table in sections B1.5, B1.6 and B1.7. Each is the division in section B1.1
applied to a measured floor and a stated budget, computed rather than estimated.

**A limit on sections B1.5 and B1.6 worth stating plainly.** They place the stop at the noise floor,
or at one and a half times it. **Your stop is set by your trade and not by a multiple of the floor**,
so treat these as the boundary of what is possible rather than as a prediction of your own sizes. A
wider stop moves every wall further away.

**Not measured, and it matters:** your broker's actual value per point on the index instruments, your
actual spread, your actual commission and your actual financing rate. **Five numbers, all of them
yours, none of them in this project.** Section B1.3 and section B1.8 tell you how to get them, and
until you do, no position size in this chapter is yours.

**Not measured:** whether the noise floors measured on futures data transfer to the contract for
difference on the same underlying market. Chapter 3 argues that they should, because both track the
same market. **The argument is reasonable and nobody has checked it**, and the contract for difference
is what most readers of this manual will actually trade.

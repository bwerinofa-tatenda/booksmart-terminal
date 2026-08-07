# Chapter 3. The stop is a measurement, not a preference

Chapter 02 told you that R is money, and that lots come from R divided by the stop. So the stop
decides your size. Get the stop from the market, not from a habit.

**Part 9.2 of the trader manual owns the stop.** It says where the stop goes and why it does not
move once placed. This chapter does not repeat it. This chapter adds one thing. On a prop account
the stop is also the denominator of your position size, so a stop chosen badly does not only lose a
trade. It sets the wrong size on every trade you take that month.

---

## 3.1 A stop is a statement about noise

A stop is not a statement about how much you can afford to lose. That is R, and R lives in
chapter 04.

A stop is a statement about the market. It says this. **Beyond this distance, price is no longer
noise. It is a move.**

So the stop has a floor, and the research measured it. Below the floor you do not risk a small
amount. You pay to find out which way ordinary noise went.

---

## 3.2 The measured floor

The trader manual measured the median range of a 30-minute bar in regular hours, on front-month data
over a matched eight-week window.

| product | median 30-minute range | median 15-minute range |
|---|---|---|
| ES | 15.50 points | 11.00 |
| GC | 11.60 points | 8.30 |
| NQ | 100.25 points | 74.75 |

**Each figure carries about plus or minus 15 percent.** That range is part of the measurement and
you must carry it. The register records the reason. Thirty-one trading days cannot support four
significant figures, and an earlier version of the manual printed four of them anyway.

**Read the 30-minute row, not the 5-minute row.** Your trades last 30 minutes to several hours. The
trader manual gives the rule. Describe a phenomenon at the timeframe where it lives. Decide at the
timeframe where the trade lives. A stop sized off a 5-minute bar is about two and a half times too
tight for a trade that runs for hours.

---

## 3.3 The floor is not a constant, and gold proves it

This is the part that costs money if you miss it.

**Gold's median 30-minute range by month, in points:**

| month | median range |
|---|---|
| March 2026 | 25.60 |
| April | 14.70 |
| May | 12.05 |
| June | 12.55 |
| **July** | **10.10** |

Gold's noise more than halved in four months.

**So a stop of a fixed number of pips is a different trade every month while it looks like the same
one.** Take the operator's 120-pip example, which is 12 points. In March that was 47 percent of a
typical bar, which is not a stop at all. In July it was 119 percent, which is a wide one.

**The consequence for size is direct.** At a fixed $125 of risk, sizing from the current floor gives
0.049 lots in March and 0.124 in July. The same rule, the same money at risk, and two and a half
times the position. That is correct. The market changed and the rule followed it.

A fixed pip stop cannot give you a size, because it does not know what month it is.

---

## 3.4 How far outside the floor

**The median is not a floor.** At the median, an ordinary bar exceeds your stop about half the time.
That is the point the trader manual's register makes plainly, and it does not settle the question.
Whether you place your stop at the median, or at the 75th percentile, or at the 90th, is a risk
decision. **It multiplies straight into your position size and nobody measured the best answer.**

The research did measure the cost of going tighter, and that cost lands on the other side of the
trade.

**On trades that reached their target, the adverse excursion ran to a median of 0.28 of the stop.**
The p90 was 0.72 and the p95 was 0.87. So nearly a tenth of winners spent time at seven tenths of
the stop before they worked, and one in twenty reached nine tenths.

So a stop at three quarters of your normal distance turns about **one winner in ten into a loser**.
You do not save money on those trades. You convert a full win into a full loss.

**The practical rule.** Place the stop where the trade is wrong. Then check that the floor is inside
it. If the stop must go inside the floor for the trade to make sense, you do not have a trade.

---

## 3.5 Changing timeframes without measuring again

Range grows with the square root of time, and the measurement confirms it closely. From 5 minutes to
15 the measured multiples were 1.76, 1.80 and 1.74 against a theoretical 1.732. From 15 minutes to
30 they were 1.41, 1.40 and 1.34 against 1.414.

**So you can convert a floor from one timeframe to another.** Multiply by the square root of the
time ratio. A 30-minute floor is about 1.41 times the 15-minute floor.

Use this to check a number, not to invent one.

---

## 3.6 What to do when the stop is too wide

At the correct size, a wide stop means a small position. That is the system working.

Sometimes the position comes out below what you can trade. Chapter 02 showed the case. On a $25,000
account at 0.33 percent, gold's July floor puts you at 8.2 ounces, which no futures contract sells.

**Then there is no trade.** Part 9.1 of the trader manual already states this rule. It is the same
rule and it needs no change here.

**What you must never do is shrink the stop to make the size work.** That inverts the whole method.
The stop came from the market. The size came from your account. Moving the stop to fix the size
means the market's number now depends on your account balance, which is not a thing the market
knows.

---

## 3.7 Three things to do with this chapter

1. **Re-measure the floor for your product every month.** Gold moved by more than half in four
   months, so a floor from a quarter ago is not a floor.
2. **Write the current floor at the top of your session log**, before the first trade. Chapter 10
   puts it in the routine.
3. **Carry the plus or minus 15 percent.** When the arithmetic is close, treat the floor as a range
   and take the wider end.

---

## What is established and what is not

**Measured, and re-runnable:** the noise floors in 3.2, the monthly gold series in 3.3, and the
square-root scaling in 3.5. All from the trader manual's C-053.

**Measured here:** the adverse-excursion figures in 3.4, from RM-001.

**Arithmetic:** the fixed-pip comparison and the two lot figures in 3.3, from RM-011. They combine
C-053's floors with a fixed money risk and nothing else.

**Not measured, and it matters:** **the right percentile for the stop.** The manual gives you a
floor and tells you the cost of going below it. It does not tell you the best distance above it.
That question needs a forward test that nobody has run.

**Not measured:** overnight. Every floor above is regular hours. The register records ES and NQ
bands at roughly half their regular-hours size overnight, while gold's bands barely move. It also
records a second claim that disagrees, and nobody settled the disagreement. Treat the overnight
floor as unsettled.

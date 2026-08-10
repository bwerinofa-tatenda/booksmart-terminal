# Chapter 4. The stop is a measurement

> *Far better an approximate answer to the right question, which is often vague, than an exact
> answer to the wrong question, which can always be made precise.*
>
> John W. Tukey, "The Future of Data Analysis", *The Annals of Mathematical Statistics* (1962)

A stop taken from habit doesn't spoil only the trade it sits on. Your size is R divided by your stop
distance, so a distance that came from preference rather than measurement puts the wrong size on
every trade you take until you measure again.

Chapter 1 (The words this manual uses) set out the chain of three numbers between a trade you like
and a trade you can take, and chapter 3 (One unit, every vehicle) fixed the unit each is stated in.
Each number fixes something and leaves the next one open:

1. **R, the money at risk on one trade.** Your account terms and the rule in chapter 6 (The size of
   one position) settle it. It says nothing about how far price has to travel against you before the
   idea is dead.
2. **The stop distance.** Your method places the stop where the trade is wrong, and that placement
   is the trader manual's question. Under it sits a noise floor that is a property of the product
   and the month, measured off the market rather than chosen, and how far above that floor to sit is
   left to you.
3. **The position size.** R divided by the distance, which chapter B1 (The vehicles you trade) turns
   into lots.

Two of the three are yours. The middle one is not, and this chapter owns it.

Section 4.1 defines the four words the argument needs, and section 4.4 is the part that costs money
to skip.

---

## 4.1 Four words this chapter needs

Chapter 1 defined the words the whole manual uses. These four belong to this chapter alone, and
they're defined here rather than there because you won't need them again.

**Noise.** Price movement that carries no information. A market going nowhere still moves, because
buyers and sellers keep meeting at slightly different prices. Noise is that movement. It isn't
small, it isn't random in any useful sense, and it doesn't care where you put your stop.

**A bar, and its range.** A bar is all the trading inside one slice of time, usually drawn as a
candle. Its **range** is the distance from the highest price in that slice to the lowest. A
30-minute bar's range is how far price travelled from top to bottom in that half hour.

**The median.** Line every measurement up from smallest to largest and take the one in the middle.
Half the measurements are below it and half are above. The median 30-minute range is the range a
half hour has about half the time.

**A percentile.** The same idea at any point in the line rather than the middle. The 90th percentile
is the value that nine measurements in ten fall below. When this manual says p90 it means the 90th
percentile, and when it says p95 it means the 95th.

Both appear because they answer different questions. The median tells you what's ordinary. The
percentiles tell you what's possible. A rule built only on the median is a rule that's wrong about
half the time, which section 4.4 makes concrete.

---

## 4.2 A stop is a statement about the market, not about your account

Picture the moment. You've got the level, you've got the direction, and you're working out where the
stop goes. There are two sentences you can say to yourself here, and they sound almost the same. The
first one is the mistake this chapter exists to prevent, and it's so common that most traders don't
recognise it as a mistake at all.

> **Wrong:** "I can afford to lose this much, so my stop goes there."
>
> **Right:** "Beyond this distance, price is no longer noise. My stop goes there. Now I work out
> what size that allows."

The first one lets your account balance decide where the market's noise ends, and your account
balance knows nothing about that. The second lets the market decide the distance and your account
decide the size. **They give different answers, and only the second one survives the market
changing.**

So a stop has a floor, and the floor is a property of the product and the month rather than of you.
Put the stop below that floor and you aren't taking a small risk. You're paying to find out which
way ordinary noise happened to go, and noise resolves against you about as often as it resolves for
you.

---

## 4.3 The floor is measured, and it carries a band

The research measured the median range of a 30-minute bar during regular trading hours, on all three
products this manual covers, over a matched window of about eight weeks. **Regular trading hours**
means the main session, when the exchange is busy, rather than the thin overnight one.

The actual distances live in chapter B1 (The vehicles you trade), in the units of each instrument.
They aren't in Part A, for the same reason nothing else in Part A carries a firm number: a distance
in points belongs to one product on one type of account, and Part A has to survive you changing
both. What Part A keeps is everything about the floor that stays true whatever you trade.

**Every measured floor is known to about plus or minus fifteen percent.** That band isn't a
disclaimer attached to the measurement; it's part of the measurement. The sample behind it is
roughly thirty trading days, and thirty trading days can't support a precise answer. An earlier
version of this work printed four significant figures and was wrong to.

So carry the band into your arithmetic. When a decision is close, treat the floor as the wider end
of its range rather than as its middle. The cost of doing that is a slightly smaller position. The
cost of skipping it is a stop inside the noise.

**Read the floor at the timeframe your trade lives on.** The trader manual states the general rule:
describe a phenomenon at the timeframe where it happens, and decide at the timeframe where the trade
happens. Trades of the kind this manual serves run from about half an hour to several hours, so the
30-minute measurement is yours. **A stop taken from a five-minute measurement is about two and a
half times too tight even for a 30-minute trade, and closer to five times too tight for one that
runs a couple of hours.** Section 4.5 shows where both multiples come from.

---

## 4.4 The floor is not a constant, and gold proves it

This is the part of the chapter that costs money if you skip it.

The research measured gold's median 30-minute range month by month across five consecutive months.
**Between its widest month and its narrowest, the floor moved by a factor of about two and a half.**
It didn't drift there. It fell steeply and then settled.

So a stop of a fixed distance is a different trade every month while looking like the same one. Take
a distance that suited the middle of that run and carry it through. In the widest month it was under
half of a typical bar, which is not a stop at all. In the narrowest month the same distance was more
than a whole typical bar, which is a wide stop. **The trader did nothing. The trade changed
underneath him.**

The consequence for your size is direct and it's large. Hold R fixed and size from the current floor
in each of those two months. The narrow month permits about two and a half times the position of the
wide one, for exactly the same money at risk.

**That's not the rule failing. That's the rule working.** The market moved and the size followed it.
A fixed distance would have held the size still while the market changed, which is the same thing as
changing your risk without deciding to.

The two index products are steadier than gold, and they're not constant either. Nobody measured a
monthly series for them as long as gold's, so this manual states the direction for the indices and
the size only for gold. Treat that as a gap rather than as reassurance, and re-measure your own
product rather than borrowing gold's factor.

---

## 4.5 Converting a floor between timeframes

Sometimes you'll have a floor for one timeframe and need it for another. There's an arithmetic
shortcut, and the measurement confirms it closely.

**Range grows with the square root of time.** Four times the time gives about twice the range, not
four times it. So to convert a floor from one timeframe to another, multiply by the square root of
the ratio between them. A 30-minute floor is about 1.41 times a 15-minute floor, because the square
root of two is about 1.414.

The measurement agrees, on all three products.

| step | theory | the S&P index | gold | the Nasdaq index |
|---|---|---|---|---|
| five minutes to fifteen | 1.73 | 1.76 | 1.80 | 1.74 |
| fifteen minutes to thirty | 1.41 | 1.41 | 1.40 | 1.34 |

The one figure that sits noticeably below theory is the Nasdaq index on the second step, and it's
one of the two products with the smaller samples. So treat it as sampling rather than as a property
of that market until somebody measures it again.

**Use this to check a number, never to invent one.** A converted floor is an estimate of a
measurement you didn't take. When the converted answer and a measured answer disagree, the measured
one wins.

This is also where the "two and a half times too tight" figure in section 4.3 comes from. Going from
a five-minute floor to a two-hour one is a ratio of twenty-four, and the square root of twenty-four
is about 4.9. Even converting only as far as thirty minutes, the multiple is about 2.45.

---

## 4.6 How far outside the floor, and the measured cost of going tighter

**The median is not a floor.** That needs saying plainly, because the word floor invites you to
think of it as a hard bottom. A stop at the median 30-minute range is exceeded by an ordinary bar
about half the time. That's what a median is.

So where above the floor should the stop go? At the median, at the 75th percentile, at the 90th?
**Nobody measured the best answer, and this manual won't invent one.** The choice multiplies
straight into your position size, so it matters, and it's a decision you make rather than a fact you
look up. What this manual hands you is the floor and the measured cost of going under it.

**The cost of going tighter was measured, and it lands on the trades you were going to win.**

On trades that reached their target, price first went against the trader by a median of about a
quarter to about 0.28 of the stop distance. **The p90 runs from 0.718 to 0.742 across the three
products and the p95 from 0.852 to 0.874.** Gold's worst winner reached 0.991, which is a trade that
came within a hundredth of its stop and then went on to win.

Those figures hold across all three products, and the samples are about 630 winning trades on gold,
170 on the S&P index and 180 on the Nasdaq index. They have a built-in ceiling of 1.0, because a
trade that touched its stop isn't a winner. The ceiling is arithmetic. The shape of the distribution
below it is the finding.

Now read the consequence. Tighten your stop to three quarters of your normal distance, and you sit
just above the p90. **About one winning trade in ten becomes a losing trade.** You don't lose a
little on those trades. You convert a full win into a full loss, and the swing is your payoff plus
one R on every one of them.

There's one thing that follows straight from this section and sits outside what the research
covers. Every excursion figure in this manual was measured against trades whose stop sat at the
measured 30-minute floor. **Nobody measured how the distribution changes when the stop is wider than
that.** The direction is probably in your favour, because a wider stop makes the same amount of
overshoot a smaller fraction of it. Probably is not measured, and chapter 5 (What the account
actually watches) repeats the warning where it costs the most.

**The practical rule is an order of operations rather than a formula.** Place the stop where the
trade is wrong. Then check that the measured floor fits inside it. If the stop has to go inside the
floor for the trade to make sense, **you don't have a trade.**

---

## 4.7 When the stop is too wide

At the correct size, a wide stop gives you a small position. That's the system working, and the
first thing to do about it is nothing.

Sometimes the arithmetic gives a position below the smallest one your broker or exchange will
accept. Chapter 3 (One unit, every vehicle) showed where that wall sits and chapter B1 puts it in
the units of each instrument. **Then there is no trade.** That rule is already in the trader manual
and it needs no change here.

**What you must never do is shrink the stop to make the size work.** Read section 4.2 again if the
reason isn't immediate. The stop came from the market. The size came from your account. Moving the
stop to fix the size makes the market's number depend on your account balance, and your account
balance is not an input to how far gold moves in half an hour.

**There is one honest alternative and it isn't a loophole.** Trade a smaller version of the same
instrument, where one exists. Chapter B1 lists them. That changes what one unit represents without
touching either the stop or R, which is the only lever in the chain that's genuinely yours to pull.

---

## 4.8 Three things to do with this chapter

These are steps rather than argument, so they're written as steps.

1. **Measure the floor for your product every month.** Gold moved by a factor of two and a half in
   five months. A floor from last quarter is not a floor.
2. **Write the current floor at the top of your session log, before the first trade.** Chapter 15
   (The desk protocol) puts it in the routine.
3. **Carry the plus or minus fifteen percent.** When the arithmetic is close, use the wider end.

---

## What is established and what is not

**Measured, and re-runnable:** the noise floors behind section 4.3, gold's monthly series in section
4.4, and the square-root multiples in section 4.5. All three come from the trader manual's own
measurement programme, on front-month data, and all three are recorded there with their samples and
their bands. **The floors and the multiples are measured over one matched window of about eight
weeks. The monthly series in section 4.4 is not**, because a series that shows drift has to run
across months rather than inside one window.

**Measured here, on this manual's own data:** the adverse-excursion figures in section 4.6. About
630 winning gold trades, 170 on the S&P index and 180 on the Nasdaq index. The short side reproduces
the long side closely, which is a control this manual takes seriously, because the sample period
fell heavily and a short-side result that agreed too well would have been suspicious.

**Arithmetic:** the fixed-distance comparison in section 4.4 and the size consequence beside it.
They combine the measured monthly floors with a fixed money risk and nothing else.

**Not measured, and it matters:** **the right percentile for the stop.** This manual gives you a
floor and the measured cost of going under it. The best distance above it needs a forward test
nobody has run, and section 4.6 says so rather than filling the gap with a number that would look
measured.

**Not measured, and it also matters:** **the overnight floor.** Every figure in this chapter is
regular trading hours. There is evidence that the two index products run at roughly half their
regular-hours range overnight while gold barely changes, and there is a second measurement that
disagrees with it. Nobody settled the disagreement. **If you hold a position overnight, or trade a
contract for difference that runs nearly around the clock, this chapter does not cover you.**

**Not measured for two of the three products:** the month-by-month series in section 4.4 exists for
gold only. The direction is stated for the indices and the size is not.

**What this chapter deliberately leaves out.** Every distance in the units of an actual instrument.
Those are in chapter B1 (The vehicles you trade), because a distance in points belongs to one
product and Part A must survive you changing products.

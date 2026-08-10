# Chapter 5. What the account actually watches

> *Prices often leap, not glide. That adds to the risk.*
>
> Benoit Mandelbrot and Richard L. Hudson, *The (Mis)Behavior of Markets* (2004)

Size a trade for what it closes at and you have sized it against the wrong number. Your firm reads
equity, on touch, at any instant, so what can end the account is the deepest point a position
reached while it was open, and your winners have one of those too.

Four things sit between a trade you plan and an account that is still open tomorrow, and they are
not equally visible.

1. **The stop distance.** Chapter 4 (The stop is a measurement) settles it off the market rather
   than by preference. It fixes what the trade closes at, and nothing about how deep the position
   got before it closed.
2. **The deepest point the position reached while it was open.** Chapter 1 (The words this manual
   uses) calls it the trough, and it is the number the firm's check reads. It is still only a
   distance in price.
3. **The two lines.** Chapter 2 (The two barriers) fixed them: one ends the day, one ends the
   account. They say what a day and an account may cost, and nothing about how much of either one
   position may claim.
4. **The share of that budget one position claims.** The only layer you set, and chapter 6 (The size
   of one position) builds the rule for it.

Three of the four are settled elsewhere. The second is not, and this chapter owns it.

Sections 5.1 to 5.4 are two halves of one picture, what the account measures and what the market
does to it, and section 5.5 folds both halves into a single number, stops of absorption, that
chapters 6, 7 and 8 run on.

---

## 5.1 Three phrases, and each one costs something different

Before any measurement, get precise about what is being measured. Three phrases do it, and each one
closes a different escape route you might otherwise assume you have. Learn all three. A trader who
has two of them is still exposed, and the missing one is usually the third.

**Equity, not balance.** Your balance counts only the trades you've closed. Your equity counts those
plus the profit and loss of everything you currently hold. The firm reads equity. So a loss on an
open position is already counted against you, before you've decided to accept it and before it
appears anywhere you'd naturally look.

**On touch, not on close.** The firm doesn't wait for you to close the position. It doesn't net your
open winner against your open loser at the end of the day, and it doesn't give you the session to
recover. The moment equity reaches the line, the account is over.

**At any instant, for any duration.** One tick is enough. There's no grace period and no minimum
time. An equity level you occupied for a fraction of a second is an equity level you occupied, and
the firm's system saw it.

Put the three together and you get one sentence.

**Your account is measured continuously, at its worst moment, including money you haven't lost yet.**

---

## 5.2 So the number that ends your account is the trough

Chapter 1 (The words this manual uses) defined the trough as the deepest point a position ever
reached against you while it was open. Here's why that word earns a place in a manual about risk.

> **Your stop controls what a trade closes at. Your firm measures what your equity touched.**

Those are two different numbers. They're never equal on a losing trade, and the gap between them
isn't a rounding error.

Price doesn't stop at your stop. Your stop is an instruction to leave, not a wall. Price reaches
your level, your order becomes live, and it fills at whatever price is available next. For the
moment between the two, your equity was lower than your stop said it would be. Then the bar the
trade resolved in keeps its own low, and an equity check inside that bar can read any price the bar
printed. You see the fill on your statement. The account can read the wick.

Slippage is a different measurement and the manual is careful about the difference. Slippage is the
gap between the price you asked for and the price you got. The trough is the deepest price the
market printed while you held the position. The trough is an upper bound on your slippage and it's
the correct number for the question this chapter asks, because the firm's equity check doesn't care
where you filled. Slippage itself cannot be measured from fills alone, and the trader manual records
that as permanent.

---

## 5.3 How far past the stop, measured

So how far past does price actually go? The research measured every losing trade's deepest point and
expressed it as a multiple of the stop distance. A value of 1.00 means price reached the stop
exactly and no further. A value of 1.20 means it travelled a fifth of the stop distance beyond it.

| the total draw, in stop distances | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| median | 1.065 | 1.086 | 1.077 |
| p90 | 1.381 | 1.345 | 1.297 |
| **p95** | **1.697** | 1.487 | 1.447 |
| worst observed | 2.274 | **4.052** | 1.803 |

**Sample:** 215 losing trades on the S&P index, 751 on gold, 219 on the Nasdaq index. Regular
trading hours, front-month data.

Read the sample line, and then read this one. Every trade in that measurement had its stop at the
measured 30-minute noise floor for its product, which is the distance chapter 4 (The stop is a
measurement) calls the floor. **Nobody measured how this distribution changes when the stop is
wider.** Chapter 4 tells you that the distance above the floor is your decision, so most readers
will trade a stop wider than the one measured here. The direction is probably in your favour,
because the same amount of overshoot is a smaller fraction of a wider stop. Probably is not
measured, and probably doesn't get to stand in for a figure.

Four readings, and the last two are the ones traders get wrong.

The median trade goes past its stop by less than a tenth. That's small, and it's the figure that
makes traders dismiss this whole chapter. Don't dismiss it. The median is not what closes an
account.

One losing trade in twenty goes half again as far as you planned. At the p95 the draw runs between
about 1.45 and 1.70 stop distances. If you sized so that a full loss just fits inside your budget,
one loser in twenty spends about half as much again as you allowed for.

**The worst tail belongs to the S&P index, not to gold.** Read the p95 row. The index is at 1.697
and gold is at 1.487. This surprises people, because gold has the reputation. In the range where a
sizing rule actually operates, the index overruns further and more often.

**The extreme belongs to gold, and it is in a different class.** Gold's worst observed trade
travelled just over four stop distances. No sizing rule derived from a median survives that. The
only thing that survives it is a position small enough in absolute terms that four stop distances is
still affordable, which is what chapter 6 is for.

**Gold owns the tail and the index owns the body. Those are two different dangers**, and a trader
who has only heard about one of them will be surprised by the other.

---

## 5.4 The account can close on a trade you won

This follows from section 5.1 and almost nobody acts on it.

A winning trade also has a trough. It went somewhere before it went to your target, and where it
went was against you. If the worst instant on the way to a win touched the line, the account closed
there. **Your statement will show the win. It will never show you how close you came.**

The same research measured it on the other side. On trades that reached their target, price first
went against the trader by a median of about a quarter to about 0.28 of the stop distance. The p90
is about 0.72 and the p95 is about 0.87. Gold's worst winner reached 0.991, a trade that came within
a hundredth of its stop and then went on to pay.

**So one winning trade in twenty spends time at nearly nine tenths of its full loss.** For the
purpose of the firm's equity check, that trade was almost a losing trade. It counted the whole way
down, and it counted at the instant it was deepest.

Every open position is drawing on your headroom for as long as it is open, whatever it eventually
does. You can't size on the assumption that only your losers cost you equity. Chapter 8 (Two positions at once) is where this stops being a
curiosity and starts being expensive.

---

## 5.5 Stops of absorption

Now the tool. It's one division, and it's the most useful idea in this manual.

Start with the question you can't answer. "Is this position too big?" has no answer, because it
depends on how good you are, and nobody has measured how good you are. So the question is unusable.

Now the question you can answer.

> **How far past its stop can this position travel before my budget for the day is gone?**

Be clear about what that budget is. It's the firm's daily loss limit, not a target of your own, and
section 5.1 already told you what happens when equity touches that line. **So a position that runs
out of absorption does not give you a bad day. It closes the account.** Read every percentage in
this chapter and in chapter 6 (The size of one position) that way.

That question has an answer, it needs no assumption about your skill, and the research above already
measured the distribution it has to be compared against.

The arithmetic. Suppose you have some amount of room left today, and you risk a fraction of that
room on one position.

- Risk **all** of what is left, and the position is finished at exactly one stop distance. It can
  absorb **1** stop.
- Risk **half** of what is left, and it takes two stop distances to use the room up. It absorbs
  **2**.
- Risk **a third**, and it absorbs **3**.

> **Stops of absorption is one divided by the fraction you risk.**

That's the whole definition. A fraction of 0.70 gives about 1.43 stops. A fraction of 0.40 gives
2.50.

The term is ours. You won't find it in industry material. It's named in chapter 1 (The words this
manual uses) and earned here.

---

## 5.6 Why the division is worth having

Because it puts your sizing rule and the market's behaviour into the same units, and until you do
that they cannot be compared at all.

Your rule produces a divisor. The market produces a distribution of draws. Both are in stop
distances, so you can lay one against the other and read off a real answer.

Take the table in section 5.3 and ask it a question. A position that absorbs 2.50 stops is exceeded
by almost nothing: no losing trade in 215 on the S&P index, none in 219 on the Nasdaq index, and
three in 751 on gold. A position that absorbs 1.43 stops is exceeded by about one losing trade in
eleven on the S&P index, about one in fourteen on gold and about one in eighteen on the Nasdaq
index. **Those are two different rules.** On gold, where both levels can be compared because both
are above zero, the gap is a factor of about eighteen. On the two index products the tighter rule
takes you from nothing observed at all to one loser in eleven and one in eighteen, which has no
ratio and is the larger change of the two.

That comparison is the entire method of this manual. Chapter 6 sets the fractions, chapter 7 (The
size of one day) shows what a sequence of them costs, and chapter 8 shows what happens when two
positions share the same room. All three are the same division applied to different situations.

Three properties are worth noticing.

**A divisor is not a linear dial.** Moving from 2.50 stops to 1.43 is a change of about forty
percent in the number. On gold it changes how often the account closes by a factor of about
eighteen, and on the two index products it moves you from nothing observed to between one loser in
eleven and one in eighteen. The reason is that you have moved out of the empty tail of the
distribution and into its body. Small changes to a fraction are not small changes to a risk.

**The absorption belongs to your total open exposure, not to any one position.** Two positions each
risking a fifth of the room absorb 2.50 stops between them, exactly as one position risking two
fifths does. Chapter 8 (Two positions at once) spends a whole chapter on the consequence.

That is arithmetic and it is not the rule. **Do not read it as permission to open a second
position.** The rule in chapter 6 shares your remaining room rather than your absorption, so under
the rule two open positions give you about 1.39 stops between them, not 2.50. Chapter 8 prices the
difference. What the arithmetic gives you is what a different rule would have done, so that you can
see which one you're following.

**Absorption is a survival measure.** A rule can have excellent absorption and lose steadily, so the
division says nothing about whether you make money. Chapter 6 needs a second kind of evidence for
the other half of the question, and it is much weaker evidence, and chapter 6 says so.

---

## 5.7 What this chapter does not settle

The table tells you what each level costs against a measured distribution. It contains no threshold,
and that's deliberate: **what absorption is enough is a judgement, and a threshold printed here
would be a judgement wearing a measurement's clothes.**

The stop in the measurement is the measured noise floor. Section 5.3 says so. How the distribution
scales to a wider stop is not measured, and most readers will trade a wider one.

The measurements are regular trading hours and they are exchange futures. Overnight is not measured,
and there is reason to think it is worse. Chapter 3 (One unit, every vehicle) argues why a
measurement in stop distances carries over to a contract for difference, and it also names four ways
that argument is optimistic. Every one of them makes the figures in section 5.3 flattering.

The samples are what they are: about 750 losing trades on gold and about 215 on each index. A
one-in-a-thousand event is outside what these can resolve, and gold's worst observation at just over
four stop distances is a single trade rather than a distribution.

---

## What this looks like when you've got it

You think in equity rather than balance, and you can't remember when the switch happened.

You can say what an open position is costing you against the line right now, without closing it and
without doing any arithmetic.

You size for the worst instant of a trade rather than for its stop, and you do it on the winners
too.

And when someone asks you whether a position is too big, you hand them back the question that has an
answer.

---

## What is established and what is not

**Convention, and how the account is documented to operate:** the equity trigger, the on-touch rule
and the any-instant rule in section 5.1. Published summaries of the plan this manual is built
around agree, and the trigger is confirmed for this account by the trader who holds it. Chapter 2 (The two
barriers) asks you to verify it on your own dashboard, and that instruction stands.

**Measured here, on this manual's own data:** the total draw figures in section 5.3 and the winners'
figures in section 5.4. Both are re-runnable from a recorded query, and the input files are kept
with the findings so they survive the contract expiring. The short side reproduces the long side
closely, which matters because the sample period fell heavily and a short-side result that agreed
too well would have been suspicious.

**Mechanism:** that a stop is an instruction rather than a wall, and that the trough is therefore at
least as deep as the stop on any losing trade. That follows from how orders work and needs no data.

**Arithmetic:** the definition in section 5.5. One divided by a fraction, and nothing else.

**A term of our own:** stops of absorption. Not industry vocabulary.

**Not measured, and it matters:** the overnight draw, the contract-for-difference spread, how the
draw distribution scales to a stop wider than the noise floor, and what level of absorption is
enough. The first two are named gaps in the research. The third is a judgement this manual declines
to disguise as a finding.

**What this chapter deliberately leaves out.** Any fraction, any size and any money. Section 5.5
uses one half and one third as illustrations of the arithmetic, and neither is a recommendation.

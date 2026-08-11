# Chapter 3. One unit, every vehicle

> *Remember, always, that everything you know, and everything everyone knows, is only a model.*
>
> Donella H. Meadows, *Thinking in Systems* (2008)

You are going to size real trades with figures measured on an instrument you are not holding.
Unless the terms of that transfer are stated, you cannot tell how much of it is sound or what it
leaves out.

You will hold gold, the S&P index and the Nasdaq index in two wrappers, a contract for difference
and an exchange futures contract, under different names in each; chapter B1 (The vehicles you
trade) lists them. Move between them and the quantities you would naturally reach for change
underneath you: what a point of price is worth, and the smallest quantity your broker will accept.
A rule resting on either would have to be restated for every product, every wrapper and every
account you ever trade.

Chapter 1 (The words this manual uses) defined the vocabulary and chapter 2 (The two barriers)
ranked your firm's two lines, and neither asked which market or which wrapper you hold. Two things
make that possible. One is a choice about the unit Part A is written in, made once and costing
nothing. The other is a claim about the evidence: it comes from the exchange's futures market,
inside its own trading hours, which is not where you will be trading. The first is settled by
making it; the second is an argument rather than a measurement, and an argument has a price.

Fixing that unit, making that argument and paying its price is what this chapter owns.

Sections 3.3 and 3.4 are where the manual says what it does not know, and section 3.5 ends on a
rule with no exceptions. Section 3.1 begins with the unit.

---

## 3.1 R is the unit, and it is the only one the rules use

Almost nothing you can write down about a trade survives a move to a different account. Take the
same trade in three places: gold on a contract for difference at your broker, gold futures on an
exchange, and the same gold again next year on a bigger account. The same stop distance in dollars
per ounce costs you a different amount of money in each of the three, and the size that distance
implies is a fraction of a lot here and one whole contract there.

One thing does survive. *R is the money you lose if a position reaches its stop.* Chapter 1 (The
words this manual uses) defined it, and here is why the whole manual is built on it.

R is not a number of points and it is not a number of lots. Those two change when the market
changes, when the product changes and when the wrapper changes. R does not. It is an amount of
money, decided by your account terms, and every rule in Part A is written in it or in fractions of a
limit.

Three units, and each has exactly one job.

| unit | what it measures | where you meet it |
|---|---|---|
| **the point** | price | the stop distance, the target, the noise floor |
| **the lot** | size | your order ticket, and nowhere else |
| **R** | risk | every rule in this manual |

Keep them separate and the arithmetic stays easy. Mix them and sooner or later you'll size a
position by habit: this many lots, because this many lots is what you always trade. That is how a
size crosses from one account onto another where it means something different.

This is why Part A never names a lot size. A rule stated in lots is a rule about one broker's
paperwork. A rule stated in R is a rule about your account. Chapter B1 converts between the two,
once per vehicle, and it is the only place in the manual that does.

---

## 3.2 Why a measurement made on futures applies to a contract for difference

This is the load-bearing argument of the chapter, and several later chapters depend on it. It is
*reasoned rather than measured*, so it carries no number.

The problem is easy to state. Every measurement in this manual was made on exchange futures data.
You will begin on contracts for difference. So the honest question is whether those measurements
have anything to say about the instrument you will actually hold.

The answer turns on how the measurements are expressed.

Look at the form of the claims this manual makes. They do not say that price moves a certain number
of dollars. They say that price travels a certain fraction of the stop distance. The trough of a
losing trade reached so many stops. A position absorbs so many stop distances before the day is
gone.

Those quantities have no units. A stop divided by a stop is a pure number. It carries no
dollars, no points, no ounces and no index units. So the question of whether one lot means the same
amount of the underlying in both wrappers, which is a real question and chapter B1 answers it, never
arises here. It cancels.

Here is the part of the argument that does the work. What is left once the units cancel is a claim
about the shape of price movement, and shape is a property of the market rather than of the
paperwork wrapped around it. A contract for difference on gold and a gold futures contract are two
ways of holding a position in the same metal, quoted off the same underlying market, moving on the
same news at the same moment. There is no mechanism by which the market would overshoot a stop by a
different fraction because of the wrapper you happen to be holding.

So the transfer is sound in principle. In practice it leaks in four places, and all four leak the
same way.

---

## 3.3 The four things that do not transfer

Every one of these is *not measured, and it matters*. Each makes the figures in this manual
optimistic rather than pessimistic, and none of them can be fixed by arithmetic.

One. The spread. A contract for difference is quoted with a bid and an ask, and the gap between
them is usually wider than the exchange's. Your stop fills at the wrong side of that gap. So the
same market movement produces a slightly deeper trough on your account than it did in the
measurement. Nobody measured how much deeper.

Two. Trading hours. Every measurement in this manual comes from regular trading hours on the
exchange. Contracts for difference trade very nearly around the clock. **So you can hold a position
through hours that no measurement in this manual has ever seen**, in the middle of your own night,
in conditions where the market is thinner and moves further on less. Chapter 14 (Operational risk)
treats the overnight case separately for that reason.

Three. It is your broker's price, not the exchange's. A contract for difference is an agreement
between you and your broker at a price your broker publishes. Two brokers can print different highs
and lows for the same minute of the same market. The exchange price is a single public record; your
broker's is not.

Four. Financing. Hold a position past the daily rollover and your broker charges you for it.
That debits your equity with no price movement at all. Chapter 2 (The two barriers) explained why
any debit to equity is serious on this kind of account: equity is the number the firm watches. If
your account is swap-free this one does not apply to you, and you should check rather than assume.

### Do not guess how big these are

It would be comfortable to say that these four are small, or that the gap between the wrapper and
the exchange contract is smaller than the gap between one market and another. Nobody measured either
one, so nobody can tell you that, and this manual will not: a sentence like that is a guess wearing
a number.

What you can have is the direction, and the direction is certain. **All four push the same way.
Every figure in this manual is slightly optimistic for a contract for difference, and nobody knows
by how much.** Read the measurements as the best case rather than as the expected case.

---

## 3.4 Cost, and why this account treats it differently

The trader manual rules trading costs at zero for the purpose of calculation. That is a ruling,
not a measurement, and it exists because no record of actual fills survives anywhere in this
project. Nobody can measure slippage here looking backwards, and nobody ever will be able to.

This manual carries the ruling forward and attaches a caution to it.

The trader manual can treat a cost as a rounding error, because it is asking whether a trade was a
good idea. **Here a cost does not get to be a rounding error, because it debits the exact number
that closes your account.** Chapter 2 established that the firm reads equity. The spread, the
commission and the financing all come out of equity, and they come out of it whether the trade wins
or loses.

What to do about it is deliberately not a calculation. Read your own contract specification, find
the three costs, and treat every figure in the sizing chapters as slightly optimistic. Don't attempt
to model them. A model built on an unmeasured input produces a number that looks like knowledge and
is not, and this manual has a rule against exactly that.

This is the largest declared gap in the measured half of this manual, and it is second overall.
The largest gap of all is that nobody measured your win rate or your payoff, which chapter 1 states
and chapter 6 (The size of one position) builds a whole table around. Costs come second because they
push every measured figure the same way and by an unknown amount. Both are named here, named again
in chapter 6, and both will still be gaps when you start trading.

---

## 3.5 The smallest size you can trade, and the rule about it

Your broker will not let you trade any size you like. There is a smallest increment, and below it
there is nothing.

The arithmetic can ask for a size below that increment. The level is clean, the stop is where it
belongs, and the size that follows from them is smaller than anything your platform will accept.

The rule is one sentence and it has no exceptions.

> **If the correct size is smaller than the smallest size you can trade, there is no trade.**

Not a rounded-up trade. Not a slightly larger one just this once. No trade.

**Rounding always goes down.** When the correct size falls between two tradeable increments, you
take the smaller one. Rounding up is taking a size the rule did not authorise, and doing it
repeatedly is how a rule quietly stops being a rule.

This constraint binds very differently in the two wrappers, and that is why you start where you
start. On a contract for difference the increments are fine enough that the rule almost never bites.
On futures the smallest unit available is a whole contract, and on a small account one contract can
be several times your entire R. Chapter B1 does that arithmetic for each vehicle and shows you where
the wall stands.

So the order you meet the two wrappers in is not arbitrary and it is not a preference. Contracts for
difference come first because they let a small account trade the correct size at all. Futures come
later, when the account is large enough that the smallest available contract is a fraction of R
rather than a multiple of it. That crossing point is arithmetic. It depends on how wide the
market's stops currently are, and chapter B1 computes it rather than asserting it.

---

## 3.6 What this chapter buys you

Three things you can do from here.

You learn each rule once. Every rule in Part A is stated in R and in fractions of a limit, so
none of them changes when you change product or wrapper. Only the conversion changes, and the
conversion lives in one chapter.

The research carries. Everything measured on gold, the S&P index and the Nasdaq index futures
says something about the same three markets in a contract for difference, because the measurements
are ratios and ratios have no units. Section 3.3 bounds how far you may trust that.

You know what you are not being told. The four gaps in section 3.3 and the cost gap in section
3.4 are the honest edges of this manual. A manual that did not name them would be more comfortable
to read and worth less.

---

## What is established and what is not

*Convention:* the three units in section 3.1 and their separation. This is ordinary trading
practice and the table only writes it down.

*Reasoned, and carrying no number:* section 3.2, the argument that a measurement expressed as a
fraction of the stop transfers between wrappers. The argument rests on the measurements being
dimensionless, which is checkable, and on the wrappers tracking the same underlying market, which is
a specification. **It is still an argument, and section 3.3 is the list of ways it fails.**

*A ruling rather than a measurement:* cost at zero. It belongs to the trader manual and this
chapter carries it forward with a caution rather than a repeat.

*Not measured, and it matters:* all four items in section 3.3, and every component of cost in
section 3.4. These are the largest declared gaps in this manual. No figure anywhere in it
includes the spread, the financing, the broker's own pricing, or any hour outside the exchange's
regular session. The direction is certain and the size is unknown.

*Deliberately moved out of this chapter.* Every contract specification, every lot conversion and
every figure in money lives in chapter B1 (The vehicles you trade).

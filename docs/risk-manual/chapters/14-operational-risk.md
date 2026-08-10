# Chapter 14. Operational risk

> *The odd term* normal accident *is meant to signal that, given the system characteristics,
> multiple and unexpected interactions of failures are inevitable.*
>
> Charles Perrow, *Normal Accidents: Living with High-Risk Technologies* (1984)

Every chapter so far assumes you were wrong about the market. The losses here arrive while you were
right, or while you did nothing at all, and they land on the same equity that breaches.

You arrive holding a rule for a position, a rule for a day, and chapter 13 (Emotional risk) on the
gap between computing a rule and following it. Underneath all of it runs a stack, and each layer
fixes something and leaves the next one open:

1. Your method fixes the geometry, an entry and a stop that chapter 4 (The stop is a measurement)
   makes a measured distance. It fixes nothing about when the trade ends.
2. Chapters 6 and 7 turn that geometry into money against the budget a day owns. The arithmetic
   holds for a position that spends the budget it was sized against.
3. Chapter 13 asks whether you follow the rule. A rule followed exactly is still only an
   instruction.
4. Below the instruction is the machinery, and what it does to you is operational risk: a clock
   that ends the trading day, overnight hours nobody measured, a fill that need not be the price
   you named, a stop that may exist only on your screen, costs charged to the same equity, and, on
   futures, a contract with a last trading day.

This chapter owns the fourth layer, and where the risk it names is unmeasured, avoidance is the only
response available.

Section 14.1 is the sharpest edge in the chapter, and section 14.7 is the checklist.

---

## 14.1 The reset, and the hole around it

You're in a position that hasn't resolved, and the reset is coming. The chart doesn't mark it, and
most platforms won't warn you. The trade simply carries on into the next trading day, and that's a
much larger event than it looks.

Chapter 2 (The two barriers) established that your daily limit is measured from your equity at the
start of the trading day and released when the next one begins. **The reset is a moment, and a
position held across it belongs to two days.**

This is the sharpest edge in the chapter. A position open at the reset was sized against yesterday's
daily limit and reserved against yesterday's headroom. The moment the clock turns, it's still open
and the budget it was sized against no longer exists.

What it gets instead is a fresh daily limit that it has already partly consumed, and this is the part
that surprises people. Chapter 2 says today's limit is measured from the higher of your opening
balance and your opening equity. A position carrying a floating loss puts your equity below your
balance, so the limit is measured from the balance, and the floating loss is charged against today
the moment today begins. **The position doesn't arrive with a clean budget. It arrives having spent
part of one.**

That sounds harmless. It isn't. Chapter 7 (The size of one day) showed that three stopped-out losses
can't breach a daily limit, and the whole argument depends on each position being sized against the
budget it will actually spend. A position that crosses the reset breaks that correspondence. It can
spend a full stop of yesterday's budget and then a further amount of today's, so a single trade meets
two daily limits and is sized correctly for neither.

**Don't hold a position across the reset. If the reset will arrive before the trade resolves, there
is no trade.**

Two practical difficulties come with that rule, and both are yours to settle.

The first is knowing when the reset happens in your own local time. It's set by the firm's platform
clock rather than by your clock or by the exchange.

The second is that the hour can move twice a year. Chapter 2 explained the mechanism, and the rule is
that the hour moves whenever the gap between your region's clock and the platform's changes.

The two cases behave differently, and one of them is yours. If the platform holds a fixed offset from
universal time, your local reset hour moves when **your own** clocks change, and it never moves at all
if your region doesn't observe daylight saving. If instead the platform follows the market's region,
your local reset hour moves on **that region's** dates, whether or not your own clocks move.

So a trader in a region with no daylight saving isn't safe from this. He's exposed to exactly one of
the two cases, and it's the case where the hour moves twice a year for reasons that never appear on
his own calendar. Find out which case you're in, write the answer down, and check it after every
clock change in either region.

---

## 14.2 Overnight, which nobody measured

Now let the same position run past the close instead. The bell doesn't close your position, and it
doesn't close the account's interest in you.

**Every measurement in this manual is entered in regular trading hours.** Chapter 5 (What the account
actually watches) has the draw distributions, chapter 4 the noise floors, chapter 10 the win rates:
every one of them opens its trade between the morning bell and the close.

Entered, and not necessarily resolved. The study gives a trade three hours to reach a barrier and
doesn't stop counting at the close, so a trade opened late in the session can resolve after it. The
slowest trades are the deep-tail ones, which is exactly the part of chapter 5's data that matters
most here, so the tail isn't purely daytime and nobody has measured what share of it isn't.

So the manual has nothing at all to say about how far a position travels overnight, and chapter 3
(One unit, every vehicle) warned that the two vehicle types differ here. A contract for difference
trades very nearly around the clock. A futures contract has its own break. Both let you hold a
position through hours no measurement in this manual has ever seen.

What is known without measurement is the direction. Thinner markets move further on less, so every
figure in chapter 5 is an understatement for an overnight position, by an amount nobody has computed.

And the account is watching the whole time. The firm reads equity on touch at any instant, and it
doesn't stop at the close. **A position that survives the night on your platform's closing price may
have breached at three in the morning.**

The rule is the same shape as the reset rule. **If the position will still be open overnight, there
is no trade.** A weekend is the same case with a longer gap, and the gap is where the next section
starts.

---

## 14.3 A stop is an instruction, not a promise

You come back to the platform and the trade is closed at a price you never chose. Your level is still
drawn on the chart, at a price the market went straight past.

**Your stop names a price at which you want to trade. It doesn't guarantee that price.** When the
market reopens away from where it closed, or moves through your level faster than it can be filled,
your order is filled at whatever exists. The distance between the two isn't part of your risk
calculation and it's entirely part of your loss.

Chapter 5 already prices part of this, and it matters which part.
The trough distributions measure how far past the stop price a losing trade actually went, inside a
session, on real bars. So ordinary intrasession overrun is measured, and it's already in the sizing;
chapter 6 (The size of one position) chose the absorption levels with those overruns in view.

What isn't in it is the gap. Gold's worst losing trade ran over four stop distances, and that's the
size of thing a price jump across a session boundary produces. Nobody checked whether that particular
trade was one. The committed data carries the ratio and not the clock, so the attribution is a
plausible mechanism and not a finding. A rule derived from a median can't survive a tail of that size
whatever produced it, and chapter 6 says so plainly. Only a small enough absolute size can.

So the practical answer is the same rule again. Avoid holding across the boundaries where gaps are
produced. **The sizing rule can't protect you from a gap, and it was never designed to.**

---

## 14.4 What you control, and what you only think you control

Your connection drops with a position open. Somewhere else entirely, the position is still there and
the market is still moving.

**A stop that exists as an order at the broker is a different thing from a stop that exists on your
screen or in your head.** The first one works when your connection doesn't. The other two are
intentions.

| where the stop lives | what happens if your connection fails |
|---|---|
| a resting order at the broker | it executes |
| a line drawn on your chart | nothing |
| your intention to close at that price | nothing |

**Place the stop as a resting order when the order arrives, not afterwards.** It's the cheapest
operational control that exists and it's the one most often skipped, because the market usually gives
you time to do it later and occasionally doesn't.

One thing this doesn't fix. A resting stop still fills at whatever price exists, which is section
14.3 again. A resting order removes the risk that nobody was watching. It doesn't remove the gap.

And one thing is genuinely outside your control. Your platform can be unavailable, and the firm's
clock keeps reading your equity while it is. **Nothing in this manual mitigates that.** It's named
here so that you don't discover it during one.

---

## 14.5 Cost, the gap that cannot be closed

You reconcile the week and the equity is lower than the trades account for.

The trader manual treats trading cost as zero for the purpose of calculation. On a funded account
that treatment needs care, and chapter 3 says why.

Three costs, and they behave differently.

**The spread and the commission** are paid on entry and exit, and they scale with your size. They make
every measured figure in this manual slightly optimistic, because every measurement is gross.

**Financing** applies to a contract for difference held across a session boundary. It's charged for
holding rather than for trading, so it's the one cost that grows while you do nothing.

**Slippage** is section 14.3 by another name.

All three fall on the same equity the firm reads. They aren't a separate account and they aren't
netted at the end of the month. **A financing charge can move you closer to the floor on a day you
didn't trade**, and a trader who reconciles his position on trades alone won't see where it went.

So the operational instruction is to **reconcile equity rather than results**. At the end of a
session, compare your closing equity against your opening equity and account for the difference. If
the trades don't explain all of it, something else did, and you want to know what before it happens
again.

---

## 14.6 The contract has an end date

Once the account is large enough that you're trading futures, the level you're working has been good
for as long as you've been watching it. What you may not know is the date the contract you're holding
stops existing.

**This section applies to you only once you trade futures**, which chapter 3 (One unit, every
vehicle) says happens when the account grows large enough for the futures contract to be the smaller
unit. A contract for difference has no expiry and this section isn't about it.

**A futures contract stops existing.** It has a last trading day, and the liquid market moves to the
next contract some days before that. Three things follow, and all of them land on the same equity
that breaches.

Liquidity leaves before the contract does. In the days around the changeover, the contract you're
holding is thinner than the one everybody else has moved to. Chapter 4 (The stop is a measurement)
established that the noise floor is a measured property of a market, so a thinner market is one whose
floor you measured on different conditions from the ones you're now trading.

The platform can repoint the symbol under you. Many platforms show a continuous chart while the
underlying contract changes. **The price series jumps at that point, and the jump isn't a market
move.** A stop placed against a level from before the changeover may be at a level that no longer
means what you thought.

And holding into the last trading day is its own hazard, because what happens then is set by your
broker's terms rather than by your intention.

**Know your contract's last trading day before you open a position that could run into it**, and treat
the changeover week the way section 14.2 tells you to treat the night: avoid it rather than model it.

Nothing in this manual measures any of the three. Every measurement here uses front-month data, which
means it was taken from whichever contract was liquid at the time and never from a contract in its
final days. **So the changeover is a named gap and not a priced one.**

---

## 14.7 The operational checklist

These are steps rather than argument, so they're written as steps.

1. **Write your platform's reset time in your own local time.** Check it after every clock change.
2. **Before each trade, ask whether the reset arrives first.** If it does, take no trade.
3. **Place the stop as a resting order at the broker, with the entry.**
4. **Close every position before the reset and before the weekend.**
5. **On futures, know the last trading day before you open.** Avoid the changeover week.
6. **At the end of the session, reconcile closing equity against opening equity.**
7. **Name every movement that wasn't a trade.** Financing, commission, corrections.

---

## What is established and what is not

**Arithmetic:** the reset argument in section 14.1. A position sized against one day's budget and
resolved inside another spends two budgets, and chapter 7's guarantee is stated only over positions
that spend the budget they were sized against. The arithmetic runs on the daily-limit baseline
chapter 2 assumes, which is the higher of the day's opening balance and its opening equity. **If your
firm measures the limit from equity alone, a floating loss at the reset isn't charged to today and
the section is too harsh rather than too kind.** Chapter B2 is where you check which one you have.

**Measured:** the overrun figures referred to in section 14.3, which come from chapter 5 and are data
on about 215 losing trades on the S&P index, 751 on gold and 219 on the Nasdaq index, all **entered**
in regular hours.

**A ruling rather than a measurement:** the treatment of cost as zero in the underlying measurements.
It's inherited from the trader manual, and section 14.5 states its consequence rather than changing
it.

**Reasoned, carrying no numbers:** the order-versus-intention argument in section 14.4, the
reconcile-equity argument in section 14.5, and the whole of section 14.6. Judge all three as
arguments.

**Reasoned, and it is a mechanism rather than a finding:** the attribution of gold's worst losing
trade to a gap, in section 14.3.

**Not measured, and it matters:** overnight and weekend excursion. **This is the largest hole in the
manual's measurement coverage.** Every distribution in Part A is entered in regular hours, the
direction of the error is known and its size isn't, and the rules in sections 14.1 to 14.3 exist
because avoidance is the only response available to an unmeasured risk.

**Not measured, and it matters:** what the contract changeover does to any of the quantities in this
manual. Section 14.6 names three hazards and prices none of them, and every measurement here uses
front-month data, so no figure in Part A was ever taken from a contract in its final days.

**Not measured, and it matters:** your actual trading costs. They differ by vehicle, by broker and by
size, and no figure in this project describes them. Chapter B1 is where they become real numbers.

**Not measured:** how often a platform is unavailable, and what it costs when one is. Section 14.4
names the risk and prices nothing.

**What this chapter deliberately leaves out.** Every money amount, every lot size and every firm
constant, including the reset hour itself. **The hour is a firm constant and it's also the one firm
constant you can't postpone**, which is why section 14.1 tells you to find it and write it down
rather than printing it.

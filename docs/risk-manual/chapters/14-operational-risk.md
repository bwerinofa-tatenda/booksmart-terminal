# Chapter 14. Operational risk

> *I have in mind certain hazards of speculation that from time to time remind a man that no profit
> should be counted safe until it is deposited in your bank to your credit.*
>
> Edwin Lefevre, *Reminiscences of a Stock Operator* (1923)

Until this chapter, a loss in this manual has been the price of being wrong about the market. The
ones here arrive while you were right, or while you were doing nothing at all, and the equity that
ends an account does not tell them apart.

Chapter 13 (Emotional risk) took up the question of whether the rules get used at all. What it did
not touch is what the rules themselves assume. Every one of them, from the stop distance up to the
ramp, was built for a trade of one shape: opened and closed inside a single session of a single
trading day, filled at the price its order named, on a contract nowhere near its last day, and
costing nothing. No chapter said that out loud, because none of them had to. It is the condition the
work was done under rather than a claim the work made, and a real trade stays inside it only for as
long as nothing carries it out. What carries it out is not a view you got wrong. It is the machinery
a trade runs on: clocks, calendars, the terms your broker trades under, the connection between you
and your order.

Operational risk is what that machinery does to the numbers you already trust, and this chapter owns
it. Where the ground outside one of these conditions has never been measured, the only instruction it
can honestly give is to keep the trade on the inside.

Section 14.7 is the checklist all of it reduces to. Section 14.1 begins with the condition that runs
out every day.

---

## 14.1 The reset, and the hole around it

A position that has not resolved when the reset arrives simply carries on into the next trading day,
and that is a much larger event than it looks. The chart does not mark the reset, and you should not
assume your platform will warn you, so you can be holding such a position without knowing the reset
is coming.

Chapter 2 (The two barriers) established that your daily limit is measured from your equity at the
start of the trading day and released when the next one begins. The reset is a moment, and a
position held across it belongs to two days.

This is the sharpest edge in the chapter. A position open at the reset was sized against yesterday's
daily limit and reserved against yesterday's headroom. The moment the clock turns, it is still open
and the budget it was sized against no longer exists.

What it gets instead is a fresh daily limit that it has already partly consumed, and this is the part
that surprises people. Chapter 2 says today's limit is measured from the higher of your opening
balance and your opening equity. A position carrying a floating loss puts your equity below your
balance, so the limit is measured from the balance, and the floating loss is charged against today
the moment today begins. The position does not arrive with a clean budget. It arrives having spent
part of one.

That sounds harmless. It is not. Chapter 7 (The size of one day) showed that three stopped-out losses
cannot breach a daily limit, and the whole argument depends on each position being sized against the
budget it will actually spend. A position that crosses the reset breaks that correspondence. It can
spend a full stop of yesterday's budget and then a further amount of today's, so a single trade meets
two daily limits and is sized correctly for neither.

**Don't hold a position across the reset. If the reset will arrive before the trade resolves, there
is no trade.**

Two practical difficulties come with that rule, and both are yours to settle.

The first is knowing when the reset happens in your own local time. It is set by the firm's platform
clock rather than by your clock or by the exchange.

The second is that the hour can move twice a year. Chapter 2 explained the mechanism, and the rule is
that the hour moves whenever the gap between your region's clock and the platform's changes.

The two cases behave differently, and one of them is yours. If the platform holds a fixed offset from
universal time, your local reset hour moves when your own clocks change, and it never moves at all
if your region does not observe daylight saving. If instead the platform follows the market's region,
your local reset hour moves on that region's dates, whether or not your own clocks move.

So living in a region with no daylight saving does not make you safe from this. You are exposed to
exactly one of the two cases, and it is the case where the hour moves twice a year for reasons that
never appear on your own calendar. Find out which case you're in, write the answer down, and check it
after every clock change in either region.

---

## 14.2 Overnight, which nobody measured

Now let the same position run past the close instead. The bell does not close your position, and it
does not close the account's interest in you.

Every measurement in this manual is entered in regular trading hours. Chapter 5 (What the account
actually watches) has the draw distributions, chapter 4 the noise floors, chapter 10 the win rates:
every one of them opens its trade between the morning bell and the close.

Entered, and not necessarily resolved. The study gives a trade three hours to reach a barrier, which
chapter 10 states among its conditions, and it does not stop counting at the close, so a trade
opened late in the session can resolve after it. The
slowest trades are the deep-tail ones, which is exactly the part of chapter 5's data that matters
most here, so the tail is not purely daytime and nobody has measured what share of it is not.

So the manual has nothing at all to say about how far a position travels overnight, and chapter 3
(One unit, every vehicle) warned that the two vehicle types differ here. A contract for difference
trades very nearly around the clock. A futures contract has its own break. Both let you hold a
position through hours no measurement in this manual has ever seen.

What is known without measurement is the direction. Thinner markets move further on less, so every
figure in chapter 5 is an understatement for an overnight position, by an amount nobody has computed.

And the account is watching the whole time. The firm reads equity on touch at any instant, and it
does not stop at the close. **A position that survives the night on your platform's closing price may
have breached at three in the morning.**

The rule is the same shape as the reset rule. **If the position will still be open overnight, there
is no trade.** A weekend is the same case with a longer gap, and the gap is where the next section
starts.

---

## 14.3 A stop is an instruction, not a promise

**Your stop names a price at which you want to trade. It does not guarantee that price.** When the
market reopens away from where it closed, or moves through your level faster than it can be filled,
your order is filled at whatever exists. The distance between the two is not part of your risk
calculation and it is entirely part of your loss. So you can come back to the platform and find the
trade closed at a price you never chose, with your level still drawn on the chart at a price the
market went straight past.

Chapter 5 already prices part of this, and it matters which part.
The trough distributions measure how far past the stop price a losing trade actually went, inside a
session, on real bars. So ordinary intrasession overrun is measured, and it is already in the sizing;
chapter 6 (The size of one position) chose the absorption levels with those overruns in view.

What is not in it is the gap. Gold's worst losing trade ran over four stop distances, and that is the
size of thing a price jump across a session boundary produces. Nobody checked whether that particular
trade was one. The committed data carries the ratio and not the clock, so the attribution is a
plausible mechanism and not a finding. A rule derived from a median cannot survive a tail of that size
whatever produced it, and chapter 6 says so plainly. Only a small enough absolute size can.

So the practical answer is the same rule again. Avoid holding across the boundaries where gaps are
produced. **The sizing rule cannot protect you from a gap, and it was never designed to.**

---

## 14.4 What you control, and what you only think you control

A stop that exists as an order at the broker is a different thing from a stop that exists on your
screen or in your head. The first one works when your connection does not. The other two are
intentions.

Your connection can drop with a position open. Somewhere else entirely, the position is still there
and the market is still moving.

| where the stop lives | what happens if your connection fails |
|---|---|
| a resting order at the broker | it executes |
| a line drawn on your chart | nothing |
| your intention to close at that price | nothing |

**Place the stop as a resting order when the order arrives, not afterwards.** It is the cheapest
operational control that exists and it is the one most often skipped, because the market usually gives
you time to do it later and occasionally does not.

One thing this does not fix. A resting stop still fills at whatever price exists, which is section
14.3 again. A resting order removes the risk that nobody was watching. It does not remove the gap.

And one thing is genuinely outside your control. Your platform can be unavailable, and the firm's
clock keeps reading your equity while it is. **Nothing in this manual mitigates that.** It is named
here so that you don't discover it during one.

---

## 14.5 Cost, the gap that cannot be closed

The trader manual treats trading cost as zero for the purpose of calculation. On a funded account
that treatment needs care, and chapter 3 says why. So you can reconcile the week and find the equity
lower than the trades account for.

Three costs, and they behave differently.

*The spread and the commission* are paid on entry and exit, and they scale with your size. They make
every measured figure in this manual slightly optimistic, because every measurement is gross.

*Financing* applies to a contract for difference held across a session boundary. It is charged for
holding rather than for trading, so it is the one cost that grows while you do nothing.

*Slippage* is section 14.3 by another name.

All three fall on the same equity the firm reads. They are not a separate account and they are not
netted at the end of the month. **A financing charge can move you closer to the floor on a day you
did not trade**, and if you reconcile on trades alone you will not see where it went.

So the operational instruction is to **reconcile equity rather than results**. At the end of a
session, compare your closing equity against your opening equity and account for the difference. If
the trades don't explain all of it, something else did, and you want to know what before it happens
again.

---

## 14.6 The contract has an end date

This section applies to you only once you trade futures, which chapter 3 (One unit, every
vehicle) says happens when the account grows large enough for the futures contract to be the smaller
unit. A contract for difference has no expiry and this section is not about it.

A futures contract stops existing. It has a last trading day, and the liquid market moves to the
next contract some days before that. A level that has been good for as long as you have been
watching it tells you nothing about that date. Three things follow, and each of them makes a price
you trusted mean something different.

Liquidity leaves before the contract does. In the days around the changeover, the contract you're
holding is thinner than the one everybody else has moved to. Chapter 4 (The stop is a measurement)
established that the noise floor is a measured property of a market, so a thinner market is one whose
floor you measured on different conditions from the ones you are now trading.

The platform can repoint the symbol under you. Your platform may show a continuous chart while the
underlying contract changes, and where it does, **the price series jumps at that point, and the jump
is not a market move.** A stop placed against a level from before the changeover may be at a level
that no longer means what you thought.

And holding into the last trading day is its own hazard, because what happens then is set by your
broker's terms rather than by your intention.

**Know your contract's last trading day before you open a position that could run into it**, and treat
the changeover week the way section 14.2 tells you to treat the night: avoid it rather than model it.

Nothing in this manual measures any of the three. Every measurement here uses front-month data, which
means it was taken from whichever contract was liquid at the time and never from a contract in its
final days. **So the changeover is a named gap and not a priced one.**

---

## 14.7 The operational checklist

These are steps rather than argument, so they are written as steps.

1. **Write your platform's reset time in your own local time.** Check it after every clock change.
2. **Before each trade, ask whether the reset arrives first.** If it does, take no trade.
3. **Place the stop as a resting order at the broker, with the entry.**
4. **Close every position before the reset and before the weekend.**
5. **On futures, know the last trading day before you open.** Avoid the changeover week.
6. **At the end of the session, reconcile closing equity against opening equity.**
7. **Name every movement that was not a trade.** Financing, commission, corrections.

---

## What is established and what is not

*Arithmetic:* the reset argument in section 14.1. A position sized against one day's budget and
resolved inside another spends two budgets, and chapter 7's guarantee is stated only over positions
that spend the budget they were sized against. The arithmetic runs on the daily-limit baseline
chapter 2 assumes, which is the higher of the day's opening balance and its opening equity. If your
firm measures the limit from equity alone, a floating loss at the reset is not charged to today and
the section is too harsh rather than too kind. Chapter B2 is where you check which one you have.

*Measured:* the overrun figures referred to in section 14.3, which come from chapter 5 and are data
on about 215 losing trades on the S&P index, 751 on gold and 219 on the Nasdaq index, all entered
in regular hours.

*A ruling rather than a measurement:* the treatment of cost as zero in the underlying measurements.
It is inherited from the trader manual, and section 14.5 states its consequence rather than changing
it.

*Reasoned, carrying no numbers:* the order-versus-intention argument in section 14.4, the
reconcile-equity argument in section 14.5, and the whole of section 14.6. Judge all three as
arguments.

*Reasoned, and it is a mechanism rather than a finding:* the attribution of gold's worst losing
trade to a gap, in section 14.3.

*Not measured, and it matters:* overnight and weekend excursion. **This is the largest hole in the
manual's measurement coverage.** Every distribution in Part A is entered in regular hours, the
direction of the error is known and its size is not, and the rules in sections 14.1 to 14.3 exist
because avoidance is the only response available to an unmeasured risk.

*Not measured, and it matters:* what the contract changeover does to any of the quantities in this
manual. Section 14.6 names three hazards and prices none of them, and every measurement here uses
front-month data, so no figure in Part A was ever taken from a contract in its final days.

*Not measured, and it matters:* your actual trading costs. They differ by vehicle, by broker and by
size, and no figure in this project describes them. Chapter B1 is where they become real numbers.

*Not measured:* how often a platform is unavailable, and what it costs when one is. Section 14.4
names the risk and prices nothing.

*What this chapter deliberately leaves out.* Every money amount, every lot size and every firm
constant, including the reset hour itself. The hour is a firm constant and it is also the one firm
constant you cannot postpone, which is why section 14.1 tells you to find it and write it down
rather than printing it.

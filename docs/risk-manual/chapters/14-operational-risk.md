# Chapter 14. Operational risk

Every chapter so far assumes that you were wrong about the market. **This one is about the ways you
lose money while being right about it**, or while doing nothing at all.

**Operational risk is what the machinery does to you.** Clocks, gaps, orders that were not where you
thought they were, and costs that nobody counted. None of it is exciting and all of it lands on the
same equity that breaches.

---

## 14.1 The reset, and the hole around it

Chapter 2 (The two barriers) established that your daily limit is measured from your equity at the
start of the trading day and released when the next one begins. **The reset is a moment, and a
position held across it belongs to two days.**

**Work through what that means, because it is the sharpest edge in this chapter.**

A position open at the reset was sized against yesterday's daily limit and reserved against
yesterday's headroom. The moment the clock turns, it is still open and the budget it was sized against
no longer exists. **It now sits inside a fresh daily limit that it did not consume**, and any further
adverse movement spends today's budget instead.

**That sounds harmless and it is not.** Chapter 7 (The size of one day) showed that three stopped-out
losses cannot breach a daily limit, and the whole argument depends on each position being sized
against the budget it will actually spend. **A position that crosses the reset breaks that
correspondence.** It can spend a full stop of yesterday's budget and then a further amount of today's,
so a single trade meets two daily limits and is sized correctly for neither.

**The rule that follows is short and it is not negotiable.** Do not hold a position across the reset.
If the reset will arrive before the trade resolves, there is no trade.

**Two practical difficulties, both of which are yours to settle.**

**You need to know when the reset happens in your own local time.** It is set by the firm's platform
clock rather than by your clock or by the exchange.

**And it moves twice a year.** Chapter 2 explained the mechanism. Your platform may hold a fixed offset
from your region, in which case your local reset time shifts when your own clocks change. Or it may
follow the market's region, in which case it shifts when that region's clocks change. **Either way the
hour can move while your own clock stands still.** Find out which, write the answer down, and check it
after every clock change.

---

## 14.2 Overnight, which nobody measured

**Every measurement in this manual comes from regular trading hours.** Chapter 5's draw distributions,
chapter 4's noise floors, chapter 10's win rates. All of it is daytime data.

**So the manual has nothing at all to say about how far a position travels overnight**, and chapter 3
(One unit, every vehicle) warned that the two vehicle types differ here. A contract for difference
trades very nearly around the clock. A futures contract has its own break. Both let you hold a
position through hours no measurement in this manual has ever seen.

**What is known without measurement is the direction.** Thinner markets move further on less. **So
every figure in chapter 5 is an understatement for an overnight position**, by an amount nobody has
computed.

**And the account is watching the whole time.** The firm reads equity on touch at any instant, and it
does not stop at the close. A position that survives the night on your platform's closing price may
have breached at three in the morning.

**The rule is the same shape as the reset rule.** If the position will still be open overnight, there
is no trade. **A weekend is the same case with a longer gap**, and the gap is where the next section
starts.

---

## 14.3 A stop is an instruction, not a promise

**Your stop names a price at which you want to trade. It does not guarantee that price.**

When the market reopens away from where it closed, or moves through your level faster than it can be
filled, your order is filled at whatever exists. The distance between the two is not part of your risk
calculation and it is entirely part of your loss.

**Chapter 5 already prices part of this and it is important to see which part.** The trough
distributions measure how far past the stop price a losing trade actually went, inside a session, on
real bars. **So ordinary intrasession overrun is measured and it is already in the sizing.** Chapter 6
chose the absorption levels with those overruns in view.

**What is not in it is the gap.** A price jump across a session boundary is the mechanism behind the
worst tail in chapter 5's data, and gold's worst losing trade at over four stop distances is what one
looks like. **A rule derived from a median cannot survive that**, and chapter 6 says so plainly. Only a
small enough absolute size can.

**So the practical answer is the same rule again.** Avoid holding across the boundaries where gaps are
produced. **The sizing rule cannot protect you from a gap and it was never designed to.**

---

## 14.4 What you control, and what you only think you control

**A stop that exists as an order at the broker is different from a stop that exists on your screen or
in your head.** The first one works when your connection does not. The other two are intentions.

| where the stop lives | what happens if your connection fails |
|---|---|
| a resting order at the broker | it executes |
| a line drawn on your chart | nothing |
| your intention to close at that price | nothing |

**Place the stop as a resting order when the order arrives, not afterwards.** This is the cheapest
operational control that exists and it is the one most often skipped, because the market usually gives
you time to do it later and occasionally does not.

**One thing this does not fix.** A resting stop still fills at whatever price exists, which is section
14.3. A resting order removes the risk that nobody was watching. It does not remove the gap.

**And one thing that is genuinely outside your control.** Your platform can be unavailable, and the
firm's clock keeps reading your equity while it is. **Nothing in this manual mitigates that.** It is
named here so that you do not discover it during one.

---

## 14.5 Cost, the gap that cannot be closed

The trader manual treats trading cost as zero for the purpose of calculation. **On a funded account
that treatment needs care**, and chapter 3 says why.

**Three costs, and they behave differently.**

**The spread and the commission** are paid on entry and exit, and they scale with your size. They make
every measured figure in this manual slightly optimistic, because every measurement is gross.

**Financing** applies to a contract for difference held across a session boundary. It is charged for
holding rather than for trading, so it is the one cost that grows while you do nothing.

**Slippage** is section 14.3 by another name.

**All three fall on the same equity the firm reads.** They are not a separate account and they are not
netted at the end of the month. **A financing charge can move you closer to the floor on a day you did
not trade**, and a trader who reconciles his position on trades alone will not see where it went.

**So the operational instruction is to reconcile equity rather than results.** At the end of a session,
compare your closing equity against your opening equity and account for the difference. If the trades
do not explain all of it, something else did, and you want to know what before it happens again.

---

## 14.6 The operational checklist

These are steps rather than argument, so they are written as steps.

1. **Write your platform's reset time in your own local time.** Check it after every clock change.
2. **Before each trade, ask whether the reset arrives first.** If it does, take no trade.
3. **Place the stop as a resting order at the broker, with the entry.**
4. **Close every position before the reset and before the weekend.**
5. **At the end of the session, reconcile closing equity against opening equity.**
6. **Name every movement that was not a trade.** Financing, commission, corrections.

---

## What is established and what is not

**Arithmetic:** the reset argument in section 14.1. A position sized against one day's budget and
resolved inside another spends two budgets, and chapter 7's guarantee is stated only over positions
that spend the budget they were sized against.

**Measured:** the overrun figures referred to in section 14.3, which come from chapter 5 and are
regular-hours data on about 215 losing trades on the S&P index, 751 on gold and 219 on the Nasdaq
index.

**Convention:** the treatment of cost as zero in the underlying measurements. It is inherited from the
trader manual and section 14.5 states its consequence rather than changing it.

**Reasoned, carrying no numbers:** the order-versus-intention argument in section 14.4 and the
reconcile-equity argument in section 14.5. Judge both as arguments.

**Not measured, and it matters:** overnight and weekend excursion. **This is the largest hole in the
manual's measurement coverage.** Every distribution in Part A is a regular-hours distribution, the
direction of the error is known and its size is not, and the rules in sections 14.1 to 14.3 exist
because avoidance is the only response available to an unmeasured risk.

**Not measured, and it matters:** your actual trading costs. They differ by vehicle, by broker and by
size, and no figure in this project describes them. Chapter B1 is where they become real numbers.

**Not measured:** how often a platform is unavailable, and what it costs when one is. Section 14.4
names the risk and prices nothing.

**What this chapter deliberately leaves out.** Every money amount, every lot size and every firm
constant, including the reset hour itself. **The hour is a firm constant and it is also the one firm
constant you cannot postpone**, which is why section 14.1 tells you to find it and write it down
rather than printing it.

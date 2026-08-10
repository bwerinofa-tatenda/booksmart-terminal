# Chapter 1. The words this manual uses

> *A map is not the territory it represents, but, if correct, it has a similar structure to the
> territory, which accounts for its usefulness.*
>
> Alfred Korzybski, *Science and Sanity* (1933)

The risk in a chapter like this is never that a word defeats you. It is that you already have a
meaning for it and your firm may enforce a different one: one of the words defined here names the
account number that can close your account, and a trader watching the other is watching a number
that cannot.

Where a word's meaning comes from is layered, and each layer settles something while leaving the
rest open:

1. Ordinary English fixes roughly what each word points at. That is enough to follow a conversation
   about trading. It is not enough to tell you which of two account numbers a rule is measured
   against.
2. Industry usage narrows most of them, and this manual adopts it wherever the industry is
   consistent. What it leaves open are the words the industry itself uses in more than one sense.
3. Your firm's rule sheet carries the meaning that actually closes the account, and it is enforced
   whether or not you share its vocabulary. It says nothing about how the rest of this manual uses
   the same word.
4. Under all three sits one meaning per word, chosen once and held for the whole document, so that
   no later chapter redefines a word part way through.

This chapter owns the fourth layer, and two of the chapters that follow rest on it directly: chapter
4 (The stop is a measurement) works in quantities named here, and chapter 2 (The two barriers)
argues about lines drawn here.

What follows is the words themselves, defined once each, and pointing forward to the chapters that
later do the work with them.

---

## 1.1 The first pair: balance and equity

With one position open and going against you, your platform shows two account numbers and they
disagree. Only one of them can close your account, and this section is about which one.

**Balance** is what your account is worth counting only the trades you have closed.

**Equity** is what your account is worth counting everything, including the trades still open. Close
every position right now at the current price and equity is the number you would be left with.

With no position open the two are the same number. Open one and they separate, and they stay
separate until you close it.

**Floating profit and loss** is the gap between them: the profit or loss on your open positions, not
yet realised. Some platforms call it open profit and loss, or unrealised profit and loss. This
manual calls it floating, always, and means the same thing every time.

Now the reason this pair matters more than anything else in the chapter. Your firm does not watch
your balance. It watches your equity. That single fact is the subject of chapter 5 (What the account
actually watches) and it changes how every position has to be sized. If you watch your balance, you
are watching a number that cannot close your account, while the number that can is moving somewhere
you are not looking.

---

## 1.2 The second pair: your stop and your trade's worst point

**The stop**, or the **stop loss**, is the price at which you have decided you are wrong. You place
it when you open the position.

**The stop distance** is how far that price sits from your entry. This manual almost never talks
about the stop as a price. It talks about the stop distance, because the distance is what decides
your size.

**The trough** is the deepest point your position ever reached against you, at any instant, while it
was open. Some sources call this the maximum adverse excursion. This manual calls it the trough.

Those two are not the same thing, and on a losing trade the trough is never better than the stop.
Usually it is worse. Price does not halt where you put your order and turn around. It goes
through. Your fill lands somewhere past it, and for a moment your equity was lower than your stop
said it would be. On all three products this manual measures (the S&P index, gold and the Nasdaq
index), the median losing trade travelled a little past its stop and the worst one travelled several
times past it. Chapter 4 (The stop is a measurement) holds those figures.

A winning trade has a trough too, and this is the one traders forget entirely. A trade that reached
its target may still have gone against you first, and every moment it sat offside it was taking
money out of your equity. If it went far enough against you on the way there, the account can close
on a trade that won. That is not a hypothetical, and chapter 5 explains the mechanism.

---

## 1.3 R, which is one unit of risk

Points will not tell you how much a trade risked, and lots will not either. Take a gold trade on
Monday and a Nasdaq trade on Tuesday: neither number tells you which one you risked more on. This
section gives you the unit that does.

**R** is the money you lose if a position reaches its stop. One R is your risk on that trade. It is
not the stop distance in points, and it is not your position size. It is the two of them multiplied
together, expressed in money.

Once you have R, every other number about the trade can be said in units of it. That is the whole
point of having it.

**The payoff**, or the **R multiple**, is what a winning trade returns in units of R. A trade that
risks one R and makes two is a 2R trade. This manual writes it as 2R and never as a ratio, because a
ratio invites you to write it the wrong way round.

R is the pivot of the whole manual. Everything in Part A is stated in R, or in fractions of a limit,
and never in money. Money arrives only in Part B, where the vehicle and the firm are known. R earns
that job because it is the one quantity that means exactly the same thing on gold as it does on the
Nasdaq index, on a contract for difference as on a futures contract, and on a small account as on a
large one. Chapter 3 (One unit, every vehicle) is the argument for that claim.

---

## 1.4 The two limits, and the two shapes they come in

Your firm gives you two lines. Cross either one and the account is finished.

**The daily loss limit** is the most you may lose in a single trading day. Your firm states it as a
percentage. At the start of each new trading day it resets, and the new day is measured from the
balance or the equity you started that day with.

**The maximum loss limit** is the most you may lose in total, across the whole account, for as long
as you hold it. It does not reset.

**The floor** is where that maximum limit actually sits, expressed as an account value rather than
as a percentage. If your maximum limit is a certain percentage below your starting balance, the
floor is the account value that sits that percentage below it. This manual says floor when it means
the number and maximum loss limit when it means the rule.

Now the part that decides whether this manual is correct for you at all. Maximum loss limits come in
two shapes and they behave completely differently.

**A static floor** is set once, from your starting balance, and it never moves again. You make
money, the floor stays where it was, and your headroom grows.

**A trailing floor** follows your highest equity upward. You make money, the floor rises behind you
keeping the same distance, and your headroom never grows. Some firms trail only up to the initial
balance and then stop, which is a third shape.

**Everything in this manual assumes a static floor.** On a trailing floor the sizing chapters are
wrong for you, and the error isn't small. Chapter B2 (How to read a firm's rule sheet) tells you how
to find out which shape you have. It is the first question to ask about any firm, ahead of the
payout split and ahead of the profit target.

**Headroom** is your distance to a limit, in money or as a percentage. You have daily headroom,
which is what is left of today's daily limit, and total headroom, which is your distance to the
floor. Where this manual says headroom without saying which, it means the daily one; where it means
the total one, it says so.

**A breach** is what happens when you touch a limit. The account is closed. This manual uses breach
for that event only, and never as a loose word for a bad day.

---

## 1.5 Three words about being right

**The win rate** is the share of your trades that reach their target rather than their stop. It is
written as a percentage.

**Expectancy** is what one average trade earns, in units of R. You get it by weighing your win rate
against your payoff. A trader who wins six trades in ten at 2R each, and loses four at one R each,
earns 1.2R minus 0.4R, which is 0.8R per trade.

Read the next sentence twice, because chapter 6 depends on it. A win rate on its own says nothing
about whether you make money, and neither does a payoff on its own. Only the pair together says
anything.

Watch how far that goes. A trader winning four trades in ten at a 1.5R payoff earns exactly nothing,
and a trader winning seven in ten at 0.4R earns almost exactly nothing either. Both of those traders
can describe their results in a way that sounds like success.

Nobody has measured either number for the system you're trading. We would rather you met that here
than in the middle of the sizing chapter, so here it is, plainly. Chapter 6 handles the gap by
showing you a range of values instead of choosing one for you.

---

## 1.6 Words this manual refuses to use loosely

Four words mean different things to different people. This manual picks one meaning for each and
holds it.

**Risk.** In ordinary use the word means both the chance that something bad happens and the amount
you would lose if it did. This manual always means the amount. When it means the chance, it says
chance or probability. So "risking two fifths of the daily limit" is a quantity of money, never a
likelihood.

**Drawdown.** Prop firms often use this word for the limits themselves, and say daily drawdown when
they mean daily loss limit. Traders usually use it for the decline from a peak to a trough. This
manual uses it only in the trader's sense, meaning a decline from a high point, and calls the firm's
rules limits. You'll see the other usage when you read a firm's own documents, and chapter B2
warns you about it again there.

**Position and trade.** A position is exposure you currently hold. A trade is the whole event from
opening to closing. So you can have one position open and three trades behind you today. Chapter 8
(Two positions at once) needs this distinction to be sharp, because its entire subject is how many
positions are live at the same moment.

**Lot.** A lot is a unit of position size, and how much of the underlying it represents depends
entirely on the vehicle and the firm. **A lot is not a fixed quantity of anything.** One lot of a
contract for difference on gold and one lot of a gold futures contract are different amounts of
gold. This is the single most common way a trader carries a sizing habit from one account to another
and gets hurt. Part A therefore never states a size in lots. Chapter B1 (The vehicles you trade)
does it for each vehicle, once.

---

## 1.6a A warning about every fraction in this manual

This one has already caught an experienced reader, which is why we gave it a heading rather than a
footnote.

> **Every fraction in Part A is a fraction of a limit. None of them is ever a position size.**

When chapter 6 says the opener risks two fifths of the daily limit, that is a quantity of money.
It is your R. It is not two fifths of a lot, and it has no connection to any number that will appear
on your order ticket.

The three quantities are related in one direction only, and it runs like this.

| step | what decides it | where |
|---|---|---|
| 1. R, in money | your account terms and this manual's rule | chapter 6 |
| 2. the stop distance | the market, this week | chapter 4 |
| 3. the position size | R divided by the stop distance | chapter B1 |

The rule sets the money. The market sets the stop. The size is what falls out. So the same rule
produces a different position size every month, on the same account, because the market's stop
distance moves. That is not a flaw in the rule. It is the rule working.

Read a fraction as a size and the error goes the wrong way. Take "two fifths" onto your ticket as a
lot size and you are choosing a size at random and then discovering what stop it implies, which is
the whole procedure backwards.

---

## 1.7 One term this manual invents

Every other word in this chapter came from the industry. One did not.

**Stops of absorption** is how many stop distances a position can travel against you before your
budget for the day is gone. If a position risks one third of what is left, it can absorb three stop
distances. If it risks all of it, it can absorb one.

The term is defined properly in chapter 5 (What the account actually watches), where it is built up
from the trough rather than asserted. It is named here only so that you recognise it when it
arrives, and so you know it belongs to this manual rather than being something you should have met
before.

It is the most useful idea in this manual. It exists because it converts a question you can't
answer into one you can. "Is this position too big?" has no answer without knowing your skill. "How
far past its stop can this position travel before the day is over?" has a measured answer, and the
measurement does not need to know anything about you at all.

---

## 1.8 How to use this chapter

Don't memorise it. Come back to it.

Every later chapter uses these words in exactly the sense defined here, and none of them redefines a
word part way through. So when a sentence in chapter 6 or chapter 8 stops making sense, the cause is
usually one of these dozen words rather than the argument around it, and thirty seconds back here
fixes it.

The full glossary is in Part C and it is longer than this chapter. It covers the words you'll
meet occasionally. This chapter covers the words you can't read the manual without.

---

## What is established and what is not

**Convention:** balance, equity, floating profit and loss, stop, stop distance, win rate, payoff,
lot, position, trade, breach and drawdown. All industry usage. Where the industry uses a word two
ways, section 1.6 records which way this manual chose. That choice is ours, and it binds this manual
only.

**Mechanism:** that balance and equity separate the moment a position opens, that the trough of a
losing trade is always at least as deep as the stop, and that expectancy is the win rate weighed
against the payoff. Each follows from how the quantities are defined. You can check them with a
calculator, and none of them depends on any data.

**Measured, and reported in a later chapter rather than here:** how far past the stop a losing trade
actually travels. Chapter 4 gives the figures and the sample sizes. This chapter states only that
the gap exists, which is mechanism.

**Not measured, and it matters:** the win rate and the payoff of the system you're trading. Section
1.5 says so, and chapter 6 shows you what the answer would be across a range of values rather than
inventing one.

**A term of our own:** stops of absorption. It is not industry vocabulary and you won't find it
elsewhere. Chapter 5 earns it.

**What this chapter deliberately leaves out.** It does not define any firm's rules, any vehicle's
contract size, or any figure in money. Those are Part B, and the reason is in chapter 0 (How to read
this manual): everything in Part A has to survive you changing your firm and changing what you
trade.

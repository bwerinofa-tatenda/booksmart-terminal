# Chapter 2. The two barriers

> *The essence of risk management lies in maximizing the areas where we have some control over the
> outcome while minimizing the areas where we have absolutely no control over the outcome and the
> linkage between effect and cause is hidden from us.*
>
> Peter L. Bernstein, *Against the Gods: The Remarkable Story of Risk* (1996)

Your firm has drawn two lines on your account, and almost every trader treats the daily loss limit
as the important one when it is the less important of the two. Below a balance this chapter shows
you how to find, that limit permits a loss that closes the account.

Chapter 1 (The words this manual uses) defined both lines; touch either and the firm closes the
account. What a loss can cost you is decided in layers, and each layer leaves something open to the
one after it:

1. Your stop controls what a trade closes at. It leaves open what your equity touched on the way
   there.
2. The daily loss limit bounds a day. Your firm sets it, and it resets when the day resets, so it
   knows nothing about the days behind it.
3. The maximum loss limit bounds the account for as long as you hold it. Your firm sets that one
   too, it is fixed in money, and it does not reset. The account value it sits at is your floor.
4. Below all three sits what neither line states. The daily allowance shrinks as the balance falls
   while the floor stands still, so somewhere below your starting balance one fully permitted day
   reaches the floor.

The first three are lines. The fourth is a balance, and computing it is what this chapter is for.

Two symbols run through the whole chapter. Call the daily loss limit **D** and the maximum loss
limit **M**, both written as fractions of the balance your account started with. Your firm will tell
you what they are. This chapter never needs to know.

What you should walk out with is one number you can compute for any firm you ever trade for, and a
clear view of the one thing the firm's daily limit is not.

---

## 2.1 Your account has two lines

**The daily loss limit.** The most you may lose in one trading day. It resets when the day resets.

**The maximum loss limit.** The most you may lose in total, for as long as you hold the account. It
does not reset. The account value it sits at is your **floor**.

Touch either line and the firm closes the account. There's no next trade, there's no appeal, and it
makes no difference whether the trade that did it was a good idea.

Almost every trader treats the daily limit as the important one, and you can see why: it's the one
you meet first and the one your dashboard shows you every session. It's the less important one, and
section 2.5 shows that under some conditions it isn't a protection at all.

---

## 2.2 The trigger is equity, it fires on touch, and it fires at any instant

Three phrases decide everything else in this manual. Learn all three; a trader who has two of them
is still exposed.

**Equity, not balance.** Chapter 1 (The words this manual uses) drew this distinction and here is
where it starts to cost money. The firm adds up your closed trades and the profit and loss of every
position you currently hold, and reads the total. Your open losses count against you before you
accept them.

**On touch.** The firm doesn't wait for you to close the position. It doesn't wait for the end of
the day and it doesn't net anything off. The moment equity reaches the line, the account is closed.

**At any instant, for any length of time.** One tick is enough. There's no grace period, and there's
no minimum duration. An equity level you occupied for a fraction of a second is an equity level you
occupied.

Put the three together at the desk and you get the situation this chapter exists for. You're long,
the position is well underwater, and you're watching the level you expect to hold. Suppose you're
right about the level. If a single print takes your equity to the line on the way there, the account
closes at that print, and it makes no difference that price came straight back. Everything you do
afterwards is a hobby.

---

## 2.3 So your stop does not protect your account

This follows immediately from section 2.2, and it's the step most traders never take.

Your stop controls what a trade **closes** at. Your firm measures what your equity **touched**.
Those are two different numbers. They're never equal on a losing trade, and the gap between them is
not small.

> **A trade that reached its target can still have closed the account, if the worst instant on the
> way there touched the line.**

Read that again, because it's the whole reason this manual is careful. The account can end on a
trade you won. Your profit and loss statement will show the win. It will never show you how close
you came.

This part is measured rather than argued. On trades that reached their target, price first went
against the trader by a median of about a quarter of the stop distance. About one winner in fourteen
went past four fifths of the way to the stop before turning, and one in twenty went past seven
eighths of the way. That holds on all three products this manual measures, which are gold, the S&P
index and the Nasdaq index. On trades that hit the stop, price traded **past** it, by a small amount
at the median and by several times the stop distance in the worst case observed. Chapter 4 (The stop
is a measurement) gives the figures properly, with their samples and their limits.

So the quantity that ends your account is not the loss you planned. It's the deepest point the trade
ever showed. Chapter 5 (What the account actually watches) turns that into a way of sizing.

---

## 2.4 The two lines are not the same kind of thing

Here is the difference the rest of the chapter turns on.

| | maximum loss limit | daily loss limit |
|---|---|---|
| measured from | the balance you started with, once | the balance you started **today** with |
| moves? | **never** | every day |
| fixed in | money | a percentage |

The maximum limit is a fixed amount of money. It was decided the day the account opened and it stays
there. The daily limit is a percentage, and it's a percentage of a balance that falls as you lose.

**So as the account loses, the two lines move toward each other.** The floor stands still. Your daily
allowance shrinks with your balance. They're closing on each other from one side only, and the side
that moves is yours.

---

## 2.5 The crossover, and it arrives much earlier than you expect

Ask one question about where you're standing. It takes about ten seconds and you can ask it any
morning before the open. **How many fully permitted bad days stand between you and the floor?**

At the start it's a comfortable number. As the balance falls, the answer falls too, from both ends at
once: there's less headroom to the floor, and each permitted day is smaller.

Somewhere below your starting balance the answer reaches exactly one. At that balance, a day in
which you lose precisely what the firm allows you to lose, to the last unit, takes you to the floor.
Below it, the arithmetic is worse still.

**The crossover sits at a drawdown of `(M - D) / (1 - D)`** from your starting balance. That's the
general form and it works for any plan. Put in your own two numbers and you have your own crossover.
Chapter B3 does the arithmetic in money for the plan this manual is built around, and chapter B2
(How to read a firm's rule sheet) tells you how to do it for any other.

### The version worth memorising

The drawdown form is exact but hard to carry in your head. Express the same crossover in units of
the daily limit itself and something much simpler appears.

> **On any plan where the maximum limit is exactly twice the daily limit, the crossover arrives
> after `1 / (1 - D)` daily limits of total drawdown.**
>
> Since D is a small fraction, that is **just over one daily limit**, on every such plan.

Not two daily limits. Not three. **Just over one.** Lose a little more than one full daily allowance
in total, spread over as many days as you like, and you've arrived at the balance where the firm's
own limit becomes lethal.

The doubling shape is what does that work, not a coincidence of one worked example. Take a plan
whose maximum limit is not twice its daily limit, and the identity fails immediately. That's the
control, and it's the reason this is a real result rather than a pattern noticed once.

Most of this industry uses the doubling shape. If yours does, the sentence in the box is one of the
two or three things worth knowing by heart about your account.

### One crossover, not two

Chapter 11 (The risk ramp) reduces your position size as the account falls, and the size reaches
**half its starting fraction of equity** at a balance of its own. **That balance and the crossover
balance are the same balance.**

That's arithmetic and you can check it. Unlike the identity above it, this one doesn't need the exact
doubling shape. Under the rule this manual gives you it holds on any plan whose maximum limit is **at
least** twice its daily one, which includes the non-doubling plan used as a control higher up. So
it's a weaker result in one sense, because the exact shape of the plan isn't doing the work, and a
more useful one in another, because it travels with you to your next firm.

That condition is satisfied by nearly every plan you'll meet, and by every plan discussed in this
manual. Where it fails is the opposite shape, a plan whose maximum limit is **less** than twice its
daily one. Such an account begins with its size already reduced, and on it the two balances come
apart in the dangerous direction: the crossover arrives first and the halving lands deeper. Chapter
11 section 11.4 works that case. Check the ratio when you change firms, and if it's below two, read
this section as describing something you do not have.

Read "half" carefully. The size halves as a fraction of equity. In money it falls slightly further
than half, because the balance the fraction applies to has fallen too.

**So the point where the firm's limit turns lethal is the point where your own size has already
halved.** The rule meets the hazard exactly, and nobody arranged that; it falls out of the
arithmetic. Of everything in this chapter, that's the one that surprised me.

---

## 2.6 What the crossover proves

> **The firm's daily limit is a boundary. It is never a budget.**

A boundary tells you where the firm stops tolerating you. It says nothing whatsoever about how much
you should risk, and it was never designed to. Past the crossover it does something worse than say
nothing. **It permits an amount of loss that ends the account.**

A limit you can obey exactly and still be closed by is not protecting you. **So something other than
the firm's line has to govern your day**, and chapter 7 (The size of one day) says what. Be warned
now that the answer is not a smaller daily budget.

### The maximally bad run, and an identity that is worth the arithmetic

Take the full permitted loss every day, starting from your opening balance. On a doubling plan, the
third such day is where the account ends. Not the second, and not the fourth.

**On the third day, what your account can actually survive is exactly `D` squared** of your starting
balance. That is not an approximation. The permitted loss and the floor happen to differ by exactly
the square of the daily fraction.

Meanwhile, the firm permits you to lose `(1 - D)² / D` times that amount on the same day.

Since D is a small fraction, that ratio is large. On a tight plan it's several dozen. **So on day
three of a bad run, your firm will happily authorise a loss dozens of times larger than the one that
finishes you.**

And the tighter the plan, the worse the ratio gets. Look at the form: D is in the denominator, so
halving the daily limit roughly doubles the multiple. A trader moving from a loose plan to a tight
one will find the tight one harsher in exactly this way, which is the opposite of what the smaller
percentages suggest.

### An honest word about what this manual then does

Here's the shape of the answer, and you should have it before you reach chapter 7. The daily budget
does not shrink to a small fraction of the firm's line. Under the rule in chapter 6 (The size of one
position), three losing trades in one day cost most of the firm's daily limit rather than a fifth of
it.

That's a large change from the obvious answer, and it was made deliberately. The first version of
this manual did make the daily budget a small fraction of the firm's line, and the size that
produced was too small to reach a profit target in any reasonable time, which is a way of failing
too.

**Three things carry the risk instead of a small daily budget**, and each has its own chapter.

The first is that no position may ever risk more than **a fifth of the distance to the floor**.

That term isn't a remote backstop and it doesn't wait for a drawdown. It binds on the second trade
of your very first day, and the reason is another identity of the doubling shape. At the starting
balance, a fifth of the distance to the floor and two fifths of the daily limit are **the same
number**. Put `M = 2D` into both and they collapse onto each other exactly. So the floor term arrives
already touching the opener, and from the second trade of day one it's the clause that decides your
size.

That was not obvious. It's an identity rather than a measurement, and it was found by checking the
rule rather than by reading it. It matters because it means the rule is more conservative than it
looks at the balance where you start. **The second trade of a losing day comes out smaller than the
first, not larger, and it's the floor term that does it.**

Now the scope, because the term doesn't bind forever. As the account grows, the distance to the
floor grows with it while the daily limit stays a fraction of a much smaller number. So a fifth of
that distance eventually exceeds what the second clause allows, and the floor term stops deciding.
**The handover happens when your distance to the floor reaches two and a half daily limits.** On a
doubling plan you begin at two, so the gap is a small part of what a phase asks you to make. Above
the handover the second trade of a losing day is slightly larger than the first, and it carries about
1.43 stops of absorption instead of about 1.88. Chapter 6 uses that distance as its coordinate
throughout, because it holds on any firm's plan while a percentage of your balance does not.

Read that as the honest shape of the rule. It's at its most careful when you're new or behind, and it
loosens once you're ahead. That's the right direction, and it is not the same thing as being careful
throughout. Chapter 6 prints both regimes.

**So this chapter isn't describing a distant hazard. It's describing the clause you'll meet
tomorrow.**

The second is that position size decays within the day, so the third trade of a losing day is much
smaller than the first. Chapter 7 sets that out.

The third is chapter 5's measurement, which sizes the position against how far price actually travels
rather than against how far you intended it to.

**None of that makes the larger size the safer one. It makes it large enough to matter while staying
inside the barriers.** Whether it's safe enough is a judgement, and the evidence for it is a
simulation with two assumed inputs. Section 0.4 of chapter 0 (How to read this manual) says a
simulation may never be the reason a size grows, and this size did grow. Chapter 6 states what the
change costs, in the same table that states what it buys.

---

## 2.7 Three questions to answer off your own dashboard

Don't inherit these from this manual. Read them yourself, write down what you find, and check again
after any change to your account. Each takes under a minute and each one can invalidate a later
chapter.

**1. Is your maximum loss limit static or trailing?** Static holds at a level set by your starting
balance. Trailing follows your highest equity upward. **If it trails, chapters 6, 7 and 11 are wrong
for you**, because banked profit stops being permanent protection and the floor you're sizing against
will not stand still. This is the most important of the three questions.

**2. What is the daily limit measured from?** The balance you opened the day with, the higher of
opening balance and opening equity, or your peak equity during the session. **If it tracks peak
equity, then giving back an intraday profit can breach you**, which is a considerably nastier rule
than the one this manual describes.

**3. When does the day reset, in your own time zone?** Not in the platform's time zone. In yours.
Then check it again after the American and the European clock changes, whether or not your own region
changes its clocks. Your platform may hold a fixed offset, in which case your local reset moves by an
hour twice a year. Or it may follow New York, in which case the offset moves instead. Either way the
hour can shift under you while your own clock stands still. Chapter 14 (Operational risk) explains
why the answer matters more than it sounds like it should.

Here's what this manual assumes the answers are, so that you can compare against your own: the
maximum limit is static, the daily limit is measured from the higher of opening balance and opening
equity, and the reset happens at midnight platform time.

Nobody has verified those three against your dashboard, and this manual can't do it for you.
The plan comparison this manual was rebuilt against agrees, and the firm's own help centre confirms
only that the daily limit is measured from the start of the trading day, not which of the two
figures it takes. The check is yours.

---

## What is established and what is not

**Arithmetic, and every one of these is checkable with a calculator:** the crossover at
`(M - D) / (1 - D)`, its restatement as `1 / (1 - D)` daily limits on a doubling plan, the identity
between the crossover balance and the halving balance, the fact that a maximally bad run breaches on
the third day, the survivable loss of exactly `D` squared on that day, the permitted multiple of
`(1 - D)² / D`, and the balance at which the floor term stops deciding the second trade. **Two of
those need the doubling shape and one does not.** The restatement in daily limits and the day-three
identity were both checked against a plan without the shape, and both fail there. The
crossover-equals-halving identity was checked the same way and **holds** there, because under this
manual's rule it doesn't depend on the shape at all. An earlier version of this chapter claimed it
failed, on a control computed over the rule the first version of the manual gave.

**Convention, and how the account is documented to operate:** the two limits, the equity trigger, the
on-touch rule and the daily reset. Published summaries agree on all of them, and the equity trigger
is confirmed for this account by the trader who holds it. **Section 2.7 is the
part you verify yourself, and it is not optional.**

**Measured, and reported properly elsewhere:** the excursion figures mentioned in section 2.3.
Chapter 4 gives them with their samples, their products and their limits. This chapter quotes them
only to show that the gap between a stop and a trough is real rather than theoretical.

**Reasoned, and carrying no number of its own:** section 2.6. That a boundary is not a budget is an
argument. The numbers standing beside it are arithmetic and belong to the identities above, not to
the argument.

**Not measured, and it matters:** whether your firm applies its published rules the way the published
pages describe them, and whether your particular account carries the shapes assumed here. Section 2.7
exists because nobody can close that gap on your behalf.

# Chapter 0. How to read this manual

> *Details that could throw doubt on your interpretation must be given, if you know them.*
>
> Richard P. Feynman, "Cargo Cult Science", *Engineering and Science* (1974)

The most persuasive page in this manual is a table, and two of its most important inputs have never
been measured. If you cannot tell which pages report and which ones argue, you will act hardest on
the weakest sentence in the document.

What decides whether you keep an account is layered, and the layers do not rest on the same kind of
evidence:

1. The market sets what price does. Where you need a fact about how price moves, this manual points
   you at the trader manual rather than restating it.
2. Your firm sets what ends the account: how much you may lose in a day, how much in total, what you
   must earn to pass, and what closes it. Somebody else enforces these, and they say nothing about
   how close to them you should trade.
3. Arithmetic turns those terms into a fraction, and it needs no assumption about your skill at all.
   What it cannot do is tell you that any trade makes money.
4. Under all three sits the part nobody has measured: how large your advantage is, how reliable it
   is, and how long a bad run inside it can last. You find that out by trading.

This chapter does not own a layer. What it owns is the vocabulary that tells you which layer a given
sentence is standing on, and the rule that lets a simulation argue you smaller and never larger.

What follows is why the manual exists, how to weigh anything it says, how it is arranged, and what
to read first.

---

## 0.1 Why this manual exists

The trader manual refuses to tell you how much to risk. It says so twice, in plain words. It won't
give you a fraction and it won't set your daily limit.

That refusal is correct, and the reason is worth understanding rather than accepting. The right
fraction depends on what happens to you when you're wrong. A trader with his own money and no
outside rules can be wrong for a long time and simply have less money. His only true barrier is
zero, and he'll stop long before he reaches it. Nobody can set that trader's fraction for him,
because the thing that stops him is his own judgement.

Now change one thing about him. Write his barriers down, put them where he can't argue with them,
and have somebody else enforce them.

**A prop account replaces that judgement with arithmetic.** It states how much you may lose in a
day. It states how much you may lose in total. It states what you must earn to pass, and it states
exactly what ends the account. Once those four things are written down, the fraction stops being a
matter of taste. It becomes a calculation, and this manual is that calculation.

So this manual completes the trader manual rather than repeating it. Where you need a fact about how
price moves, this one points you at the trader manual and doesn't restate the fact.

---

## 0.2 What you are actually buying with all this care

Read this as a manual written for a method that works. It would be easy to read a risk manual the
other way, as a document written by someone who expects you to lose. That isn't what this is.

**The system you are trading was built to give you an advantage.** Its data, its analytics and its
signals are meant to show you things that most participants in the same market cannot see. The claim
is that this advantage is real, and that it comes from years of watching these markets rather than
from any measurement behind this manual.

That last part is the whole reason this manual is careful. An advantage nobody has measured is
still an advantage. It isn't a number, and it can't be used as one. Nobody can tell you today how
large it is, how reliable it is, or how long a bad run inside it can last. You'll find that out by
trading, and finding it out takes time.

**So here's the job, stated once.** This manual exists to keep the account alive long enough for the
advantage to show itself. That's all it does and it isn't a small thing. Risk management, applied to
a method that loses money, only makes it lose money more slowly. Applied to a method that wins, it's
the difference between still being here when the winning arrives and having been closed out three
weeks before.

The register holds the advantage as an asserted claim, so you can weigh it knowing exactly what it
rests on. **It carries no number, here or anywhere in this manual.** Picture yourself three losing
days into an ordinary week, finding a figure attached to that advantage. You'd read it as permission
to trade larger, and that's the one thing it must never become.

---

## 0.3 The labels, and how to read a claim

The trader manual sorts every claim into groups, and this manual uses the same groups plus one of
its own. When a chapter states something important, it tells you which group the statement belongs
to. Learn these seven and you can weigh anything in either manual.

**Measured.** Somebody ran a query against real market data and this is what came back. The chapter
gives you the sample size and the limits of the measurement. You can lean on these, inside their
stated limits.

**Arithmetic.** This follows from your account terms by calculation and nothing else. No measurement,
no assumption about your skill, and no opinion. You can check every one of these with a calculator,
and chapter 2 (The two barriers) is made almost entirely of them. **Arithmetic is the strongest label
in the manual**, because it's the only one that can't be wrong about the world.

**Convention.** This is how the industry does it, or how the exchange defines it. It's true because
everyone agrees it's true, not because anyone measured it.

**Mechanism.** This follows from how something works. A contract has a fixed size, so a price move
produces a fixed change in money. You can check these with a calculator and they don't depend on any
data.

**Simulated.** A model produced this number, and somebody assumed the model's inputs rather than
measuring them. **This label is a stop sign.** A simulated number can compare two choices against
each other, as long as the assumption stays the same for both. It can never tell you that either
choice makes money.

**Asserted.** Stated from experience, and nobody tested it. It's admissible, because experience is
evidence, and it's weak, because you can't check it. **An asserted claim never carries a number.**

**Not measured, and it matters.** The chapter needs a fact, the fact doesn't exist, and the chapter
says so rather than inventing one.

**One rule governs all seven, and it has its own name.** A claim that is **reasoned** rather than
measured never carries a number. Reasoned isn't an eighth kind of evidence. It's what's left when a
chapter argues rather than reports, and the foot block of each chapter marks those passages so you
can judge them as arguments. If you find an argument in this manual with a figure attached and no
measurement behind the figure, somebody invented that figure, and you should distrust the sentence
around it.

Two more you'll meet occasionally. A **ruling** is a decision taken where the evidence didn't decide
it, recorded so that you know it was chosen rather than found. **A term of our own** marks vocabulary
this manual invented, so that you don't go looking for it elsewhere.

---

## 0.4 The rule about the simulation, and why it is written this way

Chapter 6 (The size of one position) contains a table of pass probabilities. It's the most persuasive
page in either manual, and two of its most important inputs have never been measured.

Start with what happens when a table like that is wrong, because the two directions don't cost the
same. Wrong in a way that made you trade smaller, and you gave up some profit. Wrong in a way that
made you trade larger, and there's no account left to correct it on. One error you can recover from
by trading. The other one you can't.

That asymmetry is the whole rule, and here it is written down.

> **The size comes from the account terms. The simulation holds a veto and nothing else.**
>
> A simulation can tell you that a size will not survive. It can never be the reason a size grows.

It's easy to get backwards. The simulation is allowed to say no. It isn't allowed to say yes. Every
table in chapter 6 obeys it, and if you ever catch yourself reading one of them as a reason to trade
bigger, you've read it the wrong way round.

**Where the size does come from** is the account itself. Your firm tells you how much you may lose in
a day and how much you may lose in total. Chapter 6 turns those two barriers into a position size,
and the arithmetic that does it needs no assumption about your skill at all. That's why the rule is
built this way rather than fitted to a model.

---

## 0.5 How this manual is arranged, and why the split matters

The manual has three parts and the split isn't decoration. It exists so that a change in your
circumstances touches one place instead of fifteen.

**Part A is the method.** Sixteen chapters, and **not one number in them is a sum of money, a lot
size, or a rule from any particular firm.** Everything in Part A is written in fractions, percentages
and multiples. Two fifths of the daily limit. Seventy percent of what's left. A fifth of the distance
to the floor.

That's deliberate, and it's the most important structural decision in the manual. **You will change
your trading vehicle and you will change your firm, and Part A survives both only because it never
names either.** The same rule runs on a contract for difference and on a futures contract. It runs on
a tight daily limit and on a loose one. A fraction of a limit is a fraction of a limit, whatever the
limit turns out to be.

**Part B is the vehicles and the firms, and every number lives there.** One chapter tells you what
you're actually trading, whether that's a contract for difference on gold or a micro futures
contract. One chapter teaches you to read a new firm's rule sheet. Then one chapter per firm turns
Part A's fractions into real percentages, real money and real lot sizes.

Part B is also the part that will change most often. Firms change their terms. You'll add firms. When
that happens, Part A doesn't move.

**Part C is reference.** A glossary, the register of every claim this manual makes, and the findings
documents that hold the measurements behind them.

---

## 0.6 The seven limits, and which one to check first

Seven, and the first belongs on your screen before your next session rather than in the back of your
mind.

**It covers one shape of account.** A daily limit that resets each day, and a maximum loss limit that
never moves once it is set. If your firm's maximum limit follows your highest equity upward instead,
**chapters 6, 7 and 11 are wrong for you and the error is not small.** Chapter 2 (The two barriers)
still describes your account correctly. It's the sizing that breaks, because it anchors to a floor
that it assumes stands still. Chapter B2 (How to read a firm's rule sheet) tells you how to find out
which kind you have, and this is the first thing to check about any new firm.

**It cannot tell you that any trade makes money.** The trader manual already said this. Nothing here
changes it.

**Your win rate is yours to find out.** Chapter 6 needs one, so it sweeps a range of values instead
of choosing one. You read the row that matches what you can actually do, and if you don't know, you
read the worst one.

**Every figure here comes from historical bars, from arithmetic, or from a model.** No number in it
ever ran on a live account.

**Your trading costs are yours to measure.** The trader manual treats cost as zero for the purpose of
calculation. On this kind of account that treatment needs care, and chapter 3 says why.

**The measurements come from three products and not from every product.** Every table in this manual
reports gold, the S&P index and the Nasdaq index. Gold carries most of the weight, because the sample
is three times larger there. Read the two index products as direction rather than as precise figures.

**It is not investment advice, and nobody involved is licensed to give any.**

---

## 0.7 What to read, and in what order

Read the chapters in order the first time. They're built in layers and each one uses the one before
it.

**If you read only three, read these.**

**Chapter 2 (The two barriers)** tells you what actually ends the account. Almost every mistake in
this subject comes from a trader who was watching the wrong one of the two.

**Chapter 5 (What the account actually watches)** tells you that the firm doesn't look at your closed
trades. It looks at the deepest point your equity ever touched, at any instant, including while a
position is still open. Everything in Part A after chapter 5 is built on that one fact, and a trader
who hasn't understood it will size wrongly in a way that no profit and loss statement will ever show
him.

**Chapter 7 (The size of one day)** gives you the one rule that stops you reaching the barrier.

**Before you buy an evaluation**, read chapter 12 (The three stages of an account) and the chapter in
Part B for the firm you're considering. Read them before, not after.

---

## 0.8 How to use this while you are trading

**Don't.** Use chapter 15 (The desk protocol).

Chapter 15 turns everything in this manual into three short lists: what you do before the session,
what you do during it, and what you do at the end. That's the whole account layer in practice, and
it's the only part of this manual you should ever have open while a position is live.

The rest of the manual exists so that you trust those lists enough to follow them on a bad day. That
is the only test that matters. A rule you abandon on the third losing day is not a rule you have.

---

## What is established and what is not

**Convention:** the evidence labels and the rule that a reasoned claim never carries a number. Most
of them come from the trader manual and this manual adopts those unchanged. **One is new here.**
Simulated exists because this manual contains a pass-probability table whose two most important
inputs nobody measured, and the trader manual's labels had no slot for that. Without it the table
would read as a measurement, which would make it the most dangerous page in either manual.

**Reasoned, and carrying no number:** the description of this manual's job in section 0.2, and the
rule in section 0.4 that a simulation may only argue you smaller. These are arguments. Judge them as
arguments.

**Not measured, and it matters:** the advantage described in section 0.2. It rests on experience and
on nothing measured anywhere in this work. That is exactly why it carries no number.

**Changed from the first version of this manual, on 2026-08-08.** The rule in section 0.4 used to
read that a simulated number may never justify a larger size than the reader already takes. It now
reads that the size comes from the account terms and the simulation holds only a veto. The change
was needed because the sizing rule in chapter 6 is set by the account arithmetic and not by any
table, and under the old wording chapter 6 could not cite its own evidence at all.

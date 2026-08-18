# Chapter 12. Trading psychology

> *People think about life in terms of changes, not levels.*
>
> Richard Thaler, *Misbehaving* (2015)

Most writing on this subject tells you to be disciplined and to control your emotions. That's
advice in the same way that "score more goals" is advice. It names the outcome and skips the
mechanism, which leaves you trying harder at the exact moment trying harder is what is hurting you.

This chapter takes a different route, and the route is available because of what the rest of the
manual measured. Almost every psychological mistake in trading comes from reading meaning into
something that has none, and this manual is in an unusual position: it can say how much meaning
your results actually carry. The answer is much less than it feels like. A losing run long enough
to convince you that something has broken turns out to be ordinary, and once you have seen that,
several of these problems stop being about willpower and start being about arithmetic you had wrong.

So the chapter runs in two halves. Sections 12.2 and 12.3 are the measurement, and they are the
ones to read while nothing is going wrong, because they will not persuade you in the middle of a
losing week. Everything after them is what the measurement licenses: the shapes fear and greed
actually take, what to do after a loss and after a win, and the cases where working on your mindset
is the wrong response entirely. Read chapter 10 first. Nothing here works at a position size that
frightens you.

---

## 12.1 One mechanism, not two emotions

The usual frame is fear and greed. It's not wrong, but it isn't useful, because the same
behaviour appears under both labels and you can't tell which one you are in.

There is a cleaner description, and it comes from research that has been repeated for forty years.
*People are cautious when they are ahead and reckless when they are behind.* Offered a certain
gain against a gamble worth the same on average, most people take the certain gain. Offered a
certain loss against a gamble worth the same, most people take the gamble.

Now put yourself in a trade.

- *You are in profit.* You are in the first situation. You want the certain thing. So you close
  early, before the target, for no reason connected to the market.
- *You are in loss.* You are in the second situation. You want the gamble. So you hold past your
  stop, because closing makes the loss certain and holding keeps it uncertain.

These are the two most common mistakes in trading and they are usually taught as opposites, one
called fear and one called greed. *They are the same mechanism seen from two sides.* You are not
an inconsistent person. You are a consistent person whose consistency runs the wrong way for this
job.

That matters practically, because it tells you where the cure is. You cannot fix this by feeling
differently in the moment, since the feeling is doing exactly what it always does. You fix it by
**deciding both exits before you enter, when you are neither ahead nor behind.** *The decision
made while flat is made by a different person from the one holding the position.*

This is measured behaviour in real accounts, not a theory about traders. Investors sell their
winners at a noticeably higher rate than their losers, which is precisely the pattern above. Among
professional futures traders on the exchange floor, every one of them showed some version of it,
and the ones who held their losers longest were the ones who made the least money.

---

## 12.2 A run of wins or losses is not information

This is the section to reread when something is going badly.

Suppose your trades are a coin flip with a target and a stop the same distance apart. Fifty
percent. Now count the runs you should expect purely by chance, over one hundred trades:

| you will see at least one run of | chance |
|---|---|
| 4 losses in a row | **97%** |
| 5 losses in a row | **81%** |
| 6 losses in a row | **55%** |
| 4 wins in a row | **97%** |
| 5 wins in a row | **81%** |

Over twenty trades, which for many people is a week or two, a run of four losses turns up about
half the time.

**So a run of four losses is not a signal. It is the weather.** Six in a row happens to a coin more
often than not inside a hundred trades. If you change your method after four losses, you are
changing it in response to something that was going to happen anyway, and you will change it again
in a few weeks for the same non-reason.

Two things make this worse than the table shows.

*The base rate is not fifty percent, and it is not the same on both sides.* Chapter 9.4 measured
what a random entry achieves with the stop and target both at the noise floor. Among trades that
finished, a long won 43.7% on ES, 45.5% on gold, 43.8% on NQ, and a short won 56.3%, 54.5% and
56.2%.

**Do not read that as a reason to prefer shorts.** Those are not two measurements, they are one.
Among trades that finished, either the target came first or the stop did, so the short figure is
just a hundred minus the long figure. What the pair records is a downward tilt in this stretch of
record at this holding time, on this side of a fixed distance. It is one fact about a sample, not an
edge, and chapter 9.4's own conclusion is that a single number per side is not the bar either. Gold
is the one place where something survives that check, and 9.4 states what it changes there and why
it is still not a trade.

What it does mean here is narrow. *Your run lengths are set by a rate that is not fifty percent,
and if you are long they are set by a rate below it.* Over a hundred long trades at gold's rate you
have a 91% chance of five losses in a row somewhere and a 71% chance of six.

*And the number you need to break even is 50%*, before any cost of trading at all. The gap
between the long-side base rate and the bar is the whole problem this manual has not solved, and it
is stated in chapter 0.

*The bound on this, because "runs mean nothing" is false without one.* A run does eventually
outgrow chance, and at these rates that is a long way out. Ten losses in a row inside a hundred
trades still happens to gold's long-side coin flip about nine times in a hundred; twelve, under
three. If you get there, the first question is still not whether to change the method. It is whether
those trades were inside your plan, which is 12.7. A run of losses that all broke your own rules is
not a run at all, it's one mistake written down ten times.

The practical rule that follows is narrow and it is the only one this section supports. **A run
tells you nothing about your method. It tells you something about your account.** So the response to
a run of losses is a rule about size, decided in advance, which is chapter 10.3. It is not a change
to how you trade.

---

## 12.3 Your results over a short run are mostly chance

Chapter 9.4 records what a coin flip achieved on individual days. On gold, taking the long side:

| | worst tenth of days | typical day | best tenth of days |
|---|---|---|---|
| a random long won | 17% | 42% | 79% |

Same behaviour, same product, no skill involved anywhere, and the outcome runs from one win in six
to four wins in five.

*What produces that spread is a harder question than it looks, and the honest answer changes the
lesson.* The obvious reading is that some days favour longs and some fight them. That reading
doesn't survive its own test. The entries behind the table overlap heavily, so each day contributes
only about two and a half genuinely separate three-hour windows. A simulated market built with *no
day-to-day differences whatsoever* produces a spread of the same width, running from roughly 13% to
roughly 87%. The real spread is if anything slightly narrower than that.

So this table is not evidence that days differ. *It is evidence of how much of a short run is
chance*, which for the purpose of this chapter is the stronger of the two statements, because
chance is certainly there and a day effect would have to be shown.

Then a real setup was tested against the right bar, which is what a coin flip achieved on the same
product, on the same day, taking the same side. Fading a move out of the previous day's area of
business:

| how the day turned out | the fade won | a coin flip won |
|---|---|---|
| it favoured this side | 67.0% | 69.8% |
| it fought this side | 29.4% | 25.5% |

**Read across each row and never down a column.** The rows are sorted by how the coin flip itself
did, so the top row is bound to hold the larger numbers in both columns; that part means nothing at
all. The only comparison that carries information is the one inside a row, and inside a row the fade
is no better than the coin flip.

*The setup was reproducing whatever happened that session and adding nothing.* Where things went
well it won two thirds of the time and felt like a method. Where things went badly it won under a
third and felt like bad luck. The picture on the screen was identical in both rows.

Now read that as psychology rather than as statistics.

**Over a short run a mediocre method feels like mastery and a sound method feels like
incompetence.** You cannot tell the difference from inside the trade, and the confidence you gain
or lose across a week is mostly a report on how the dice fell.

This is the antidote to overconfidence and it's better than being told to stay humble, because it's
specific. After five wins your honest description of what happened is: something worked, and most of
it was probably chance. That's not false modesty. It's what happened to a real setup on real data
when somebody bothered to check.

It cuts the other way too, and people forget this half. **After five losses, most of it was probably
chance as well.** The trader who tears up a working method after a bad week and the trader who
doubles size after a good one are making the identical error in opposite directions.

---

## 12.4 Fear, and the four shapes it takes

Fear rarely announces itself. It arrives wearing the clothes of good judgement, which is why naming
the shapes is more useful than naming the feeling.

*You do not take the setup you planned.* You built the idea in chapter 7, everything confirmed, and
you didn't send the order. The thought at the time was "let me see one more bar". The tell is that
your reason for not entering was not on your list of things that would stop you. *The counter:*
write the invalidation down before you enter, as chapter 7 requires. Then anything that is not on
that list is not a reason.

*You close a winner early.* The trade is going your way, short of target, and you take it. The
thought is "protect the profit". The tell is that nothing you had named in advance as a reason to
get out early has happened. What changed is the number on the screen. *The counter:* if you cannot
hold to a target, do not fight it, use the planned partial exit in chapter 9.7 so that taking
something off is a rule rather than a reaction.

*You hold a loser past the stop.* The thought is "it will come back", and sometimes it does, which
is what makes this the most expensive habit in trading. The tell is that you are now watching a
shorter timeframe than the one you entered on. *The counter:* the stop is not a decision you make
while in the trade. Chapter 10.2 is unambiguous and it's unambiguous for this reason.

*You stop trading after a loss when your plan said to continue.* This is the quiet one, because
it looks like discipline. The tell is that you would have taken the next setup happily an hour
earlier. *The counter:* decide in advance what ends your session. A number of losses, a loss limit,
a time. Anything decided in advance. Standing down because the last one hurt is a reaction, not a
rule.

*And note that 12.1's mechanism does not explain this fourth one.* After a loss you have taken,
that mechanism predicts the opposite: it predicts reaching for the gamble, which is revenge trading
in 12.6. Standing down and doubling down are both common after a loss, and they are not two faces of
one thing. Avoiding a further loss needs no theory. The only point being made here is that it is a
reaction to the last trade rather than a rule you set.

Note what the four have in common. **In every one of them, the thing that changed your mind was not
on the list you wrote before you entered.** That is the test, and you can apply it in real time
because the list is sitting in front of you. "The market changed" won't work as a test: the
market changes every minute of the day. What works is whether it changed in one of the specific ways
you named in advance.

---

## 12.5 Greed, and the four shapes it takes

Greed is easier to spot afterwards and harder to spot during, because it always arrives attached to
a good reason.

*Size above the plan.* The setup looks unusually good, so you take more. The tell is that you worked
out the size from how the trade felt rather than from the stop distance, which reverses the sequence
in chapter 10.1. *The counter:* size is arithmetic from the stop, and confidence is not an input.
Chapter 10.3 records that this system's own confidence grading could not be told apart between its
two lower levels, and your own confidence has never been measured at all.

*Moving the stop away, or taking it off.* The thought is "it just needs a bit more room". The tell
is that the room it needs is exactly the distance to where price is now. *The counter:* a stop moves
when structure moves it, never because of where price sits relative to your entry. Chapter 10.2
lists three places where a stop moves legitimately, all three decided before entry. It allows one
further case and puts two tests on it: you must be able to say in one sentence what the market told
you, and it must be something you would have written down as a warning sign before you opened the
position. Notice that both tests are there to stop you inventing the reason afterwards, which is
exactly what this shape of greed does.

*Chasing after the move has already run.* You watched it go without you and you get in late. The
tell is measurable rather than emotional: from your actual fill, the stop is further away and the
target is closer, so the trade you are taking isn't the trade you analysed. Chapter 10.2 tells you
to recheck the shape from the price you actually got. *The counter:* recheck it. If the answer is
worse than the trade you decided to take, there is no trade. A smaller position in a worse trade is
still a worse trade.

*Adding beyond the plan because it is working.* The tell is that the addition was not in the plan
and the combined stop has not moved. *The counter:* chapter 9.8. Adding is allowed, and it requires
the stop on the whole position to move, or your total risk has quietly grown past what you accepted.

---

## 12.6 Five traps that are neither fear nor greed

The source these were drawn from calls them psychological traps and lists them well. Each one below
adds the mechanism, because knowing why it fires is what lets you catch it.

*Overconfidence after two or three wins.* The mechanism is 12.3: a short run of wins is mostly a
report on chance. What makes it dangerous is that it changes size, and size is the one decision
chapter 10.1 says decides whether you are still here in six months.
*The counter is structural, not mental:* fix the fraction. If size cannot move, overconfidence
can't cost you much.

*Fear of missing out.* The mechanism is that a move in progress is the most visible thing on the
screen and a setup that hasn't triggered is invisible. You aren't comparing two opportunities, you
are comparing something vivid with something abstract. *The counter:* chapter 3 tells you when there
is activity worth trading, and there is more of it than one move. The specific check is chapter
10.2's: from your real entry, is this still the trade you analysed?

*Hope.* Hope is not an emotion here, it is a category error. It is what you have instead of an
invalidation. If you can say in one sentence what would prove the idea wrong, you don't need hope,
and if you can't, you shouldn't be in the trade.
*The counter:* the invalidation is written before entry. Chapter 7.

*Revenge trading.* The mechanism is 12.1 again. A realised loss puts you in the loss domain, and in
the loss domain people prefer the gamble. Trying to make it back immediately isn't irrationality
breaking out, it's the ordinary preference doing what it always does, applied to money you have
already lost. *The counter:* the daily loss limit in chapter 10.4, decided while calm, because it
will be tested when you are not.

*Confirmation bias.* The general version is well known. The version that matters in this manual is
specific and worse. *Chapter 6 gives you a set of markers, and once you hold a position you will
read those markers more generously.* Absorption looks clearer, the sweep looks more like a failure,
the level looks more respected. Every marker in chapter 6 is taught with the conditions under which
it means nothing or means the reverse, and those conditions are exactly the ones you will stop
checking while holding. *The counter:* **decide what would confirm and what would refute before you
look**, which is the whole reason chapter 7 fixes the order. And when you find yourself building a new
reason to stay in a trade, notice that the reason is new.

*One number from that source is not carried into this manual.* It says these drive about ninety
percent of poor trading decisions. Nobody has measured that, here or anywhere, and this manual does
not print numbers that were not measured. The list is good. The percentage is decoration.

---

## 12.7 What to do after a loss

The most important sentence in this section is the one people find hardest to accept.

**Most losses require no response at all.**

A loss taken at a stop you placed properly, on an idea you built in the right order, is not a
mistake, an event, or feedback. It's the cost of the thing you were doing. Chapter 10.3 puts it
plainly: at the rates measured here, three losing trades in a row is an ordinary week.

So the only question after a loss is: **was this inside the plan or outside it?**

*Inside the plan.* The idea was built in chapter 7's order, the stop was where the idea failed, the
size was your fixed fraction, and price went to the stop. **Do nothing.** Do not adjust, do not
review the method, do not change the size of the next trade because of this one. Write one line in
the record and continue. This is the discipline that is genuinely hard, because doing nothing feels
like ignoring information, and the whole of 12.2 exists to show you there was no information in it.

*One thing does change size after losses, and it is not an exception to this.* Chapter 10.3 sets a
level of account loss that switches you to a smaller fraction. That rule is written in advance, it
is measured from the highest your account has been, and it does not ask which trade caused the
damage or whether the trade was any good. So a single loss inside the plan changes nothing here. A
drawdown that reaches the level you set changes your fraction, and it does that whether every loss
was clean or none of them were. **Reacting is what you are avoiding, not resizing.**

*Outside the plan.* Something was different: you entered without the context, the stop went where
you could afford rather than where the idea failed, the size was not your fraction, you moved the
stop, or you took a trade that was not on your list. **This is the only kind of loss that should
change anything**, and what it changes is a rule, not your size and not your confidence. Write down
the specific step that went wrong and what rule would have caught it.

Two more things, both practical.

**Separate the money from the decision, immediately and in writing.** A good decision can lose and
a bad decision can win. Four combinations exist and only one of them is quietly dangerous:

| | you made money | you lost money |
|---|---|---|
| **good decision** | nothing to learn, enjoy it | the ordinary case, do nothing |
| **bad decision** | **the dangerous box** | painful and useful, fix the rule |

The dangerous box is a bad decision that paid. You broke a rule and were rewarded, so the lesson you
absorb is the wrong one, and you absorb it happily and without noticing. **The only defence is to
grade the decision before you look at the outcome**, or at least to write down which box a trade
went in.

**Decide in advance what happens between trades.** Not "calm down", which isn't an instruction.
Something checkable: a fixed number of minutes before the next entry, or a requirement that the next
trade be a setup you had already written down before the loss. A rule you can obey while upset is a
rule that specifies an action, not a state of mind.

---

## 12.8 What to do after a win

This gets its own section deliberately. Most writing treats wins as the pleasant case that needs no
management, and that's where the damage is done, because you aren't looking for problems
while you are happy.

**A win changes nothing about the next trade.** Not the size, not the speed, not the standard. If
you take that sentence seriously you have most of this section.

The three specific dangers, in order of cost.

*Size drifts up.* This is the expensive one, and chapter 10 explains why: your entry decides whether
one trade works, your size decides whether you are still trading in six months. A run of wins is
mostly chance, and chance does not know how large your position is. The counter is a fixed fraction
with no confidence term in it. If you are on chapter 10.3's reduced fraction after a drawdown, the
point at which you go back to the full one is also a level decided in advance. Coming back up is a
rule for the same reason going down was: a win is the worst possible moment to decide it.

*The standard drops.* The next setup gets waved through with fewer conditions met, because you are
running a profit and it feels like a free trade. It's not a free trade. The money is yours now and
it risks exactly the same as any other money.

*The interval shortens.* You take the next one sooner. This is the mechanism of overtrading, and
it is measured, though not on futures traders: among retail stock accounts studied over the 1990s,
the most active fifth substantially underperformed both the market and the less active majority. It
doesn't transfer directly to what you are doing. Nobody has run it on futures traders on these
products, and this manual has not surveyed the literature to see what contradicts it, so take it as
a direction and not as a result about you.
*The counter is the same instrument as the one after a loss, and for the same reason:* a minimum
interval, or a requirement that the next trade be a setup already on your written list before this
one closed. A rule you can obey while pleased, specifying an action rather than a mood.

**And the specific thing to write down after a win: which box in 12.7 it went in.** If you won on a
trade where you moved the stop, or sized up, or entered without the context, that is the dangerous
box and it needs recording precisely because nothing about it feels like it needs recording.

---

## 12.9 Two failures that belong to this manual in particular

Everything above applies to any trader. These two are specific to the way this manual asks you to
trade, and you won't find them in general writing on the subject.

*Your clock shrinks under pressure, and this manual lives or dies on the clock.* Chapter 0 states
the rule that governs everything: describe at the timeframe where the thing happens, decide at the
timeframe where your trade lives, which here is thirty minutes to a few hours. Under stress that
rule breaks in one specific direction. Nobody in drawdown moves to a slower chart. You start
managing a three-hour idea on a one-minute chart, where ordinary noise looks like the idea failing,
and chapter 10.2 has already measured what happens next: on a set of gold signals with stops at
about a third of a normal thirty minute range, half of the ones stopped out were gone within
thirteen minutes.

*The tell is concrete and you can catch it:* **notice which chart you are looking at.** If you
entered on one timeframe and are now watching a faster one, you have changed the trade without
deciding to.

*Boredom is a position-opening force, and the quiet hours are where it is most expensive.* Chapter 3
shows there is real activity outside New York hours, and chapter 10.6 says nobody has measured what
worse fills cost there, which is exactly the combination that punishes a trade taken because nothing
was happening. Profitable trading is repetition of something small, and the brain doesn't enjoy
repetition. Long stretches of the session contain no trade for you.

There is a related one worth naming. *Being flat feels like losing when the market is moving.* It
isn't. Flat is a position, it is the correct one most of the time, and the discomfort it produces is
the same certainty-seeking mechanism from 12.1 pointed at the sidelines.

---

## 12.10 What to write down

A record of your trades is standard advice and usually useless, because people record the wrong
things. A list of entries, exits and profit tells you what already appears in your account
statement.

**Record the process, because the process is the only part you control and the only part where a
small sample teaches you anything.** Results need hundreds of trades before they mean much, and 12.2
is why: at a hundred trades a coin flip still throws a six-loss run more often than not. Process
failures show up on the first occurrence.

For each trade, four lines:

1. **The context you wrote before you looked at any signal.** Chapter 7 requires this anyway.
2. **What would have proved the idea wrong**, in one sentence, written before entry.
3. **Which box it landed in** from the table in 12.7, decided on the decision and not on the money.
4. **Anything you did that was not in the plan**, however small, including the ones that worked.

Then one line for the session as a whole: **what you were feeling and what you did about it.**
Emotional patterns are hard to see day by day and easier to see across a month. You are looking for
sentences that repeat.

**Review the record weekly, not daily.** Daily review turns into results review, and results over a
day are the day, not you.

---

## 12.11 When the problem is not psychology

Three cases where working on your mindset is the wrong response, and where a great deal of effort
gets wasted.

*Your size is too large.* Emotion scales with size, and every problem in this chapter gets harder as
the position grows. If you can't follow your own rules, the first thing to try is not discipline but
halving the position, and then halving it again. **A rule you can follow at one contract and cannot
follow at four is not a discipline problem, it is a sizing problem.** Among people who teach this,
it is the usual answer. Nobody has measured that, here or anywhere.

*The method does not suit you.* Persistent discomfort in a strategy is information about the fit
between the strategy and the person, not only about the person. If holding for three hours is
genuinely intolerable to you, that is worth knowing, and the answer may be a different holding
period rather than more willpower. This manual is written for a specific horizon and it is not the
only one that exists.

*The problem is not in trading.* Sleep, money pressure outside the account, and events in the rest
of your life arrive at the screen with you. A trader who needs this month's profit for something is
not making the same decisions as one who does not, and no amount of process fixes that. The
practical response is smaller size or no trading, and it is a legitimate response rather than a
failure.

---

## 12.12 The short version

- A run of four or five losses is expected. It is not information about your method.
- A run of wins is mostly chance. So is a run of losses.
- You want certainty when ahead and a gamble when behind. Both exits are decided before you enter,
  for that reason.
- Most losses need no response. Only the ones outside your plan change anything, and what they
  change is a rule.
- A win changes nothing about the next trade. Not the size, not the speed, not the standard.
- The dangerous outcome is the bad decision that paid, because it teaches you the wrong thing while
  you are pleased.
- If the reason you are about to act was not on the list you wrote before you entered, stop.
- If you can't follow the rules, cut the size before you work on your mind.

---

## What is established and what is convention

*Measured on our own data:* The base rates in 12.2 (chapter 9.4), the day-by-day spread and the
value-area fade split in 12.3 (chapter 9.4), the thirteen minute median in 12.9 (chapter 10.2), and
the finding in 12.5 that this system's own confidence grading could not distinguish its two lower
levels (chapter 10.3). These are the load-bearing facts in the chapter and they are the reason it is
not a list of opinions.

*And one of them was wrong in this chapter until it was checked.* An earlier version of 12.3 read
the spread in that first table as proof that days differ from one another, and built the section's
whole lesson on it. A simulated market containing no day-to-day differences at all was then put
through the same measurement and produced a spread as wide, so the table cannot show what it was
being used to show. *The correction makes the chapter's point stronger rather than weaker*, since
chance is present for certain and a day effect would have had to be demonstrated. It is recorded
here rather than quietly fixed because a reader who took the old version seriously deserves to know
which sentence moved.

*Arithmetic, not opinion:* The run table in 12.2. It is calculated from the measured base rates,
not observed as a sequence of real trades, and it assumes each trade is independent of the last,
which is a simplification. Real trades taken on the same day are not independent, which makes real
runs longer than the table says, and the table is already uncomfortable. How much longer has not
been measured here.

*Measured, but not here and not on this kind of trader:* Three groups of published research, all
of it on people other than futures day traders on these products, and none of it re-checked for this
manual:

- That people prefer a certain gain and a risky loss, which is 12.1. From experimental work in the
  1970s, repeated many times since.
- That investors sell winners at a higher rate than losers, from studies of real brokerage accounts;
  and that among professional futures traders on the exchange floor, those who held losers longest
  earned the least. The second of those is the closest thing in the literature to your situation.
- That the most active retail stock accounts underperformed, from a study of US households in the
  1990s, which is 12.8. Different market, different instrument, different decade. It is offered as a
  direction, not as a number that applies to you.

*Practitioner knowledge, not research:* The four shapes of fear, the four shapes of greed, the
five traps in 12.6, the process-over-outcome framing, and the advice to grade the decision rather
than the result. These are long-standing practice among experienced traders and trading coaches, and
this manual has not tested any of them. They are here because the mechanisms behind them are sound
and because the counters they suggest are all rules decided in advance, which is the one form of
advice that survives being upset.

*Reasoned from this manual's own structure:* Both failures in 12.9. That the clock shrinks under
pressure is practitioner knowledge; that it collides specifically with this manual's governing rule
about timeframes is an argument, not a measurement. Nobody has measured how often it happens here.

*Not measured, and it matters:* Whether any of the counters in this chapter work. Every one of
them is a rule about behaviour, and none has been tested against what people actually do under
pressure. The honest position is that the ones which specify an action are more likely to survive
than the ones which specify a state of mind, and that is a reason for the way they are written
rather than evidence that they work.

*And the boundary of this whole chapter.* It can help you stop losing money in the ordinary ways.
It cannot make you profitable, because chapter 0 is still true: this manual contains no proven
directional edge. Consistency of process is what is available here. Profitability is not something
this manual is in a position to promise, and a psychology chapter that implied otherwise would be
the least honest page in the book.

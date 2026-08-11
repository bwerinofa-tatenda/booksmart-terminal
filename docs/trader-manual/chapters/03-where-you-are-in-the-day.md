# Chapter 3. Where you are in the day

The same setup is worth taking at one hour of the day and worth ignoring at another. This chapter is
about when there is something to trade.

All times here are New York time, written as ET. The exchange runs on United States time and changes
its clocks on United States dates, so if you are somewhere else, your local equivalent shifts twice a
year. Section 3.11 covers that.

---

## 3.1 The correction this chapter is built on

An earlier version of this manual measured **volume** by hour, found the overnight hours quiet, and
called them dead time. That was wrong, and it was wrong in a way worth understanding, because the
measurement itself was correct.

Volume counts how many contracts changed hands. It tells you how many people are present. **A trader
is not paid for company. A trader is paid for movement.** The right measurement is range: how far
price actually travelled.

Measured on range, several hours the manual dismissed are among the best of the day. The old verdict
has been deleted rather than softened.

---

## 3.2 The trading day

These futures trade nearly around the clock, from 18:00 ET on Sunday to 17:00 ET on Friday.

There is one break each day, from **17:00 to 18:00 ET**. Nothing trades. This matters for two
reasons. If you are holding a position into it, you cannot get out, and the market can reopen at a
different price. And it is a useful check on your own charts: if your platform does not show a gap in
activity at 17:00 ET, its clock is set wrong, and every time-based conclusion you draw from it will
be shifted.

**The reopen deserves its own warning, and it is a gold warning above all.** The first minute back,
18:00 to 18:01 ET, is **gold's widest minute of the entire day**: it travels about four and a half
times a normal minute. And it does that on **less than three times normal volume**, which is very
little for a move that size. An hour of accumulated news is repricing against an almost empty book.

That combination is the worst one for you. The price moves a long way, so a stop can easily be
reached, and there is almost nobody there, so the price you actually get can be far from the price
you asked for. **Do not plan an entry into the reopen, and do not leave a stop sitting where one
unusually wide minute on thin trade can reach it.** If you are holding gold through the break, the
distance you need is the distance a reopen can travel, not the distance a normal minute can.

---

## 3.3 Where the movement actually is

This is the typical amount a half hour moves, by hour of the day. Typical means half of all half
hours moved less and half moved more. **Rebuilt 5 August 2026** over eight weeks, using only the
contract that was actually being traded at the time.

Each cell rests on about fifty half hours, which is enough to see the shape of the day clearly and
not enough to trust a small difference between two neighbouring rows.

| ET hour | ES | GC | NQ |
|---|---|---|---|
| 00:00 | 7.25 | 8.50 | 57.63 |
| 01:00 | 7.38 | 11.80 | 62.88 |
| 02:00 | 8.13 | 11.25 | 64.00 |
| 03:00 | 8.50 | 11.55 | 56.63 |
| 04:00 | 10.50 | 12.10 | 72.75 |
| 05:00 | 8.00 | 9.80 | 51.00 |
| 06:00 | 7.00 | 8.10 | 48.25 |
| 07:00 | 9.25 | 10.55 | 61.00 |
| 08:00 | 11.25 | 14.75 | 76.63 |
| **09:00** | **17.63** | **20.65** | **139.88** |
| **10:00** | **25.75** | **16.30** | **184.25** |
| 11:00 | 17.75 | 13.70 | 123.75 |
| 12:00 | 12.13 | 10.60 | 82.88 |
| 13:00 | 13.50 | 9.30 | 87.38 |
| 14:00 | 11.00 | 8.60 | 72.00 |
| **15:00** | **16.75** | 9.95 | **100.13** |
| 16:00 | 8.25 | 6.90 | 49.00 |
| 17:00 | closed | closed | closed |
| 18:00 | 8.38 | 8.60 | 64.25 |
| 19:00 | 7.13 | 10.10 | 57.63 |
| **20:00** | **11.75** | 14.50 | **97.75** |
| **21:00** | 9.50 | **17.80** | 72.00 |
| 22:00 | 7.38 | 13.10 | 57.63 |
| 23:00 | 7.00 | 9.85 | 58.38 |

Read this table before you read anything else in this chapter. Most of what follows is just pointing
at rows in it.

---

## 3.4 The three periods that matter on every product

**09:00 to 11:00 ET.** The best two hours of the day on ES and NQ by a wide margin, and on gold as a
block rather than hour by hour, since gold's 21:00 hour beats the 10:00 hour on its own. The equity
markets open at 09:30 and the day's positioning gets sorted out.

**15:00 to 16:00 ET.** The last hour before the equity close. Strong on ES and NQ, ordinary on gold.
Business that has to be done by the close gets done here.

**20:00 to 22:00 ET.** The Asian morning, and the strongest window outside New York on every product.
ES moves 11.75 here, which is slightly more than its 14:00 hour in the middle of the New York
afternoon. NQ moves 97.75, which beats its own noon, 13:00 and 14:00 hours outright. Gold peaks at
21:00 with 17.80, its second-best hour of the entire day.

There is also a fourth, quieter window worth knowing. **02:00 to 04:00 ET**, the London morning,
carries steady movement on all three and builds into the New York open rather than fading.

---

## 3.5 Gold does not follow the New York clock

The index products roughly halve outside New York hours. Gold does not.

Look at gold's column again. Its best hour is 09:00 at 20.65. Its second best is **21:00 at 17.80**,
which beats the 10:00 New York volume peak of 16.30. Three of gold's six best hours are outside New
York hours.

Then look at the other end. Gold's quietest hour of the entire day is **16:00 ET, at 6.90**. That is
inside regular trading hours. Its 14:00 hour, in the middle of the New York afternoon, is 8.60,
which sits in the bottom handful of the column alongside the deadest hours of the night.

**So gold's New York afternoon is its deadest period, and its Asian morning is close to its best.**
If you trade gold on a New York schedule, you are working the wrong hours.

This has a practical consequence beyond the timetable, and it is easy to get backwards.

**Between the two sessions**, gold moves about the same amount, so your sense of what counts as a
normal move carries across from day to night. On ES and NQ it does not. A twelve point ES move is
unremarkable at 14:00 and notable at 02:00, and treating them the same will make you take small
overnight moves too seriously and large afternoon moves not seriously enough.

**Between individual hours it is the opposite way round, and gold is the trap.** Its widest hour is
about three times its narrowest, from 6.90 at 16:00 to 20.65 at 09:00.

That spread is not unusual in itself. ES and NQ both vary a little more, closer to four times.
**What makes gold dangerous is that its two session averages are nearly identical, 11.60 against
11.10, so nothing in the session figures warns you that the hours underneath them differ
threefold.** On ES the session averages differ enough that you already adjust without being told. On
gold they do not, so you will not.

So the two session averages are the wrong figures to size a stop from on gold: **use the hourly
table in 3.3.** A stop that is comfortable in gold's New York afternoon is about two thirds of a
typical range in its strongest overnight hours, which is the geometry chapter 10.2 shows being stopped
out within minutes.

---

## 3.6 The cost of trading the quiet hours

The opportunity overnight is real. The cost is higher, and this manual will not pretend otherwise.

Fewer people are trading, so fewer orders are resting. **This has now been measured, and the answer
is not the one most traders expect.**

**The gap between the buying price and the selling price barely changes on ES.** It is one tick
almost all the time, day or night: 1.02 ticks in the New York afternoon against 1.18 overnight. In
money, trading overnight costs you about **two hundredths** of your risk more than trading in the
afternoon. Set against the extra opportunity measured earlier in this chapter, that is nothing.

**What collapses overnight is not the price, it is the quantity.** In the New York afternoon about
**44 ES contracts** are waiting at the best price. Overnight, about **9**. Your first few contracts
cost you the same as they would at noon. Everything after that has to reach for worse prices, and
**how much worse has never been measured.**

**So the rule is about size, not about staying away.** If you trade one or two contracts, the quiet
hours cost you almost nothing extra and the opportunity is real. If you trade ten or twenty, the
overnight book cannot fill you in one go, and the cost becomes something nobody has measured. Use
patient orders rather than urgent ones wherever the trade allows.

**And watch what your own sizing rule does to you here, because it works against this.** chapter 10 tells
you to place the stop outside normal movement and then risk a fixed fraction. Overnight on ES and NQ
normal movement roughly halves, so the stop halves, so the same fixed fraction hands you about
**twice** the contracts. Into a book holding about a fifth of the size. That doubling is what to cut.
It is not a reason to avoid these hours, and it is a reason to work out your size deliberately rather
than letting the arithmetic hand it to you.

**Gold and NQ behave differently and NQ deserves a separate warning.** NQ is never a one-tick market.
It is about two and a half ticks wide in the afternoon and close to six overnight, with only about two
contracts waiting at the best price at any hour. If your sense of what a spread costs comes from ES,
NQ will surprise you by a factor of several, and it does so worst in exactly the hours where the
opportunity looks best.

The point of this chapter is that the movement is there. It is not a claim that the money is equally
easy to take.

---

## 3.7 What each session does

**Asia, roughly 18:00 to 03:00 ET.** Gold is genuinely active here, particularly from 20:00. The
index products are quieter but not still. Moves that begin here often reflect news from the previous
United States session being digested rather than anything new.

**London, roughly 03:00 to 09:00 ET.** Steady on everything. European participants position ahead of
the United States day. This session builds towards the New York open rather than resolving on its
own.

**New York, 09:30 to 16:00 ET.** The largest participation and the largest moves on the index
products. The first ninety minutes and the last hour carry most of it. The middle of the afternoon is
noticeably slower than both, on every product.

### How a session opens tells you something about the rest of it

Opens come in a small number of shapes. Knowing them is useful mainly because it tells you **how much
to trust the first move**, which is the question everybody gets wrong.

**It opens and drives.** Price goes one direction from the first minute and does not come back. This
is the most committed open there is, and it is the one most likely to produce a day that trends all
the way. The problem is that it never offers you a comfortable entry, and waiting for one means
missing it.

**It opens, tests one side, then drives the other way.** Price probes in one direction, finds nobody,
and turns. The probe was doing a job: it was asking whether anyone was there. The useful part is that
the failed probe leaves an obvious place to put a stop, which most opens do not.

**It opens and keeps rejecting both sides.** Push one way, come back, push the other, come back.
Nothing sticks. This is the ordinary rotating day, and it is the most common of the four.

**It opens and does nothing.** Small range, light volume, no real attempt either way. Usually a quiet
day, and often the beginning of a range that lasts for hours.

**Do not turn this into a rule about the open, and be careful how you count.** Three of the four
shapes reverse or go nowhere, but that is a count of shapes and not a statement about how often each
happens. The third shape is the most common of the four on its own, so the count tells you nothing
about the odds.

**This has been tested here, in its crude form, and it did not survive.** The question asked was
whether the first five minutes of the New York cash session reverse by 10:30 ET. Both index products
leaned towards reversal, ES at 58% and NQ at 56%, and both leaned by less than their own margin of
error, which was about 10 points either way. So the honest reading is that the open is the most
violent part of the day, which is measured, and **not** that the open is a trap, which is not.

**One pattern from the operator's own records, and it is one day.** On a single recorded morning in
gold, a move that began shortly before the New York equity open reversed, and the move worth trading
arrived about ten to fifteen minutes after it, once a direction had been chosen. In New York time that
is a move starting around 09:00, reversing through 09:30, and resolving from about 09:40. That is the
second shape with a clock attached.

Treat it as one observation and nothing more. It is one day, on one product, read from a five minute
chart, and the move it produced was over in twenty minutes, which is shorter than the trades this
manual is about. **It has not been measured**, and it is specific enough to be worth measuring. It is
not something to trade from as it stands, and checking it by eye against your own days is how the
fourteen windows in 3.12 came to be believed in the first place.

---

## 3.8 What carries from one session into the next

A move made overnight does one of two things when New York arrives. It continues, or it gets
reversed.

This is the most important timing question in the chapter for anyone holding a position, because it
decides whether an overnight trade is held through the open or closed into it.

**This has now been measured, and the answer is that the overnight move on its own tells you
nothing.**

Across 82 days on ES and gold and 76 on NQ, comparing the overnight move with the New York session
that followed:

| | overnight move continued | what pure chance gives | correlation |
|---|---|---|---|
| ES | 56.1% | 51.9% | +0.07 |
| GC | 39.0% | 49.3% | −0.18 |
| NQ | 52.6% | 51.6% | +0.08 |

Every one of those differences sits inside its own margin of error. Gold leans towards reversing and
ES leans towards continuing, and **neither lean is big enough to be distinguishable from luck** in
this much data.

**One thing in that table is worth understanding, because it is a trap you will meet again.** The
"what pure chance gives" column is not 50%. During this period the market rose on most days, so
"overnight up followed by New York up" happened often simply because **both** were usually up. If you
compared the raw continuation rate against 50% you would announce a strong ES effect that is really
just a rising market. **Whenever you count how often two things agree, work out how often they would
agree by accident first.**

**What this does not say.** It does not say overnight moves are meaningless. It says the *direction*
of the overnight move, taken alone, does not predict the day. Something else is doing the work: where
the move stopped, what level it left behind, whether it was accepted. This measurement tested
the crudest possible version of the question and the crude version failed.

The working practice among traders remains that a move made on thin overnight participation is more
easily reversed than one made on heavy participation, so overnight moves are treated as provisional
until New York confirms them. **That practice is untouched by this result**, because it conditions on
something the measurement did not look at.

What you can do meanwhile is watch what happens in the first thirty minutes after 09:30. If the
overnight direction continues once the larger participants arrive, it has been confirmed by the
people who can actually sustain it. If it stalls or reverses immediately, the overnight move was made
by people who are no longer setting the price.

---

## 3.9 The week

Where you are in the week changes what a move is likely to mean, and this manual has less to offer
here than it would like.

The general practice among traders is that the early part of the week establishes a range and the
later part resolves it, and that Friday afternoons often unwind positions rather than establish new
ones. Two specific claims that appeared in earlier drafts have been checked and cut back. Friday was
said to move much less than other days. What we measure is that the size of that difference is not
supported: gold is mildly quieter on a Friday and ES is not quieter at all, so it is not something to
change your trading for. The claim about how volume distributes across weekdays could not be settled
at all, because our record of some periods is incomplete in a way that fakes the answer.

So this section is deliberately short. What is left is worth keeping: **note where you are in the
week, and be aware that a level which has held all week is being watched by far more people on
Thursday than it was on Monday.** The longer something holds, the more traders are positioned for it
to keep holding, which is the condition under which it breaks.

---

## 3.10 Scheduled events

These are the times when the market moves for a reason that has nothing to do with anything in
chapter 2 or chapter 6. Structure stops working. Every marker becomes unreliable, in both directions at once.

**08:30 ET.** Most United States economic releases. Frequently the largest move of the day, and it
arrives before the equity open.

**08:20 ET.** Gold's own floor session opens. Gold's 08:00 hour is already its fourth strongest, and
two things inside it explain that: this open, and the 08:30 releases above, which move gold harder
than they move the index products.

**09:30 ET.** Equity markets open. The single most reliable increase in activity in the day.

**13:30 ET.** Gold settlement, and it is much larger than its description here used to suggest. The
single minute before it trades **more than nine times a normal gold minute**, the biggest minute of
gold's day. Prices around here are used as reference by people who are not trading directionally,
which makes the behaviour different from the rest of the afternoon.

**14:00 ET.** Central bank announcements, on the days they happen.

**16:00 ET.** Equity close, and the settlement that comes just before it. See below, because the
timing here catches people out.

### The settlement minute

Every one of the three products has one, and it is the largest volume minute of that product's day.
The exchange decides the official daily price from trades in the last thirty seconds before a fixed
time, so an enormous amount of business is compressed into a single minute.

| product | the minute | how much trades | how far price travels |
|---|---|---|---|
| ES | 15:59 to 16:00 ET | **63×** a normal minute | 5.2× a normal minute |
| NQ | 15:59 to 16:00 ET | **24×** | 3.5× |
| gold | 13:29 to 13:30 ET | **9×** | 1.7× |

**This is not an average pulled up by a few wild days.** On ES, the quietest of the days measured
still traded more than thirty seven thousand contracts in that one minute. There is no day without
it.

**Three things follow, and none of them is a direction.**

**The timing is the part people get wrong.** The busy quarter hour is the one that **ends** at 16:00,
not the one that starts there. Arrive at 16:00 and you have missed it: the quarter hour after the
close carries about a third of the business of the quarter hour before it.

**Size without movement is not opportunity.** ES trades sixty three times a normal minute to travel
about five times a normal minute's distance. Per contract changing hands, that is roughly one twelfth
of the value a normal minute gives you. It is a transfer of position between large participants, not
a move you can join.

**Your stop is the real exposure.** A stop resting inside that minute's range is far more likely to
be taken out there than anywhere else in the day, and for a reason that has nothing to do with
whether your idea was right. Either be flat before it, or place the stop outside the reach of a
minute that moves five times normal.

The rule for all of them is the same. **Either be in position before the event with a plan for both
directions, or be flat and wait.** Entering during one of these is not trading a structure. It is
guessing, on the one occasion when the market is least likely to respect anything you have learned.

---

## 3.11 Two clock problems

**Daylight saving.** The exchange changes its clocks on United States dates. Most other countries
change on different dates, or not at all. So for a few weeks each year, the exchange day starts an
hour earlier or later in your local time than it did the week before. Anchor your routine to the
exchange clock, not to your own, and check the offset twice a year.

**Contract rolls.** These contracts expire. Trading moves to the next one, and the changeover is not
always clean. For a period the old contract still shows prices while the real activity has moved on,
so a chart can look calm while the market it claims to show has left. Know which contract is the
active one before you trust anything on your screen. chapter 10 covers what to do about it.

---

## 3.12 What was removed from this chapter

The earlier version of the manual carried a set of fourteen time windows described as the important
periods of the day, each with a weighting for how significant it was.

Those windows were drawn by eye from experience and were never tested. When they were finally tested,
most of them did not select anything at all, and the window carrying the highest weighting turned out
to be among the weaker periods on ES. Its stated justification was also about three hours off from
what actually happens.

**They have been removed rather than adjusted.** All fourteen came from the same source, so fixing
the worst of them would have left the rest resting on nothing. The table in 3.3 replaces them.

This is worth saying plainly because the same reasoning applies to anything else in this manual that
arrived by eye rather than by measurement. Being drawn from long experience is a reason to test
something. It is not a substitute for testing it.

---

## What is established and what is convention

**Measured on our own data:** the whole of the table in 3.3, and everything derived from it in 3.4
and 3.5. Three months of data through August 2026, using only periods where our record is
essentially complete. These are descriptive measurements of how far price moves. They say nothing
about direction, and nothing here tells you which way to trade.

One limitation to hold. Three months is a single set of market conditions. The comparisons between
hours should survive a change in conditions. The exact point values will not, and should be measured
again before they are relied on in a very different market.

**Tested and found nothing:** whether the overnight move predicts the New York session that follows
(3.8). Measured against a chance baseline that accounts for the period's drift, all three products
sit inside their margin of error.

**Convention, not measured here:** the session descriptions in 3.7, the week guidance in 3.9, and the
overnight-moves-are-provisional practice in 3.8, which the measurement does not contradict, because it
conditions on participation and the measurement did not.

**Also convention, and newly added:** the four opening shapes in 3.7. These come from the auction
market tradition, where they are known as open types, and they organise the first hour usefully. They
have not been tested here. The claim attached to them, that a move starting shortly before the New
York equity open tends to reverse and the tradeable move arrives shortly after, rests on **one
recorded day, on gold**. It is written down because it is precise enough to measure, not because it is
supported.

**Tested and found nothing, and it belongs next to the paragraph above:** whether the first five
minutes of the New York cash session reverse by 10:30. ES 58% and NQ 56%, both inside a margin of
error of about 10 points. This is why 3.7 says the open is violent and does not say the open is a
trap.

**Facts about how the exchange operates:** the trading hours, the break, the event times, and the
roll and daylight saving problems in 3.11.

**Removed as unsupported:** the fourteen windows and their weightings, the claim that London accounts
for a large share of activity, and the size of the claimed Friday effect.

**Also measured on our own data:** the spread and best-price size figures in 3.6, from three days of
recorded quotes.

**Not measured, and it is the limit on 3.6:** what happens to your price once your order is bigger
than the size showing at the best price. The measurement covers the first contract, not the tenth.
**No record of actual fills exists**, so this cannot be worked out backwards. It would have to be
recorded from here on.

**Next to be measured:** the pre-open pattern in 3.7. It is the one claim in this chapter that is
precise, unmeasured, and answerable from data we already hold.

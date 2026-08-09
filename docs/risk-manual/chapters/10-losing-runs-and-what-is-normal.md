# Chapter 10. Losing runs and what is normal

Chapter 7 (The size of one day) described the shape of a losing run and then admitted, in its own
foot block, that it had said nothing about how often one happens. **This chapter supplies the
frequency.** It also explains why the frequency is worth less than a reader wants it to be, and that
second job is the more important of the two.

**A losing run is a number of trades in a row that all reached their stop.** Nothing more. It is not
a state, it is not a signal, and it is not evidence about your method until it is far longer than
anything in this chapter.

---

## 10.1 Why this chapter exists at all

A rule survives a losing run only if you follow it during one. Chapters 6 and 7 built a rule that
shrinks as you lose, and shrinking is easy to accept in advance and hard to accept on the day.

**The defence against that is not discipline. It is expectation.** A run of five losses that you
expected is an inconvenience. The same run, unexpected, is evidence that something has broken, and a
trader who believes something has broken will change something.

So this chapter puts numbers on what ordinary looks like. **Read it before you need it**, because
the moment you need it is the moment you will not believe it.

---

## 10.2 What a run costs is already answered

Chapter 7 section 7.3 measured the cost. Each maximally bad day takes a little under half of whatever
distance to the floor you had at the start of it, and three of them leave you about a seventh of what
you began with. That arithmetic is not repeated here.

**What chapter 7 could not tell you is how often that happens**, because the cost of a run and the
frequency of a run are different questions and only the first one is arithmetic. The second needs a
win rate, and nobody measured yours.

So this chapter does what chapter 6 (The size of one position) does with the same problem. **It
sweeps the win rate instead of choosing one**, and you read the column that matches what you can
actually do. If you do not know, read the worst column.

---

## 10.3 How often a run of a given length arrives

Two horizons, because the answer depends heavily on how long you look. Three trades a day is the
ceiling chapter 7 set, so the short horizon below is twenty-one trades, which is seven trading days,
and the long one is ninety-nine trades, which is thirty-three.

**Read the horizons as trade counts and not as a length of evaluation.** Nobody has measured how long
an evaluation takes, and the model chapters 6 and 11 run on gives each phase far more trades than
ninety-nine. **A longer campaign produces longer runs**, so if you trade past the long horizon, read
the next row down rather than the row you started on.

**Chance of seeing at least one run of this length, over twenty-one trades.**

| run of losses | at a 40 percent win rate | at 50 percent | at 60 percent | at 70 percent |
|---|---|---|---|---|
| three | 94% | 80% | 58% | 32% |
| four | 74% | 50% | 26% | 10% |
| five | 50% | 26% | 11% | 3% |
| six | 31% | 13% | 4% | 1% |
| seven | 18% | 6% | 2% | under 1% |

**Chance of seeing at least one run of this length, over ninety-nine trades.**

| run of losses | at a 40 percent win rate | at 50 percent | at 60 percent | at 70 percent |
|---|---|---|---|---|
| three | almost certain | almost certain | 99% | 86% |
| four | almost certain | 97% | 80% | 43% |
| five | 97% | 81% | 46% | 15% |
| six | 87% | 54% | 21% | 5% |
| seven | 69% | 31% | 9% | 1% |
| eight | 49% | 17% | 4% | under 1% |

**Read the two tables against each other and the point of the chapter appears.** A run of five is a
one-in-four event over twenty-one trades at a 50 percent win rate, and it is the more likely outcome
than not over ninety-nine. **The same run is remarkable at one horizon and expected at the other**,
and nothing about your trading changed between the two readings.

**The single most useful line.** At a 50 percent win rate, over ninety-nine trades, the longest losing
run you should expect is about six. At 60 percent it is about five, and at 40 percent it is about
eight. **Those are the typical outcomes, not the bad ones.**

**Those three figures grow with the horizon and they do not stop growing.** Over a campaign several
times longer, the expected longest run is longer again. Write down the number for the horizon you are
actually going to trade, not the number for the horizon that happens to be printed here.

---

## 10.4 The measured number, and what it is a number of

This manual has a measured win rate and it is important that you read it for what it is, because it
is easy to read it for much more than it is.

| | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| share of **long** trades that resolved as a win | 44.0% | 45.5% | 45.5% |

**Read the word long in that row, because everything below follows from it.** The study opened a long
position on a fixed clock grid with no selection at all, put both barriers at the same distance, which
is the noise floor chapter 4 (The stop is a measurement) measured, and recorded which barrier price
reached first. **The barriers are symmetric, so the same study read from the other side gives the
short trade the rest**: 56.0 percent, 54.5 percent and 54.5 percent.

**That pair is not an edge and it is not a no-edge baseline either.** Somebody who took every trade in
both directions would win half of them by construction, because one side's loss is the other side's
win. What the split measures is that the sample period fell. Chapters 4 and 5 both say so about the
same window. **A number that only reports which way the market went is not a statement about your
method.**

**Two further conditions decide the figure and you should know them.** A trade was given three hours
to reach a barrier, and a trade that reached neither inside that time was dropped from the sample
rather than counted as anything. So the row is the resolution rate of the trades that resolved, over a
three-hour horizon, on the long side, in a period that fell.

**What survives all of that is still the useful part.** No study in this project measures the win rate
of any method, so you have no measured reason to believe your own rate is high. **A reader who has not
yet shown an edge should read the 40 and 50 percent columns above and no others.** That instruction
does not rest on the row in this table. It rests on the absence of any measurement at all, which is a
stronger reason and an uncomfortable one.

---

## 10.5 From runs of trades to runs of days

The day is the unit the firm resets, so the run that matters to your account is a run of days rather
than a run of trades.

**A maximally bad day** is chapter 7's term for the worst day the rule's arithmetic produces, which is
three losses that each close at their stop. Three losses in a row inside one day is exactly that day.

| | at a 40 percent win rate | at 50 percent | at 60 percent | at 70 percent |
|---|---|---|---|---|
| a maximally bad day happens about | one day in five | one day in eight | one day in sixteen | one day in thirty-seven |
| two of them in a row, over thirty-three days | 73% | 37% | 12% | 2% |
| three in a row, over thirty-three days | 22% | 5% | under 1% | under 1% |

**Chapter 7 said that three maximally bad days in a row leave you about a seventh of your distance to
the floor.** This table says how often to expect that. At a 50 percent win rate it is about one
thirty-three-day stretch in twenty. At 40 percent it is about one in five.

**Read the middle row rather than the bottom one.** Two bad days in a row is the event that actually
happens, and it costs you about three quarters of your distance to the floor. It arrives in more than
a third of thirty-three-day stretches at a 50 percent win rate. **A trader who has not planned for it
has not planned for the ordinary case.**

**One thing worth naming about the top row.** A whole bad day needs three losses together, so its
frequency moves with the cube of the loss rate. That is why a single bad day becomes roughly half as
common between a 50 and a 60 percent win rate. **It is not a reason to think the day level improves
faster than the trade level does.** A long run of trades is a longer chain of the same losses and it
improves faster still, so the deepest rows of the tables above are the most sensitive rows in the
chapter.

---

## 10.6 Every number above is too kind, and the direction is certain

The tables treat each trade as independent of the one before it. **Real trades are not**, and this is
the largest single limit on the chapter.

**Where the dependence comes from.** Entries taken close together in time overlap the same stretch of
market. A trend that ends your first trade is often still running when you take your second. The
effect is a real feature of the data and its direction is not in doubt.

**Its size is not measured and this manual has already been wrong about it once.** An earlier attempt
attributed the clustering to a day effect, and a control refuted that reading. What survived is
narrower: the overlap exists, it makes long runs more likely than independence predicts, and nobody
has put a number on how much more likely.

**So treat every figure above as a lower bound.** The true chance of a long run is higher than the
table says, on every row, at every win rate. **A declared gap that runs entirely in one direction is
still usable**, which is why the chapter keeps the tables rather than withdrawing them. You cannot
correct the numbers. You can know which way they are wrong.

---

## 10.7 What a run can never tell you

This is the section the chapter exists for, and it is the one that refuses to give you what you want.

**No arithmetic here can tell you whether a losing run means your method stopped working.** The
tables give you the chance of a run given a win rate. The question you will actually be asking runs
the other way, and answering it needs a sample you will not have.

**Consider what it would take.** To separate a 45 percent method from a 55 percent one with any
confidence, you need several hundred trades. At three trades a day that is many months. **Your
evaluation will finish or fail long before the sample exists.**

**So the honest position is this.** Inside an evaluation, a losing run is not evidence. It is weather.
You will pass or fail before you learn anything from it, and any conclusion you draw from twelve
trades is a story you told yourself.

**The one thing a run does tell you is whether you followed the rule**, and that is a question you can
answer from your own log with no statistics at all. Chapter 15 (The desk protocol) records the fields
that make it answerable.

**Read the previous paragraph as the whole point of this chapter.** Runs are not a measurement of your
method. They are a test of your adherence, and adherence is the only thing in the pair that you
control.

---

## 10.8 What to do with all of this

These are steps rather than argument, so they are written as steps.

1. **Write down the longest run you expect, before you start.** Use the worst column.
2. **When that run arrives, change nothing.** It arrived on schedule.
3. **Count two bad days in a row as ordinary.** More than a third of long stretches contain one.
4. **Never read a run as evidence about your method.** The sample is far too small.
5. **After a run, check your log for rule breaks.** That question has an answer.

---

## What is established and what is not

**Arithmetic:** every figure in sections 10.3 and 10.5. Each is the exact chance of a run of a given
length in a given number of independent trials, computed rather than simulated. **The arithmetic
carries an assumed win rate**, which is why every table sweeps four of them instead of printing one.

**A check on that arithmetic.** The same computation reproduces the run table published in the first
version of this manual, to the last percentage point, at both win rates that version printed. The
method is old and it is not in question. What changed is that this version reports all three products
and four win rates rather than gold at one.

**Measured:** the three win rates in section 10.4. About 384 trades on the S&P index, 1,379 on gold
and 402 on the Nasdaq index, on front-month data, from the same study that produced the draw
distributions in chapter 5 (What the account actually watches). **Entries were taken in regular
trading hours. Resolution was not restricted to them**, so a trade entered late in the session could
resolve after the close.

**Read the measured number with its method attached, and the method has four parts.** The entries were
taken on a clock rather than chosen. Both barriers sat at the measured noise floor. The trade was
given three hours and dropped if it reached neither barrier. **And the row is the long side only**, so
the short side is the remainder and the pair sums to the whole by construction.

**What that makes it.** A statement about which way the sample period went, not about anybody's win
rate, and not a no-edge baseline. **The manual would rather print a number with an awkward definition
than print no number and let a reader assume one**, but the definition has to be printed with it, and
an earlier draft of this chapter printed a cleaner one that the study does not support.

**Not measured, and it matters:** the size of the dependence between consecutive trades. Section 10.6
states the direction with confidence and the magnitude not at all. Every figure in this chapter is a
lower bound because of it.

**Not measured, and it matters more:** your win rate. This is the same gap chapter 6 declared and no
chapter closes it. Section 10.7 argues that you cannot close it inside an evaluation either, which is
a conclusion rather than an excuse.

**Reasoned, carrying no numbers:** the argument in section 10.7 that a run is a test of adherence
rather than of method, and the argument in section 10.1 that expectation rather than discipline is
what carries a reader through a run. Judge both as arguments.

**What this chapter deliberately leaves out.** Every money amount, every lot size and every firm
constant. It also leaves out any threshold at which a run becomes a reason to stop, because section
10.7 argues that no such threshold can be computed from the data available.

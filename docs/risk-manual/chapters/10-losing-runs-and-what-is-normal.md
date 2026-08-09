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
ceiling chapter 7 set, so a week and a half is about twenty trades and seven weeks is about a
hundred.

**Chance of seeing at least one run of this length, over about a week and a half.**

| run of losses | at a 40 percent win rate | at 50 percent | at 60 percent | at 70 percent |
|---|---|---|---|---|
| three | 94% | 80% | 58% | 32% |
| four | 74% | 50% | 26% | 10% |
| five | 50% | 26% | 11% | 3% |
| six | 31% | 13% | 4% | 1% |
| seven | 18% | 6% | 2% | under 1% |

**Chance of seeing at least one run of this length, over about seven weeks.**

| run of losses | at a 40 percent win rate | at 50 percent | at 60 percent | at 70 percent |
|---|---|---|---|---|
| three | almost certain | almost certain | 99% | 86% |
| four | almost certain | 97% | 80% | 43% |
| five | 97% | 81% | 46% | 15% |
| six | 87% | 54% | 21% | 5% |
| seven | 69% | 31% | 9% | 1% |
| eight | 49% | 17% | 4% | under 1% |

**Read the two tables against each other and the point of the chapter appears.** A run of five is a
one-in-four event over a week and a half at a 50 percent win rate, and it is the more likely outcome
than not over seven weeks. **The same run is remarkable at one horizon and expected at the other**,
and nothing about your trading changed between the two readings.

**The single most useful line.** At a 50 percent win rate, over the length of an evaluation, the
longest losing run you should expect is about six. At 60 percent it is about five, and at 40 percent
it is about eight. **Those are the typical outcomes, not the bad ones.**

---

## 10.4 The measured number, and what it is a number of

This manual has a measured win rate and it is important that you read it for what it is.

| | the S&P index | gold | the Nasdaq index |
|---|---|---|---|
| share of trades that resolved as a win | 44.0% | 45.5% | 45.5% |

**Now the label, and it changes everything.** Those trades were opened on a fixed clock grid with no
selection at all, and both barriers were set at the same distance, which is the noise floor chapter 4
(The stop is a measurement) measured. So the figure answers one narrow question: **starting at an
arbitrary moment, how often does price travel one noise floor in your favour before it travels one
against you.**

**That is the closest thing this project has to a no-edge baseline.** It is not the win rate of a
method, because no method chose those entries. It is what the market gives away to somebody who takes
everything.

**So read it as a floor under the tables above rather than as a row in them.** It sits between the 40
and the 50 percent columns, and those two columns are therefore the honest answer to the question
"what do runs look like if I turn out to have no edge at all". **A reader who has not yet shown an
edge should read those two columns and no others.**

**And note what the three products do here, because it is unusual.** They agree to within a point and
a half on samples of very different sizes. Almost every other table in this manual has the three
products disagreeing, sometimes changing their order between rows. This one does not, and a result
that reproduces on three different markets is worth more than a larger result on one.

---

## 10.5 From runs of trades to runs of days

The day is the unit the firm resets, so the run that matters to your account is a run of days rather
than a run of trades.

**A maximally bad day** is chapter 7's term for the worst day the rule's arithmetic produces, which is
three losses that each close at their stop. Three losses in a row inside one day is exactly that day.

| | at a 40 percent win rate | at 50 percent | at 60 percent | at 70 percent |
|---|---|---|---|---|
| a maximally bad day happens about | one day in five | one day in eight | one day in sixteen | one day in thirty-seven |
| two of them in a row, over seven weeks | 73% | 37% | 12% | 2% |
| three in a row, over seven weeks | 22% | 5% | under 1% | under 1% |

**Chapter 7 said that three maximally bad days in a row leave you about a seventh of your distance to
the floor.** This table says how often to expect that. At a 50 percent win rate it is about one
evaluation in twenty. At 40 percent it is about one in five.

**Read the middle row rather than the bottom one.** Two bad days in a row is the event that actually
happens, and it costs you about three quarters of your distance to the floor. It arrives in more than
a third of evaluations at a 50 percent win rate. **A trader who has not planned for it has not
planned for the ordinary case.**

**One asymmetry is worth naming.** The rows get much better as the win rate rises, far faster than the
trade-level tables do. A whole bad day needs three losses together, so its frequency moves with the
cube of the loss rate. **Small improvements in your win rate buy you much more at the day level than
at the trade level**, and the day level is the one the firm reads.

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
table says, on every row, at every win rate. **This is the one place in the manual where a declared
gap runs entirely in one direction**, which makes it usable even though it is unmeasured. You cannot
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
3. **Count two bad days in a row as ordinary.** More than a third of evaluations contain one.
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
and 402 on the Nasdaq index, in regular trading hours on front-month data, from the same study that
produced the draw distributions in chapter 5 (What the account actually watches).

**Read the measured number with its method attached.** Those entries were taken on a clock rather than
chosen, with both barriers at the measured noise floor. It is a no-edge baseline and it is not
anybody's win rate. **The manual would rather print a number with an awkward definition than print no
number and let a reader assume one.**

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

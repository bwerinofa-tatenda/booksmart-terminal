# A contract that nobody was trading is inside most of this manual's measurements. 2026-08-05

## What happened

While reading the operator's own trading screenshots I compared the gold bar volumes visible on his
charts against the volume table I had published an hour earlier. His were several times larger. That
did not fit, so I checked the database instead of explaining the difference away.

The bar history in this system holds one contract per product. For gold it holds two, GCM6 and GCQ6.
The dates are the problem.

| product | first bar in the database | date it actually started carrying volume |
|---|---|---|
| ESU6 | 2026-02-12 | **2026-06-15** |
| NQU6 | 2026-02-13 | **2026-06-15** |
| GCQ6 | 2026-03-04 | **2026-06-04** (GCM6 was the front month until 2026-06-03) |

Before those dates, ESU6 and NQU6 traded **one to nine contracts per day.** Not thousands. Single
digits. They were the deferred contract, listed but not used, and the front month at the time is not
in the database at all. Gold is less extreme but the same shape: GCQ6 was the back month for the
first three months of its record.

Every study in this manual that pooled the full available history therefore mixed a heavily traded
contract with one that almost nobody was trading.

---

## How much is contaminated

| product | bars from before the roll | their average five minute volume | after the roll |
|---|---|---|---|
| ES | 742 of 8,961 (8%) | **53** | 4,708 |
| NQ | 782 of 9,127 (9%) | **40** | 1,917 |
| GC | 4,850 of 12,694 (**38%**) | 227 | 392 |

The share looks small for ES and NQ. It is not, because those bars do not sit randomly in the
distribution. They sit at the bottom of it, so they drag every median down, and they drag it down
hardest in the quiet hours where the front-month sample is thinnest.

---

## What it changed, measured

### 1. The volume study, published today, is wrong and has been rebuilt

C-082 said heavy volume is about **twice** the typical bar for that hour, with the same multiple on
all three products. On front-month data only:

| product | published today | corrected | range across hours |
|---|---|---|---|
| ES | 1.94x | **1.67x** | 1.38 to 2.93 |
| GC | 1.97x | **1.80x** | 1.51 to 2.04 |
| NQ | 1.93x | **1.63x** | 1.32 to 2.73 |

Every number in the reference table changed, some by a factor of two. Gold at 09:00 New York has a
typical five minute bar of **833 contracts**, not the 460 I published.

**One part of the finding survived and got stronger.** The claim that a fixed contract count is not a
threshold is now sharper: on clean data the operator's 500 selects **2.5%** of gold bars at 00:00 ET
and **81.5%** at 10:00 ET. That is a 33 times swing, not the 22 times I reported.

**One part got weaker and it is the part I had called the strongest result.** The three products no
longer give the same multiple to two decimal places. They give 1.63, 1.67 and 1.80, and the multiple
is not flat across the day: it is around 1.4 in the busy hours and closer to 2.0 in the quiet ones,
which is a real pattern I had smoothed over by pooling.

The corrected numbers are in `volume-thresholds-2026-08-05.md`, which has been rewritten, and in the
manual at 6.1 and 6.15.

### 2. The stop floors are contaminated, and they are far more load-bearing

C-053's floors set every stop in the manual, gate every trade through the reward-to-risk check, and
were used as the stop size in C-055, C-058, C-059 and C-081. They are the typical thirty minute
range. Measured separately on the two contracts:

| product and session | published floor | back-month bars | **front-month bars** |
|---|---|---|---|
| ES, New York hours | 17.75 | 25.75 | **14.75** |
| ES, outside | 9.00 | 13.25 | **8.50** |
| GC, New York hours | 11.80 | 15.40 | **12.35** |
| GC, outside | 11.30 | 11.60 | **11.10** |
| NQ, New York hours | 119.50 | 167.75 | **97.00** |
| NQ, outside | 65.00 | 87.00 | **62.50** |

**The back-month bars have much wider ranges than the front-month ones**, which is what you would
expect: a contract with almost no trade in it prints sparsely and jumps between prints. Mixing them
in pushed the floors up.

The effect on ES and NQ is large. The published New York floor is **20% too wide on ES** and **23%
too wide on NQ**. Gold is close, and its New York floor is if anything slightly too narrow.

**This is not a small technical correction.** A floor that is 20% too wide makes every stop 20%
wider, which makes every reward-to-risk calculation worse, which means the manual has been telling
the trader to skip trades that would have passed. It is conservative in the safe direction, and it is
still wrong.

---

## What is affected and has not been re-measured

Everything below used the same pooled history. None of it has been re-run.

- **C-055**, the random-entry baseline that every claim in this manual is judged against, at 42% to
  1R. It used the contaminated floors as its stop and target, on a sample that includes untradeable
  days.
- **C-058**, the absorption and sweep test. Its gold events span 23 days; how many fall before
  2026-06-04 is unchecked.
- **C-059**, scale-out against all-out.
- **C-081**, the day-type study committed earlier today. Its ES and NQ anchors start 2026-06-04 and
  its gold anchors 2026-05-19, so the first days of each are pre-roll.
- **C-023**, the five minute noise band.
- **chapter 3.3's hourly range figures**, including the gold result that 21:00 out-ranges the New York
  afternoon, which is one of the manual's more decision-relevant claims.
- **C-036**, the open reversal rates. Direction-based rather than distance-based, so probably less
  exposed, but it counts days on which the contract in the database was not the one being traded.

---

## What I did and what I did not do

**Fixed:** C-082 and the volume tables, because I published them today and leaving known-wrong
numbers in the manual for one more hour is worse than correcting them.

**Not fixed, and this needs the operator:** everything in the list above. Re-running it is a decision
about scope, not a repair I should make on my own initiative. Two things are worth saying before that
decision:

1. **The direction of the stop-floor error is safe.** The published floors are too wide, so the
   manual has been over-cautious rather than under-cautious. Nobody has been told to use a stop that
   is too tight. There is no urgency in the sense of danger.
2. **The re-run is not expensive.** The queries all exist. The cost is in re-reading the affected
   chapter text and re-checking which conclusions move, not in the measurement.

**A third thing that would be honest to add to the register regardless of the decision:** every
claim above should carry the contamination as a stated limit until it is re-measured, rather than
sitting at its current evidence class as if nothing had happened.

---

## The lesson, stated so it is checkable next time

The check that caught this was not a review of the query. The query was correct. It was comparing my
output against a picture of the thing itself, taken by someone who was there.

The failure was assuming that a symbol in a table is the market. `ESU6` is a symbol. For four of the
six months I measured, it was not where anybody was trading. **Before pooling a history window, plot
daily volume by week and look for where it starts.** One query, and it would have caught all of this
before any of it was published.

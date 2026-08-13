# Market dynamics ledger

Insights about how the market behaves, harvested from engineering sessions and kept for the
manuals.

## Why this file exists

Operator instruction, 2026-08-13: *"we are coming up with important market dynamics insights in
these sessions even though our focus is the code, I want all of them (past, future and present)
recorded, it could be useful for the trader manual. this also applies to some insights that come
up that may be useful to the risk manual."*

The problem it solves: a session opens to fix a gate, measures something real about the tape on the
way, ships the fix, and the measurement dies with the context window. The commit records what
changed in the code. Nothing records what was learned about the market. This file is that record.

**It is a source, not a chapter.** Nothing here is written for a reader. Entries are raw enough to
be argued with and specific enough to be lifted.

## How to add an entry

One heading per insight. Every entry carries:

- **Manual** - `trader`, `risk`, or `both`. Say which reader it serves.
- **Evidence** - one of the four fixed labels the manual contract uses: *measured*, *convention*,
  *mechanism*, *not measured and it matters*. Same vocabulary as the chapters, so an entry lifts
  without reclassification.
- **Source** - the command, the query, the file and line, or the session date. An entry whose
  source is "I recall" is not an entry.
- **Date** - when it was measured or ruled, not when it was written down.

Two standing rules from the manual writing contract apply here as well. Never state a thing that
can only be found in the code, because the reader has no code. Never drop a hedge that reports real
uncertainty in order to make a sentence shorter.

Add at the bottom of the relevant section. Do not rewrite an older entry when a newer measurement
disagrees with it; add the new one and note the disagreement in both. What changed and when is
itself the finding.

---

# 1. Order book dynamics

## 1.1 A level that disappears near price means two opposite things

**Manual:** trader. **Evidence:** *mechanism*, with the decision table at
`src/booksmart/indicators/liquidity/dynamics.py:220-270`. **Date:** 2026-08-13.

Resting size vanishing from a price is not one event. It is two, and they point opposite ways:

- The level was **filled**. Someone traded against it and price did not go through. Size was
  consumed and the price held. That is absorption, and it favours the side that did the absorbing.
- The level was **cancelled**. It went away untouched, with no prints against it. The interest was
  never real, or it left before it was tested. That removes whatever the level was providing.

A bid below the mid that gets eaten while price stays put means buyers took the other side of real
selling: bullish. The same bid withdrawn with nothing trading against it means the support was
never there: bearish. **Identical on a depth ladder. Opposite in meaning.** Only the prints
separate them.

This is worth a chapter section because the naive reading, the one a depth display invites, is that
disappearing bids are bearish and disappearing offers are bullish, full stop. That reading is right
for the cancel case and exactly backwards for the fill case.

## 1.2 The five readings, and why "bullish or bearish" cannot carry them

**Manual:** trader. **Evidence:** *mechanism*, `dynamics.py:43-47` and `:220-270`; the two columns
sit side by side at `src/booksmart/core/types.py:479` and `:502-507`. **Date:** 2026-08-13.

Two questions get asked of a level that changed, in this order, and the order is the doctrine.

**First, how far is it from price.** Far depth is noisy, frequently spoofed, and cannot be checked
by watching whether it gets deleted, because price never goes near enough to test it. A far level
publishes no direction at all, whatever else is true of it. A print two hundred ticks away can
never be read as absorption.

**Then, on a level that went away, was it filled or cancelled.** This question only arises for a
level that shrank. A level that grew has not gone anywhere.

That gives five readings:

| Reading | What happened | Direction |
|---|---|---|
| `MAGNET_TARGET` | Size building far from price | none, but it names a target at its own price |
| `DEFENDED_LEVEL` | Size building near price | against the side it sits on |
| `INTEREST_FADING` | Size leaving far from price | none, and it carries nothing |
| `ABSORPTION` | Size leaving near price, with prints against it | favours whoever absorbed |
| `PULL_UNFILLED` | Size leaving near price, with no prints | the level was never real |

**The point a trader takes from this is the two "no direction" readings, not the three directional
ones.** They are not the same event and collapsing them loses real information. A far stack is a
magnet: it has no opinion about direction but it names a price the market may travel to. A far pull
is interest leaving and carries nothing at all. Both are honestly "no directional opinion". Only
one of them tells you where to look.

That is the general lesson and it outlives this product: **a neutral tag can mean "no opinion" or
it can mean "an opinion of a kind this column cannot hold", and a reader who cannot tell the two
apart is losing information without knowing it.**

## 1.3 Where the direction tag comes from

**Manual:** trader. **Evidence:** *convention*. **Date:** 2026-08-13.

The bullish and bearish tag on a level event is a statement about **which side just proved
something**, not about where price will go. `DEFENDED_LEVEL` reads bearish above the mid because
offers are building into the path of any rally; that is the obstacle model, and for the stacking
case it is the right model. `ABSORPTION` reads bullish below the mid for the opposite kind of
reason: the bids there were hit and price did not fall.

So the same tag arrives by two different arguments, one about an obstacle standing and one about an
obstacle being consumed and holding. A chapter should say that plainly rather than presenting one
rule.

*Not measured and it matters:* nothing here is validated against outcomes. There is no measurement
of what price did after each of the five readings, because BookSmart does not record trades and
there is no outcome column to join against. Every direction above is reasoning about mechanism, and
should be written as such.

---

# 2. Flow and the volume clock

## 2.1 A volume bucket is not a unit of time, and it is not the same size on each product

**Manual:** both. **Evidence:** *measured*. **Source:** production Timescale, `svi_metrics`, 30
days to 2026-08-13, Saturdays excluded. Session cuts in UTC, stated so the numbers can be
reproduced: Asia 22:00 to 07:00, London 07:00 to 13:30, NY morning 13:30 to 18:00, NY afternoon
18:00 to 21:00. **Date:** 2026-08-13.

Buckets close on a contract count, not a clock, and **the count is per product**: ES 4,000, NQ
1,500, gold 500. That is an eight-fold spread, read from the `bucket_volume` the rows themselves
carry, so it is what ran and not what a template says. Median seconds to fill one bucket:

| Product | bucket | Asia | London | NY morning | NY afternoon |
|---|---|---|---|---|---|
| ES | 4,000 | 1393 | 745 | 188 | 226 |
| NQ | 1,500 | 661 | 546 | 105 | 189 |
| GC (Z6) | 500 | 365 | 226 | 285 | 861 |

⚠️ **A fill time on one product is not comparable with another's**, because the buckets are not the
same size. ES trades faster than NQ on the tape and still takes longer per bucket, purely because
its bucket is 2.7 times larger. Within one product, across sessions, the comparison is sound; across
products it is not, and reading this table as "ES is slower than gold" is an error this ledger made
on its first pass.

The within-product spread is the finding. ES fills 7.4 times faster in the New York morning than in
Asia, NQ 6.3 times. The ES Asia 90th percentile is **4055 seconds, which is 68 minutes for a single
bucket.**

What that means for the two rolling windows, in minutes, at the median fill rate:

| Product | | Asia | London | NY morning | NY afternoon |
|---|---|---|---|---|---|
| ES | fast, 10 buckets | 232 | 124 | **31** | **38** |
| | slow, 50 buckets | 1161 | 620 | 157 | 188 |
| NQ | fast, 10 buckets | 110 | 91 | **17** | **31** |
| | slow, 50 buckets | 551 | 455 | 87 | 157 |
| GC | fast, 10 buckets | 61 | 38 | 48 | 144 |
| | slow, 50 buckets | 304 | 188 | 238 | 718 |

**The fast window on the index futures already spans a 15 to 40 minute trade horizon during New
York**, which is the window a trader on that horizon should be reading. Overnight the same window
covers two to four hours and is a different instrument entirely, wearing the same name.

The trader consequence: "the current bucket" is a live number in New York and close to a stale one
overnight. Any display of an in-progress volume-clock statistic needs the elapsed time or the close
time beside it, or the reader will assume a freshness the number does not have.

The risk consequence, and this is the half worth a risk chapter: a position held through the Asian
session is being evaluated against a flow measure that may not have updated for an hour. Sizing or
stop decisions taken off a flow reading are taken off information whose age varies by a factor of
seven depending on the clock.

## 2.2 Gold dies after the COMEX pit close, and session totals are hostage to where you cut

**Manual:** trader. **Evidence:** *measured*, with a large caveat that is itself the finding.
**Source:** production Timescale, `trades`, `source = 'live'`, same window and same session cuts as
2.1. Median contracts per session per day. **Date:** 2026-08-13.

| Product | days | Asia | London | NY morning | NY afternoon |
|---|---|---|---|---|---|
| ES | 17 to 22 | 39,098 | 104,115 | 209,767 | 80,173 |
| NQ | 17 to 22 | 35,914 | 50,649 | 88,672 | 36,215 |
| GC (Z6) | 8 to 10 | 14,009 | 31,142 | 12,742 | 3,179 |

⚠️ **Read the caveat before the numbers.** These are clock cuts, not product session definitions.
The COMEX gold pit opens at 12:20 UTC, which falls inside the London cut, so gold's busiest hours
are counted as London here. An earlier pass of this entry used different boundaries, got gold at
23,790 / 17,416 / 27,434 / 8,740, and concluded that **"gold's participation is nearly flat across
the twenty-four hours". That conclusion is withdrawn.** It was an artefact of where the cuts fell:
on these boundaries gold's busiest session is 9.8 times its quietest, a wider spread than ES's 5.4.
Session totals are the least robust number in this ledger. Treat any claim built on them as
provisional until someone defines sessions per product.

What survives both cuts, and is worth a chapter:

- **Gold's New York afternoon is genuinely dead.** 3,179 contracts against ES's 80,173, and it is
  gold's quietest window on either set of boundaries. The mechanism is the COMEX pit close at 13:30
  New York time; what trades after it is the electronic residue. ES's afternoon, by contrast, is a
  real session.
- **The index futures concentrate into the New York morning** and gold does not concentrate there at
  all: gold's New York morning, 12,742, is below its Asia.

Also note the gold sample is thin, 8 to 10 days against 17 to 22 for the index futures, because
GCZ6 only recently became the front month. See 3.1.

*Control run:* the flow tracker sees 79% to 85% of recorded ES tape, 88% to 99% of NQ, 96% to 101%
of GC, so the bucket figures are honest against the tape the system recorded. Whether the recorded
tape equals exchange volume is a separate question and is **not measured**. The soak record puts
ES and NQ tick feed uptime around 68% to 74%, so the absolute volumes above are a floor, not a
count.

## 2.3 What counts as a lopsided bucket is per product, not universal

**Manual:** trader. **Evidence:** *measured*. **Source:** per-bucket `|signed_imbalance|` over the
same window. **Date:** 2026-08-13.

Signed imbalance per bucket is the share of that bucket's volume that lifted offers minus the share
that hit bids. Distribution of its absolute value:

| Product | n | sd | p33 | p50 | p67 |
|---|---|---|---|---|---|
| ES | 1591 | 0.099 | 0.039 | 0.061 | 0.089 |
| NQ | 2804 | 0.099 | 0.039 | 0.063 | 0.092 |
| GC (Z6) | 1098 | 0.170 | 0.068 | 0.108 | 0.152 |
| GC (Q6) | - | 0.150 | 0.064 | - | 0.139 |

**Gold's buckets are about 1.7x as lopsided as the index futures' buckets, consistently.** A single
fixed threshold for "this bucket leaned" would call roughly 42% of ES and NQ buckets neutral and
only about 25% of gold's. Gold would look permanently one-sided and the index futures would look
permanently balanced, purely from the threshold.

Session dependence is real but smaller than the gap between products, and it has no shared
direction: gold's imbalance is highest in Asia, ES's is highest in the New York afternoon. So one
number per product is defensible; one number per product per session is not supported by the
spread measured here.

**Ruled 2026-08-13:** the neutral band is each product's own p67, so about a third of buckets carry
a directional tag. ES 0.089, NQ 0.092, gold 0.152.

### The control that had to be run, and what it found

The obvious objection is that this is not about gold at all: gold's bucket is 500 contracts against
ES's 4,000, so a gold bucket averages fewer trades and a mean over fewer draws is wider. If that
were the whole story, the "per product" band would be an artefact of bucket sizing and the right fix
would be to resize the buckets, not to calibrate the band. Measured:

| Product | trades per bucket | mean trade size | independent-trades floor | measured spread | ratio |
|---|---|---|---|---|---|
| ES | 3,112 | 1.29 | 0.018 | 0.067 | 3.8x |
| NQ | 1,380 | 1.09 | 0.027 | 0.064 | 2.4x |
| GC (Z6) | 434 | 1.15 | 0.048 | 0.108 | 2.2x |

The floor is what the spread would be if every trade's side were an independent coin, which falls as
one over the square root of the trade count. The last two columns are measured on fully warm buckets
only, which is why they are narrower than the all-buckets table above; depth fifty is only reached
in active sessions.

**Two findings, and the second answers the objection.**

*Aggressive flow arrives in runs, not independently.* Every product's measured spread is 2.2 to 3.8
times the independent-trades floor. Buying does not arrive one trade at a time and uncorrelated with
the last one; it comes in bursts, and that clustering is most of what the imbalance statistic
measures. This is the mechanism a trader is actually reading when they read a lopsided bucket.

*The per-product gap is real and is not the bucket size.* Sampling predicts gold should be 2.7 times
wider than ES; it measures 1.6 times. And NQ, which holds 2.3 times fewer trades per bucket than ES,
measures very slightly **narrower**, which is the opposite of what sampling requires. So resizing
buckets would not remove the difference, and calibrating the band per product is the right answer
rather than a workaround.

*Incidental, and worth knowing:* the median trade on all three products is **one contract**, and the
mean is between 1.09 and 1.29. The tape is overwhelmingly single-lot, and the large prints a trader
watches for are a thin tail on top of that.

## 2.4 Two windows on one series are not two sides

**Manual:** trader. **Evidence:** *measured*, plus *mechanism* for the ratio. **Date:** 2026-08-13.

A recurring trap, and it caught this desk. When a flow statistic is published over a short lookback
and a long lookback, the words "short" and "long" collide with the trading sense of short and long.
They are the same statistic over ten buckets and over fifty buckets. Neither one is the sell side.

The long window is narrower by construction. Averaging five times as many buckets shrinks the
spread by about the square root of five, which is 2.24. Measured at full warm, the ratio is 2.09.
Watching it develop confirms the mechanism directly: at one to ten buckets filled the two windows
are **identical**, because they cover the same data; as buckets accumulate to fifty the short
window's mean absolute value flattens near 0.035 while the long window's keeps falling to 0.017.

The trader lesson generalises beyond this indicator. **A threshold calibrated on a short lookback
cannot be reused on a long one.** The long series is quieter by construction, so any level that
looks meaningful on the fast reading is nearly unreachable on the slow one. Here that error had
shipped: a gate written as "long window past 0.35" was met by zero of the 27 qualifying rows in a
month, and on the rows the gate was actually asked about the long window never once exceeded 0.073.

## 2.5 Fast and slow flow disagreeing is ordinary, not a signal

**Manual:** trader. **Evidence:** *measured*. **Source:** warm buckets, same window. **Date:**
2026-08-13.

The short and long pressure windows disagree in sign on **32.5% to 36.6% of warm buckets**, across
all three products. Roughly one bucket in three.

So "fast flow and slow flow disagree" describes a third of all market conditions and is not by
itself a finding. What makes a divergence worth acting on is that the fast reading is currently
strong, meaning fresh flow is genuinely pushing against the accumulated picture. A rule that keys
on the disagreement alone will fire a third of the time; a rule that keys on the magnitude of the
slow reading will effectively never fire, for the construction reason in 2.4.

---

# 3. Data and history, for anyone designing a study

These are carried forward from earlier sessions. They are recorded here because they change what a
measurement means, and a manual claim built on a contaminated sample is wrong in a way no amount of
careful writing fixes. **Verify before lifting any of these into a chapter:** each was true when
measured and names a mechanism that may since have changed.

## 3.1 Pooled history spans a contract roll

**Manual:** risk (study design). **Evidence:** *measured*, earlier session. **Date:** before
2026-08-13.

The minute bar store holds one contract per product at a time. The index futures' back months
traded single-digit lots per day before the roll, so any window that spans a roll pools a liquid
contract with an almost untraded one and skews every distribution built on it. Check weekly volume
before pooling any window.

## 3.2 The exchange's own record contains an hour the live tape does not

**Manual:** risk (study design). **Evidence:** *measured*, 2026-08-05, with a 2026-08-13
qualification below.

The CME maintenance break, 17:00 to 18:00 New York time, is genuinely silent on the live feed and
**populated in the exchange's historical record**, which carries the settlement crossing for that
window. Measured trade counts per hour on the live side: the hour before the break six figures, the
break itself zero on two products and three prints on the third, the hour after six figures again,
so the recorder was demonstrably running.

The trader-facing half of this is small but real: the settlement print is a genuine transaction at a
price the continuous market never showed, and it sits in an hour that looks like a session on a
history chart and like a gap on a live one. Two feeds of the same instrument will disagree about
whether that hour exists.

The study-design half is the expensive one. Pooling the two records makes every session look like it
opened an hour early. A recurring constant in a study's output, here the number 61 appearing in every
row of two successive keyings, is the tell that the input's shape is being measured rather than the
market.

⚠️ *Qualification, 2026-08-13:* the column that is supposed to separate the two records does not
reliably do so. It records which writer ran rather than where the row came from, and both mistakes
are reachable in either direction. Filtering on it is still the right first move and it is no longer
sufficient. Cross-check a suspicious block against its hour and its neighbours.

## 3.3 Expired contracts leave the history plant

**Manual:** risk (study design). **Evidence:** *measured*, earlier session. **Date:** before
2026-08-13.

Research depth is capped at the life of the contract currently trading, roughly three months on the
index futures, because expired contracts are deleted upstream. Truncating a study to the front
month makes the sample smaller, not cleaner. Archive before expiry or the window is simply gone.

---

# 4. Open

Things named as insights but not yet written up here.

- **A backfill pass over earlier sessions.** The operator asked for past insights too. Sections 1
  and 2 are this session's; section 3 is a partial carry from memory. The remaining sources are the
  decision logs in `docs/work-inventory.md` and the sprint documents, the calibration measurements,
  and the regime ladder work. Not started.
- **Outcome attribution for everything in section 1.** Every direction tag there is mechanism. There
  is no measurement of what price did afterwards, and there cannot be one until trade records exist
  to join against.

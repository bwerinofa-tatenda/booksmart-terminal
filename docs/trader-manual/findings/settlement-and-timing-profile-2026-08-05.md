# The settlement minute, and the timing profile rebuilt on front-month data

**Date:** 2026-08-05
**Data:** `research.fm_bars` (front-month only, `source='history'`), with a pooled control on
`ESU6` / `NQU6` / `GCQ6` reproducing the published method.
**Claims touched:** C-033, C-034, and one new claim, C-085.
**Why it was run:** C-034 carries the 1.94x / 0.64x release-response figures that `README.md:72`
quotes, and it was measured on contaminated bars. The re-measurement was expected to be a single
query. It found two things that are not contamination.

---

## 1. The control, and where it failed to reproduce

The published method is: ratio to the instrument's own all-day average, per present bar, 15-minute
ET buckets, `source='history'` only. Running it on the same pooled population it was published from:

| bucket | published ES vol | control ES vol | published GC vol | control GC vol |
|---|---|---|---|---|
| 08:30 | 0.64 | 0.64 | 1.94 | 2.00 |
| 09:15 | 0.79 | 0.89 | 1.54 | 1.54 |
| 09:30 | 3.72 | 3.71 | 2.38 | 2.42 |
| 10:00 | 2.97 | 2.95 | 2.64 | 2.61 |
| **16:00** | **5.90** | **2.44** | 0.72 | 0.59 |
| **15:45** | 3.22 | **6.16** | 1.04 | 1.13 |

**Every bucket reproduces except the two around the close, and those two have swapped.** The
published table put the day's volume peak in the bucket labelled 16:00. The same data with the
end-label correction applied puts it in the bucket labelled 15:45.

This is not contamination. It is a bucket convention: the published 15-minute table was built on the
raw timestamp, while the study's own §2 minute-resolution table was built on the corrected one. The
correction was established and then applied to only one of the two tables.

## 2. Which convention is right, settled three independent ways

**The halt control.** ES trades until 17:00 ET and resumes at 18:00. The last stamp present before
the break is **17:00** and the first after it is **18:01**. Under start-labelling a bar stamped 17:00
would cover 17:00 to 17:01, inside the halt, and could not exist. Under end-labelling it covers 16:59
to 17:00, and the first bar of the new session covers 18:00 to 18:01. End-labelling.

**The ES settlement window.** CME settles ES on the volume-weighted average of trades between
15:59:30 and 16:00:00 ET. The volume spike sits in the bar stamped **16:00**, which under
end-labelling covers clock minute 15:59. It lands exactly on the settlement window.

**The gold settlement window.** COMEX settles gold on 13:29:30 to 13:30:00 ET. The spike sits in the
bar stamped **13:30**, covering clock minute 13:29. Same relationship, a different product and a
different hour.

Three controls, one answer. **A bar stamped `m` covers clock minute `m-1`,** and the 15-minute table
in the published study is shifted by one bucket at the close.

## 3. The settlement minute, which the manual does not currently teach

Front-month bars. Multiple is against the product's own all-day average per bar.

| product | stamp | covers clock | mean vol | median vol | smallest day | range mult | days |
|---|---|---|---|---|---|---|---|
| ES | 16:00 | 15:59 | **63.4x** | 56.8x | 37,020 contracts | 5.15x | 28 |
| NQ | 16:00 | 15:59 | **24.3x** | 23.1x | 6,534 contracts | 3.10x | 28 |
| GC | 13:30 | 13:29 | **9.4x** | 8.9x | 22 contracts | 1.67x | 83 |

**This is a population property, not a handful of days.** Mean and median are close on all three, and
on ES the *smallest* of the 28 days still carries 37,020 contracts in that one minute. There is no
day in the sample without it.

**All three products have one, at their own settlement time**, and it is each product's single
largest volume minute of the day. Gold's, at 13:30 ET, appears nowhere in the manual as a measured
quantity: chapter 3.9 mentions gold settlement qualitatively and gives no magnitude. (That section
was 3.10 when this was written; the week moved out of chapter 3 on 2026-08-11.)

**What it means for a trader, which is the only reason it is here.** The minute is enormous in size
and poor in value: ES trades 63x normal volume to travel 5.15x a normal bar's range, which is about
one twelfth of the movement per contract that a normal bar delivers. It is a transfer window, not an
opportunity. **The practical instruction is that it is a bad minute to enter and a good minute to be
already flat or already positioned**, and that a resting stop sitting inside that minute's range is
far more likely to be taken out by it than the rest of the day would suggest.

## 3b. The minute-resolution picture, and the claim it overturns

C-032 states that 09:30:00 to 09:30:59 ET is "the most extreme minute of the entire ES and NQ day, on
both volume and range". Measured across the whole day rather than around the open:

| product | biggest volume minute | biggest range minute |
|---|---|---|
| ES | **16:00 stamp, 63.4x** (open minute is 12.5x) | **16:00 stamp, 5.15x** (open minute is 4.22x) |
| NQ | **16:00 stamp, 24.3x** (open minute is 13.5x) | 09:31 stamp, **4.74x** (settlement is 3.10x) |
| GC | 13:30 stamp, 9.4x | **18:01 stamp, 4.55x** |

**C-032 is wrong on volume for both products and wrong on range for ES.** It survives only as a
statement about NQ's range. The reason it was wrong is worth more than the correction: **the
published minute-resolution scan ran only from 09:28 to 09:40.** It could only find a peak near the
open, because it never looked anywhere else. A scan restricted to the window you expect the answer in
cannot report that the answer is elsewhere.

**And a third thing the whole-day scan found: gold's largest range minute is 18:01 ET,** the first
minute after the daily maintenance halt, at **4.55x range on only 2.80x volume**.

That ratio is the interesting part, because it is the exact inverse of the settlement minute:

| minute | volume | range | range per unit of volume |
|---|---|---|---|
| ES settlement, 15:59 | 63.4x | 5.15x | 0.08 |
| gold reopen, 18:00 | 2.80x | 4.55x | **1.63** |

**The settlement minute is size without movement. The gold reopen is movement without size.** Both
are dangerous and neither is an opportunity, for opposite reasons. The settlement minute will take
out a stop under a weight of business you cannot fight. The reopen will take one out on almost no
business at all, because an hour of accumulated news is repricing against a nearly empty book, and it
is the worst possible place to expect a fill near your intended price. Gold's 21:01 minute behaves
the same way to a lesser degree, 3.24x range on 3.68x volume, and it sits at the front of the 21:00
bump the manual already teaches.

---

## 4. The timing profile rebuilt on front-month bars

15-minute buckets, ET, corrected labelling, front month only, pooled to product.

| ET bucket | ES vol | ES rng | NQ vol | NQ rng | GC vol | GC rng |
|---|---|---|---|---|---|---|
| 08:30 | 0.68 | 1.23 | 0.84 | 1.14 | **1.93** | 1.47 |
| 09:15 | 1.00 | 1.12 | 1.15 | 1.07 | 1.76 | 1.34 |
| **09:30** | 5.57 | **2.71** | **6.07** | **2.99** | 2.80 | **1.87** |
| 09:45 | 4.16 | 2.37 | 4.58 | 2.60 | 2.60 | 1.72 |
| 10:00 | 4.05 | 2.16 | 4.07 | 2.36 | **3.06** | 1.83 |
| 11:00 | 2.83 | 1.75 | 2.65 | 1.72 | 1.81 | 1.40 |
| 13:00 | 1.73 | 1.22 | 1.68 | 1.15 | 1.17 | 0.98 |
| **15:45** | **8.45** | 1.91 | 4.57 | 1.56 | 1.04 | 0.82 |
| 16:00 | 2.79 | 1.44 | 2.16 | 1.23 | 0.56 | 0.68 |
| 16:15 | 0.58 | 0.76 | 0.63 | 0.65 | 0.35 | 0.57 |
| 21:00 | 0.23 | 0.92 | 0.46 | 1.01 | 1.49 | 1.78 |

Peak buckets, found rather than assumed:

| product | volume peak | range peak |
|---|---|---|
| ES | 15:45 at 8.45x | 09:30 at 2.71x |
| NQ | 09:30 at 6.07x | 09:30 at 2.99x |
| GC | 10:00 at 3.06x | 09:30 at 1.87x |

## 5. What the contamination did, and it is a different mechanism this time

The earlier contamination finding described back-month bars sitting at the bottom of every volume
distribution. Here they did something more specific: **they selectively flattened the intraday
profile.**

Bar counts in the pooled sample against the front-month sample, ES:

| bucket | pooled bars | front-month bars | back-month contribution |
|---|---|---|---|
| 09:30 | 1,059 | 395 | 664 |
| 21:00 | 671 | 390 | 281 |

The untraded contract still produced bars, and it produced **2.4 times more of them in the busy
bucket than in the quiet one**, because even a barely-traded contract trades when the market is
active. Those near-empty bars therefore diluted the busy hours much harder than the quiet ones, and
the published day looks flatter than the real one. ES's 09:30 goes from 3.72x to 5.57x and NQ's from
3.64x to 6.07x once they are removed.

**This is worth carrying forward as a rule.** Contamination by an inactive contract is not a uniform
level error. It compresses whatever structure you are measuring, so a real effect measured on
contaminated bars is **understated**, and a null measured on them is **weaker evidence of a null than
it appears**.

## 6. What survives, what changes

**Survives unchanged.** C-034's substance in full. The three products do not share a clock. Gold
peaks an hour later than the index products, reacts to the 08:30 release where they do not
(1.93x against 0.68x, against a published 1.94x against 0.64x, so the contamination did essentially
nothing here), and carries a 21:00 ET bump they lack entirely (1.49x volume, 1.78x range). Gold's
profile is flatter, and **more so than published**: peak 3.06x against ES's 8.45x, where the
published comparison was 2.64x against 5.90x.

**Changes.** C-033's bucket label. The volume peak is the quarter hour **ending** 16:00, not the one
beginning it. On front-month data the difference is 8.45x against 2.79x, so a trader who acts on
"16:00" arrives after the event and lands in a bucket worth a third of the one intended.

**Changes.** C-033's note says NQ does not carry the close claim. That is right at 15-minute
resolution, where NQ peaks at 09:30, and wrong at minute resolution, where NQ's 16:00 stamp is 24.3x
and is its largest minute of the day. Both statements need their resolution named.

**Changes.** "Enormous size at a price that barely travels" understates the movement. The settlement
minute travels 5.15x a normal bar on ES. It is poor value per contract, which is the real point, not
motionless.

**Changes, and this one is a refutation rather than a revision.** C-032 claimed the cash open minute
is the most extreme minute of the ES and NQ day on both volume and range. It is neither on ES and
neither on volume for NQ. See §3b, and note that the fault was a scan window, not the data.

**Survives.** C-035, overnight ES at 0.22x volume and roughly 1.00x range. Front month gives 0.23x
and 0.92x, so the contamination did essentially nothing to it.

**Survives and strengthens.** C-040, that the largest volume concentrations are scheduled events
rather than sessions. Every one of the three biggest volume minutes in the data is a settlement, and
gold's 13:30 is now measured at 9.4x rather than asserted. One label in it needs fixing: ES's is the
**settlement window**, a thirty second volume-weighted average, not the "closing auction", which is a
cash equity mechanism at a different moment.

**Not rebuilt, deliberately.** C-031, the killzone multipliers. It rests on the same contaminated
bars and its magnitudes will have moved for the reasons in §5, but the manual has already ruled that
the entire fourteen-window killzone set is replaced rather than repaired, so re-measuring the grades
of windows nobody will use buys nothing. **Flagged rather than fixed:** if any killzone number is
ever quoted again, it needs re-measuring first.

**New.** C-085, the settlement minute, all three products.

**New, and not yet a registered claim.** Gold's largest range minute of the day is the session
reopen at 18:01 ET, 4.55x range on 2.80x volume. This is recorded in §3b and folded into C-085's
trading note rather than given its own claim, because it is one number from one scan and has not been
checked for stability across the sample the way the settlement minute was.

**A process failure this exposed.** C-083's list of contaminated claims named C-023, C-036, C-055,
C-056, C-058, C-059 and C-081. It did not name C-031, C-032, C-033, C-034, C-035 or C-040, all six of
which are sourced to the same contaminated study. **The list had been written from memory instead of
from a search of the register for claims sharing a source.** The search takes one command. It is now
run, and C-083 carries the corrected list.

**Unaffected by any of this.** The README line that prompted the work. "Gold responds to 08:30 ET
releases at 1.94x while ES manages 0.64x" is 1.93x against 0.68x on clean data. But **it quotes a
volume multiple in a manual whose own doctrine says volume is not opportunity** (C-054). On range,
which is what a trader is paid from, the same comparison is **1.47x against 1.23x**, a far smaller
per-product difference. The line should carry the range figures or name the volume ones as volume.

---

## Method notes worth keeping

- The peak-bucket query required `having count(*) >= 20` so that a thinly populated bucket could not
  win on a handful of bars. Without it, the peak is whatever bucket has the fewest observations.
- `percentile_cont` over the full front-month set finished in about two minutes here, against the
  known failure on `bbo_quotes`. It is the row count that kills it, not the function.
- The GC settlement spike rests on 83 days against ES and NQ's 28, because gold's front-month window
  is 18.7 weeks and the index products' is 7.3. That asymmetry is now permanent until ES and NQ
  accumulate more front-month history.

# What counts as heavy volume, on all three products. 2026-08-05

Two things were missing. There was no volume threshold for ES or NQ at all, and the gold numbers we
did have (C-001, the operator's own: 500 is big, 1000 is large, on a five minute bar) had never been
checked against the data.

Both are now closed, and checking the gold numbers turned up a problem that applies to any fixed
threshold on any product.

Five minute bars built from history minute bars, complete bars only, ESU6 2026-03-19 to 2026-08-05,
GCQ6 2026-03-06 to 2026-07-30, NQU6 2026-03-20 to 2026-08-05. 8,961 / 12,694 / 9,127 bars.

---

## Result 1: the operator's gold numbers are well chosen

Across the whole day:

| threshold | share of gold five minute bars at or above it |
|---|---|
| 500 contracts ("big") | 19.8% |
| 1000 contracts ("large") | 6.3% |

**These are sensible cut points.** "Big" picks the busiest fifth of bars and "large" picks roughly
the busiest one in sixteen. Judged by eye, over years, without a database. That is a good result for
the eye.

---

## Result 2: and they mean completely different things at different times of day

Same two thresholds, split by the hour in New York time:

| hour ET | typical gold bar | share at or above 500 | share at or above 1000 |
|---|---|---|---|
| 00:00 | 142 | **2.2%** | 0.4% |
| 04:00 | 248 | 15.8% | 4.2% |
| 08:00 | 363 | 36.9% | 14.1% |
| 09:00 | 460 | 47.7% | 23.5% |
| 10:00 | 472 | **48.8%** | 23.9% |
| 13:00 | 239 | 21.5% | 7.8% |
| 16:00 | 113 | 5.9% | 1.4% |
| 21:00 | 288 | 23.3% | 5.8% |

**At 10:00 New York, "big volume" describes half of all bars. At midnight it describes one bar in
forty-five.** A twenty-two times swing in what the same number means.

This is not a small correction. A marker that fires on half the bars is not telling you anything,
and in the busiest hour of the gold day that is exactly what a fixed 500 does. In the quiet hours
the opposite failure happens: real heavy participation arrives, and because the whole hour is slow
it never reaches 500, so the marker stays silent through the one bar that mattered.

The same trap applies to any fixed number on any product. It is the same shape as the finding in
Part 3.3, where gold's hourly range runs from 6.20 to 20.45, a 3.3 times spread. **Volume is worse
than range**, not better.

---

## Result 3: the fix is a multiple, and the multiple is the same on all three products

For each hour, take the typical bar volume of that hour and ask how many times bigger the "busiest
fifth" cut is.

| product | hours | "big" as a multiple of that hour's typical bar | range across hours |
|---|---|---|---|
| ES | 23 | **1.94x** | 1.48 to 6.47 |
| GC | 23 | **1.97x** | 1.69 to 2.40 |
| NQ | 23 | **1.93x** | 1.44 to 7.41 |

**Big volume is about twice the typical bar for that hour.** The same answer on all three products,
which is a stronger result than three separate tables, because it means you do not have to remember
three sets of numbers or look anything up. You need only a sense of what a normal bar looks like at
the time you are trading, which you get from watching for ten minutes.

Gold holds the multiple tightly, 1.69 to 2.40 across the entire twenty-four hours. ES and NQ hold it
too except in **two hours, and both are session boundaries**:

- **09:00 ET** contains the 09:30 cash open. Half the hour is quiet pre-open trade and half is the
  heaviest trade of the day, so the hour is two different populations stuck together and no single
  typical bar describes it.
- **16:00 ET** contains the 16:00 cash close and its closing trade.

Gold does not show this because gold's active period does not start with a single hard bell in the
middle of an hour. In those two hours on ES and NQ, do not use the multiple. The bars around the
open are heavy by definition and heaviness there tells you nothing you did not already know.

The "large" cut, the busiest one bar in sixteen, is roughly **3.5x** the hour's typical bar on gold
and NQ and **4.4x** on ES, but it is much less stable hour to hour and it should be treated as a
rough guide, not a threshold.

---

## The tables, if you want the actual numbers

Contracts per five minute bar. "Typical" is the middle bar of that hour, "big" is the busiest fifth,
"large" is the busiest one in sixteen.

| hour ET | ES typ | ES big | ES large | GC typ | GC big | GC large | NQ typ | NQ big | NQ large |
|---|---|---|---|---|---|---|---|---|---|
| 00 | 466 | 713 | 1121 | 142 | 262 | 356 | 423 | 638 | 899 |
| 01 | 573 | 926 | 1594 | 203 | 373 | 571 | 465 | 776 | 1070 |
| 02 | 713 | 1120 | 1802 | 251 | 423 | 646 | 518 | 816 | 1251 |
| 03 | 890 | 1437 | 2037 | 241 | 415 | 628 | 498 | 823 | 1272 |
| 04 | 889 | 1556 | 2808 | 248 | 451 | 747 | 550 | 925 | 1567 |
| 05 | 654 | 1132 | 1912 | 241 | 447 | 862 | 371 | 610 | 1016 |
| 06 | 676 | 1143 | 2141 | 187 | 321 | 568 | 383 | 639 | 1080 |
| 07 | 997 | 1654 | 2750 | 225 | 444 | 890 | 579 | 952 | 1390 |
| 08 | 1596 | 2625 | 4277 | 363 | 794 | 1575 | 862 | 1440 | 2396 |
| 09 | 3084 | *19941* | *32275* | 460 | 1104 | 2172 | 1242 | *9201* | *13219* |
| 10 | 11482 | 20248 | 27888 | 472 | 1117 | 1834 | 3725 | 7785 | 10622 |
| 11 | 8560 | 14294 | 18318 | 374 | 769 | 1248 | 3398 | 5343 | 6918 |
| 12 | 6100 | 9759 | 13547 | 303 | 575 | 952 | 2677 | 4010 | 5293 |
| 13 | 5784 | 8631 | 11661 | 239 | 532 | 1086 | 2283 | 3308 | 4448 |
| 14 | 5994 | 8894 | 14915 | 198 | 376 | 852 | 2367 | 3398 | 5441 |
| 15 | 8372 | 14428 | 26234 | 205 | 440 | 915 | 2952 | 5086 | 7569 |
| 16 | 1636 | *5466* | *60533* | 113 | 233 | 476 | 736 | *2138* | *13534* |
| 18 | 430 | 832 | 1366 | 125 | 265 | 506 | 454 | 744 | 1134 |
| 19 | 378 | 718 | 1125 | 138 | 285 | 477 | 430 | 714 | 1073 |
| 20 | 898 | 1426 | 2104 | 183 | 340 | 578 | 858 | 1265 | 1743 |
| 21 | 729 | 1083 | 1526 | 288 | 557 | 995 | 656 | 951 | 1272 |
| 22 | 568 | 894 | 1335 | 225 | 399 | 664 | 494 | 793 | 1077 |
| 23 | 532 | 895 | 1345 | 170 | 315 | 489 | 452 | 760 | 1123 |

*Italic cells are the two session-boundary hours on ES and NQ described above. The numbers are real
but the hour is not one population, so the cut is not a threshold you should use.*

17:00 ET is absent because the market is closed.

---

## What this changes

- **C-001 is upgraded from ASSERTED to TESTED, and qualified.** The two levels are well chosen for
  gold taken as a whole day, and they are misleading applied hour by hour.
- **The standing gap "no ES/NQ equivalent of C-001" is closed.**
- **Part 5.1's admission that no usable volume threshold exists for any product must be replaced**
  with the multiple rule, and the markers that depend on heavy volume can now state their condition.
- The multiple rule is what belongs in the manual text. The tables belong in a reference part, for
  the trader who wants to check their eye against a number once and then stop looking.

## Limits

This measures **bar volume**: how much traded in five minutes. It does not measure **trade size**:
whether that volume arrived as one large order or two hundred small ones. Those are different
questions and several markers care about the second one. Nothing here answers it. C-001's source
says the same thing in its own words, that this is bar volume and not the large trade tracker.

Roughly five months of bars per product, and history coverage is incomplete, so hours with thinner
coverage carry more uncertainty than the row count suggests. The multiple is stable enough across
three independent products that this is unlikely to move it.

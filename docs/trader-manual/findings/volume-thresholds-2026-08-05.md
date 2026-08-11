# What counts as heavy volume, on all three products. 2026-08-05

> **This document was rewritten the same day it was written.** The first version pooled the whole
> available bar history and was wrong, because for four of those months the ES and NQ contracts in
> the database carried single-digit daily volume and the gold contract was the back month. Every
> number below is now front-month only. How the error was found and what else it touches is in
> `contract-roll-contamination-2026-08-05.md`, and the part of it that has **not** been fixed is more
> important than the part that has.

Two things were missing. There was no volume threshold for ES or NQ at all, and the gold numbers we
did have (C-001, the operator's own: 500 is big, 1000 is large, on a five minute bar) had never been
checked against the data.

Both are now closed, and checking the gold numbers turned up a problem that applies to any fixed
threshold on any product.

Five minute bars built from history minute bars, complete bars only, **front month only**: ES and NQ
from 2026-06-15, gold from 2026-06-04 to 2026-07-30. 7,026 / 8,393 / 7,535 bars.

---

## Result 1: the operator's gold numbers are well chosen

Across the whole day, on 8,393 front-month gold bars:

| threshold | share of gold five minute bars at or above it |
|---|---|
| 500 contracts ("big") | 25.3% |
| 1000 contracts ("large") | 8.0% |

**These are sensible cut points.** "Big" picks roughly the busiest quarter of bars and "large" the
busiest one in twelve. Judged by eye, over years, without a database. That is a good result for the
eye.

---

## Result 2: and they mean completely different things at different times of day

Same two thresholds, split by the hour in New York time:

| hour ET | typical gold bar | share at or above 500 | share at or above 1000 |
|---|---|---|---|
| 00:00 | 140 | **2.5%** | 0.0% |
| 04:00 | 289 | 19.9% | 3.9% |
| 08:00 | 535 | 53.7% | 20.5% |
| 09:00 | 833 | 80.7% | 36.6% |
| 10:00 | 809 | **81.5%** | 38.3% |
| 13:00 | 354 | 30.4% | 9.2% |
| 16:00 | 126 | 7.4% | 1.1% |
| 21:00 | 370 | 30.9% | 7.9% |

**At 10:00 New York, "big volume" describes four bars out of five. At midnight it describes one bar
in forty.** A thirty-three times swing in what the same number means.

This is not a small correction. A marker that fires on four bars in five is not telling you anything,
and in the busiest hours of the gold day that is exactly what a fixed 500 does. In the quiet hours
the opposite failure happens: real heavy participation arrives, and because the whole hour is slow it
never reaches 500, so the marker stays silent through the one bar that mattered.

The same trap applies to any fixed number on any product. It is the same shape as the finding in
chapter 3.3, where gold's hourly range varies several times over across the day. **Volume is far worse
than range**: gold's typical bar runs from 126 at 16:00 to 833 at 09:00, and ES runs from 418 at
19:00 to 16,648 at 10:00, a forty times spread.

---

## Result 3: the fix is a multiple, and the multiple is roughly one and a half to two

For each hour, take the typical bar volume of that hour and ask how many times bigger the "busiest
fifth" cut is.

| product | hours | "heavy" as a multiple of that hour's typical bar | range across hours |
|---|---|---|---|
| ES | 23 | **1.67x** | 1.38 to 2.93 |
| GC | 23 | **1.80x** | 1.51 to 2.04 |
| NQ | 23 | **1.63x** | 1.32 to 2.73 |

**Heavy is somewhere between one and a half and two times the typical bar for that hour.** Close
enough across three products to be one rule rather than three, and not so close that it should be
quoted to two decimal places.

**And the multiple is not flat across the day.** It runs around **1.4 in the busy hours** (10:00 to
14:00 New York) and closer to **1.9 or 2.0 in the quiet ones**. That makes sense: when everyone is
trading, bar volumes cluster tightly around a high level, so it takes less of a jump to reach the
busiest fifth. When almost nobody is trading, one participant can double a bar. **If you use a single
multiple, use it knowing it is slightly strict in the busy hours and slightly loose in the quiet
ones.**

Gold holds the multiple tightly across all twenty-four hours, 1.51 to 2.04. ES and NQ hold it too
except in **two hours, and both are session boundaries**:

- **09:00 ET** contains the 09:30 cash open. Half the hour is quiet pre-open trade and half is the
  heaviest trade of the day, so the hour is two different populations stuck together and no single
  typical bar describes it. ES reaches 2.73 there and NQ 2.64.
- **16:00 ET** contains the 16:00 cash close and its closing trade. ES reaches 2.93 and NQ 2.73.

Gold does not show this because gold's active period does not start with a single hard bell in the
middle of an hour.

The "large" cut, the busiest one bar in sixteen, is roughly **2.9x** on NQ, **3.1x** on gold and
**3.8x** on ES, and it is much less stable hour to hour. Treat it as a rough guide, not a threshold.

---

## The tables, if you want the actual numbers

Contracts per five minute bar. "Typical" is the middle bar of that hour, "heavy" is the busiest
fifth, "very heavy" is the busiest one in sixteen. Front month only, about seven weeks per product.

| hour ET | ES typ | ES heavy | ES v.heavy | GC typ | GC heavy | GC v.heavy | NQ typ | NQ heavy | NQ v.heavy |
|---|---|---|---|---|---|---|---|---|---|
| 00 | 500 | 734 | 1218 | 140 | 253 | 347 | 434 | 645 | 919 |
| 01 | 611 | 986 | 1607 | 225 | 398 | 618 | 477 | 787 | 1076 |
| 02 | 796 | 1238 | 1901 | 294 | 448 | 672 | 548 | 830 | 1266 |
| 03 | 997 | 1557 | 2136 | 271 | 452 | 645 | 550 | 857 | 1286 |
| 04 | 1031 | 1691 | 2941 | 289 | 497 | 939 | 579 | 975 | 1686 |
| 05 | 735 | 1206 | 2107 | 268 | 541 | 875 | 399 | 637 | 1033 |
| 06 | 760 | 1454 | 2213 | 208 | 329 | 543 | 411 | 678 | 1117 |
| 07 | 1166 | 1798 | 2982 | 269 | 522 | 926 | 636 | 1009 | 1444 |
| 08 | 1942 | 2935 | 4826 | 535 | 1052 | 1884 | 949 | 1569 | 2516 |
| 09 | 9034 | *see note* | *see note* | 833 | 1488 | 2522 | 4154 | *see note* | *see note* |
| 10 | 16648 | 23018 | 33085 | 809 | 1413 | 2253 | 6689 | 9021 | 11327 |
| 11 | 11659 | 16115 | 20086 | 590 | 889 | 1367 | 4391 | 5800 | 7310 |
| 12 | 7632 | 11209 | 14464 | 371 | 654 | 1096 | 3161 | 4418 | 5595 |
| 13 | 6686 | 9440 | 12866 | 354 | 690 | 1239 | 2752 | 3716 | 4755 |
| 14 | 6817 | 9951 | 16347 | 227 | 427 | 1114 | 2595 | 3697 | 5807 |
| 15 | 10164 | 16807 | 28291 | 269 | 547 | 1152 | 3526 | 5680 | 7780 |
| 16 | 2163 | *see note* | *see note* | 126 | 243 | 526 | 888 | *see note* | *see note* |
| 18 | 481 | 871 | 1445 | 152 | 288 | 554 | 465 | 755 | 1148 |
| 19 | 418 | 739 | 1184 | 155 | 309 | 477 | 465 | 741 | 1110 |
| 20 | 1033 | 1527 | 2176 | 225 | 391 | 667 | 898 | 1301 | 1779 |
| 21 | 803 | 1153 | 1616 | 370 | 659 | 1140 | 688 | 963 | 1309 |
| 22 | 628 | 931 | 1421 | 253 | 440 | 694 | 521 | 811 | 1100 |
| 23 | 561 | 921 | 1364 | 190 | 316 | 486 | 465 | 777 | 1126 |

*The note: the 09:00 and 16:00 hours on ES and NQ each contain a cash session boundary. The numbers
exist but the hour is not one population, so the cut is not a threshold you should use.*

17:00 ET is absent because the market is closed.

---

## What this changes

- **C-001 is upgraded from ASSERTED to TESTED, and qualified.** The two levels are well chosen for
  gold taken as a whole day, and they are misleading applied hour by hour.
- **The standing gap "no ES/NQ equivalent of C-001" is closed.**
- **chapter 6.1's admission that no usable volume threshold exists for any product is replaced** with
  the multiple rule, and the markers that depend on heavy volume can now state their condition.
- The multiple rule is what belongs in the manual text. The table belongs at 6.15, for the trader who
  wants to check their eye against a number once and then stop looking.

## Limits

This measures **bar volume**: how much traded in five minutes. It does not measure **trade size**:
whether that volume arrived as one large order or two hundred small ones. Those are different
questions and several markers care about the second one. Nothing here answers it, and the operator's
own screens do measure it, which is recorded separately.

Seven weeks per product. That is short, and it is short deliberately: it is the period since each
contract became the one being traded. A longer window is available and it is the wrong window, which
is the whole subject of the contamination note.

The multiple is stable enough across three independent products, and consistent enough with the
pattern that busy hours give lower multiples, that the shape is unlikely to move. The exact figures
will.

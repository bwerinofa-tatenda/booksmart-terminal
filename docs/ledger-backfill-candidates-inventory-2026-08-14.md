## RESUME STATE

**Status: COMPLETE. Nothing is left to walk in `docs/work-inventory.md`.** A fresh agent needs to
re-walk no range. The block is kept because the notes below cost real time to learn.

- **Ranges walked:** `D1-D99` (lines 143-233, 350-357), `D100-D194` (lines 234-349), `D221-D241`
  (lines 264-284). That is all 215 rows the file contains.
- **Next range:** none in this file. The only unwalked numbers anywhere are **D195-D220**, and they
  are **not in `docs/work-inventory.md`**; they were allocated by `docs/tape-svi-sprint-2026-08-06.md`
  (the second allocator D241 closed). Walking those is a separate task against a separate file.
- **Candidates so far:** 25, all written up below, ordered strongest first.
- **Rejected ranges:** see the `# Rejected in bulk` table at the bottom of this file, which lists
  every range confirmed to be pure code, config, deploy, review, tooling or process. It is the
  authoritative reject list; this line is only a pointer to it.
- **Notes for whoever resumes:**
  1. **`Read` works on `docs/work-inventory.md` with `offset`/`limit`.** The briefing for this task
     said it does not. It does. Reading a 1 to 3 line window is the fastest way to get a full row and
     it is what produced most of the candidates below. The whole file is too large for one `Read`
     (2,319 lines, average 374 characters, about 217K tokens), which is presumably where the belief
     came from.
  2. **Rows are one per line.** The DECISION LOG is a markdown table at lines **141-357**. Line 141
     is the header, 142 the separator, and every `**Dnnn**` row occupies exactly one line. So a row's
     line number is its address, and `Read offset=<line> limit=1` returns that row and nothing else.
  3. **Numbering is not in line order.** D100-D129 sit at 234-263, then D221-D241 at 264-284, then
     D130-D194 at 285-349, then D86-D93 at 350-357. Do not assume a range is contiguous. Map first
     with `Grep -o` on `\*\*D[0-9]{3}\*\*` and `\*\*D[0-9]{1,2}\*\*`, both with `-n`, which returns
     `line:**Dnnn**` pairs cheaply.
  4. **Grep patterns that work.** `^\| \*\*D[0-9]{1,2}\*\* \|.{0,230}` with `-o -n` triages 99 rows
     at once; `^\| \*\*D1[0-9][0-9]\*\* \|.{0,230}` and `^\| \*\*D2[0-9][0-9]\*\* \|.{0,230}` do the
     other two blocks. 230 characters of trailing context is enough to decide keep or reject and does
     not trip the omission. The output of each of those exceeds the inline display limit and is
     persisted to a `tool-results/*.txt` file, which you then open with `Read`; that is normal and is
     not an error.
  5. **Some rows are enormous.** Line 276 (D232) is 23,565 characters, line 340 (D149) is 16,461 and
     line 838 is 16,747. Check length before reading a range of them. In PowerShell:
     `$i=0; Get-Content <path> | ForEach-Object { $i++; if ($_.Length -gt 1500) { "$i : $($_.Length)" } }`
  6. **Check the ledger before proposing.** Four rows were already recorded there and would have been
     proposed twice: D231 is ledger 3.7, D240 is 3.11, D107's options half is 3.10, D234 is section 4
     plus 2.11-2.13. The table just below lists them.
  7. **Verbatim quoting fights the no-em-dash rule.** The decision log uses em dashes heavily. The
     convention adopted here is to cut every quote at the first em dash and mark it with an ellipsis,
     and where a row header runs into one immediately, to quote the body sentence that carries the
     measurement instead.

---

# Ledger backfill candidates from the work-inventory decision log

**Scope:** the DECISION LOG in `docs/work-inventory.md`, rows `**D1**` through `**D241**`, walked
2026-08-14. Closes the "Not started" clause in section 4 of `docs/market-dynamics-ledger.md` for
that one file.

**This file proposes. It does not write.** Nothing here has been added to
`docs/market-dynamics-ledger.md`; another writer owns that file. Each candidate below is shaped so
it can be lifted into the ledger with its heading, its evidence label and its source intact.

**Two conventions used throughout.**

1. **Quotes are verbatim, and they are cut at any em dash in the source**, marked with an ellipsis,
   because this file may not contain one. Where the row header runs into an em dash immediately, the
   quote is taken from the body sentence that actually carries the measurement, and the header is
   named separately.
2. **The `Manual` field is included** even though the task did not ask for it, because the ledger's
   own "How to add an entry" contract requires it and guessing it later is harder than reading it
   now.

**Row inventory.** 215 `**Dnnn**` rows exist in `docs/work-inventory.md`, at lines 143 to 357. They
are not contiguous in number: **D195 to D220 are NOT in this file.** They were allocated by
`docs/tape-svi-sprint-2026-08-06.md`, the second allocator that D241 has since closed, and this pass
did not walk them. They remain unharvested.

**Four rows are already in the ledger and are deliberately not proposed again:**

| Row | Already recorded as |
|---|---|
| D231 (gap contiguity, tolerance, front month) | 3.7, essentially in full, numbers and all |
| D240 (break hour on the trade record) | 3.11, including the 351,472 / 12,778 / 151,754 control |
| D107, the options half only | 3.10 (the Nasdaq index chain trades the regular session only) |
| D234 (bucket sizing horizon) | Section 4's ruled item, plus 2.11 to 2.13 |

---

## 1. A stop smaller than the median five-minute bar is not a stop

**Manual:** risk, and trader second. **Evidence:** *measured*. **Date:** 2026-07-27.

**Source:** `work-inventory.md` D76. The sentence carrying the number:

> **Investigated "why are so many signals invalidated" (operator question, 2026-07-27), then
> SHELVED by the operator with no code written. Findings recorded under *Signal quality & regime*
> → "Stop sizing" so the measurement does not have to be repeated.**

Replaying stored minute bars against every June gold signal that carried a numeric stop, **115 of
115 stopped-out signals genuinely had price reach the stop**, a median **12.7 minutes** after
emission; 22 of the 24 that survived correctly never did. So the stop-outs were real trading
outcomes, not a bookkeeping fault. The cause was the size of the stop. The average stop was **4.29
points** against a **median five-minute gold range of 4.70 points**, so **58% of five-minute bars
and 91.6% of fifteen-minute bars exceeded the whole stop on their own**. A stop set inside the
ordinary range of the bar the trade is being held through is not protecting the position; it is
guaranteeing an exit on noise, and the timing measurement says the exit comes about twelve minutes
in.

Two secondary numbers from the same row are worth carrying because they are how the population was
distorted: a four-day burst produced 123 of that contract's lifetime 168 signals (73%), up to 15 in
one session slot; and 77 signals on the prior contract carried no stop at all and could never be
counted as stopped, so any ratio pooled across the two contracts is meaningless.

*Overlaps nothing in the ledger.* Section 1 and section 2 both note that outcome attribution is
missing; this is the one place in the decision log where price was actually joined back to a stop.

---

## 2. Directional volume grows about one and a half times when you stretch the window five times

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-28.

**Source:** `work-inventory.md` D130. The sentence carrying the number:

> **#120 RULED: the 5m follow-through stage is UNREACHABLE, not selective ...**

And the measurement it rests on:

> measured median growth of max running net from a 60 s to a 300 s window is **GC 1.36×, NQ 1.71×,
> ES 1.17×** (n = 143/513/62), against the 5.00× the thresholds assume and even below the √5 = 2.24
> random-walk prediction.

Net directional volume is buys minus sells inside a window. It does **not** scale with the length of
the window, because opposing flow cancels as the window widens. Stretching the window five times, from
sixty seconds to five minutes, multiplies the largest running net by about **1.4 on gold, 1.7 on the
Nasdaq and 1.2 on the S&P**. That is below even the square-root growth a random walk would give, so
the cancellation is stronger than chance. The same row measures how small net is against gross over
the window: **net is 5% to 13% of gross** (S&P 373 of 5,838 = 6.4%, gold 31 of 244 = 12.7%, Nasdaq
141 of 2,579 = 5.5%). The gross five-minute averages themselves are worth having: **ES 5,838, NQ
2,579, gold 244 contracts**.

The practical consequence: a directional-flow reading taken on one horizon cannot be rescaled to
another by multiplying. Doing so was measured to make a five-minute test **0 of 1,046 real windows
over ten days** on every product, against p99 values of ES 1,185, gold 239 and Nasdaq 552.

*Bears on 2.6 and 2.11*, which price what different window lengths give you; neither carries the
growth factor.

---

## 3. The Nasdaq moves nearly seven times the points gold does, and the S&P moves the same points as gold

**Manual:** both. **Evidence:** *measured*. **Date:** 2026-08-11.

**Source:** `work-inventory.md` D168:

> **The ES/NQ calibration audit (codex `gpt-5.6-sol` xhigh, 30m16s, 198 magnitudes) is ASSESSED and
> MOSTLY CULLED: its 85 non-OK verdicts rest on a parity basis that cannot be right, and the ES/NQ
> drafts turn out to be systematically derived after all.**

Derived from each product's own 120-day minute-bar distribution, taken as the median across all 36
rungs of the movement ladder, the multiplier against gold is: **S&P 1.000 in points and 0.400 in
ticks; Nasdaq 6.786 in points and 2.714 in ticks.** Prices at the time were roughly S&P 7,366,
Nasdaq 27,414, gold 4,049.

The trap the row exists to record is that **scaling a distance by tick size gives the wrong answer**.
The S&P and the Nasdaq share a 0.25 tick, so a tick-based rule hands them identical distances for
every point-denominated quantity, while their measured movement differs about sixfold. Price does not
work either: the Nasdaq is 3.7 times the S&P in price and 6.8 times gold in movement. Any distance a
trader sets in points, a stop, a target, a proximity band, has to be scaled by **measured movement**,
and the only defensible source for that is each instrument's own recent distribution.

*Overlaps nothing in the ledger*, and it is the missing scaling rule behind several entries in
sections 1 and 2 that report per-product numbers without saying how to translate between products.

---

## 4. A fresh drift onset usually dies within three minutes

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-26.

**Source:** `work-inventory.md` D74:

> **Operator ruling (2026-07-26, UI-sprint item 11 / U13): the regime-flip entry signal is `FADE` →
> opposite-direction `ONSET`, NOT bare drift onset.**

And the measurement inside it:

> What was deliberately left out is drift **onset as a standalone entry trigger** (63–83 % of fresh
> onsets revert to BALANCED within 3 min; ~10 false onsets/day at 5m), and that omission stands.

Between **63% and 83% of fresh drift onsets revert to neutral inside three minutes**, and the
five-minute horizon throws about **ten false onsets a day**. So the appearance of a directional drift
is, on its own, more likely to be noise than a state, and entering on it is entering on a coin flip
that has been measured. This is the reasoning behind the ruling that a reversal signature needs a
fade out of a trend first, then an onset the other way, rather than a bare onset.

*Related to 2.9*, which says a drifting regime dies of sustained quiet rather than of a blip. That
entry is about how a drift **ends**; this is about how often a fresh one was never real. Worth a
cross-reference in both directions.

---

## 5. A regime label at short horizons holds about ten minutes, whatever threshold you set

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-28 (D118) and 2026-07-29 (D140).

**Source:** `work-inventory.md` D118 and D140. D140's sentence carrying the number:

> **R3 RULED by measurement: the taper's short-end anchor STAYS at p85. p80, p75 and p70 were each
> replayed over the same 120 days and every one of them is worse on both criteria. No code change.**

And the measurement:

> **median confirmed hold does not move at all**: PRICE 15m is **10 min at every short end on all
> three products**, 30m 11 min (one 12 at GC p70), 1h 11–13.

Replaying 120 days of minute bars minute for minute (2026-03-30 to 07-28, 219,779 bars across the
three front months), the **median confirmed hold of a regime label is 10 to 13 minutes at every
candidate calibration tested**, including the one deployed. Swept separately across four different
short-end thresholds, the fifteen-minute horizon holds exactly **10 minutes on all three products at
all four thresholds**; thirty minutes holds 11; one hour holds 11 to 13. The hold does not respond to
the threshold at all.

The reading for a trader: the shortest horizons flap regardless of how they are tuned. A "regime" at
five or fifteen minutes is a description of the last ten minutes, not a state you can hold a position
against, and no amount of calibration will make it one. D118 states this as its own caveat: "the
5m/10m rungs flap regardless of threshold. This makes the card informative; it does not turn the
shortest rungs into regimes."

*Overlaps nothing directly.* It supports 2.5 and 2.9 and it is the persistence number that section 4
notes is missing for section 1.

---

## 6. Top of book on the S&P holds nine times what gold or the Nasdaq hold, and only the S&P's grows in the cash session

**Manual:** trader (what a large order looks like at the touch), risk (whether it needs recalibrating
intraday). **Evidence:** *measured*. **Date:** 2026-07-30.

**Source:** `work-inventory.md` D162. The row header:

> **#143 SHIPPED (options 1 + 4, operator-approved) ...**

And the measurement:

> measured 7 weekdays, full population (n=20.0M ES RTH values): RTH mean/p50/p90/p99 **ES
> 17.86/17/31/52**, GC 1.96/1/3/7, NQ 1.86/2/3/5.

Level-one resting size in the regular session, over seven weekdays and the full population of
twenty million S&P observations: **S&P mean 17.86, median 17, p90 31, p99 52; gold 1.96 / 1 / 3 / 7;
Nasdaq 1.86 / 2 / 3 / 5.** The S&P's front queue is roughly nine times the other two. Overnight, the
S&P falls to a mean of **9.36** while gold (1.85) and the Nasdaq (1.61) barely move at all. So the
S&P's touch nearly doubles from the overnight session into the cash session and the other two are
flat across the boundary.

The row also records that the first version of this measurement was drawn entirely overnight, from
22:34 to 04:34 UTC, and gave an answer about **two times** away from the regular-session answer. A
top-of-book statistic on the S&P must state which session it was taken in.

*Extends 1.7,* which measures the 99th percentile of **all** resting levels overnight (Nasdaq 28
lots, gold 11) and explicitly flags the session turnover as "not measured and it matters". This is
level one rather than the whole book, and it answers the session half. **Hold the two together
carefully:** 1.7 has the Nasdaq's levels much larger than gold's, while this has the Nasdaq's touch
about the same as gold's. Different quantities, not a contradiction, but a reader will assume
otherwise unless both say so.

---

## 7. Gold prints under a thousand times an hour where the S&P prints twenty-three thousand

**Manual:** both. **Evidence:** *measured*. **Date:** 2026-07-30.

**Source:** `work-inventory.md` D158. The row header runs into an em dash at once; the measurement:

> Measured over 48h of live tape: emitted alert rows ES **33** @ thr 100, NQ **389** @ thr 15, GC
> **20** @ thr 20, against ES 23,018 prints/h, NQ 13,368/h, GC 894/h → **ES 0.81 alerts/h vs NQ
> 8.42/h**.

Over 48 hours of live tape, prints per hour were **S&P 23,018, Nasdaq 13,368, gold 894**. Gold's tape
is about **26 times sparser than the S&P's by print count**, which is the opposite ordering from
contract notional. Measured on the same tape, the **99.75th percentile of print size** is **S&P 10,
gold 10, Nasdaq 6 contracts**, so the three products differ far more in how **often** they print than
in how **big** a print is. A size threshold copied from one product to another therefore transfers
badly in both directions.

The same row gives the notional cross-check, which is the honest way to compare a size across
products: at the values shipped at the time, gold 20 lots was **$8.11M**, Nasdaq 15 lots **$8.27M**
and S&P 100 lots **$36.89M**, and it is the S&P value that was never brought onto the rule.

*Related to 3.7*, which records an S&P-to-gold volume ratio near twelve to one over one three-hour
window. This is a **print count** ratio near twenty-six to one over 48 hours. Different quantities;
both are true and the pair is more useful than either.

---

## 8. A sweep arrives as hundreds of one-lot fills inside a single exchange millisecond

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-27.

**Source:** `work-inventory.md` D104. The row header runs into an em dash; the measurement:

> that row's `window_start` is 1.657 ms earlier with **278 contributing trades totalling 301
> contracts**, i.e. ~1.08 contracts per print ...

One stored follow-through window carried **278 contributing trades totalling 301 contracts, about
1.08 contracts per print, inside 1.657 milliseconds**. That is what a sweep looks like on the tape:
not one large print, but hundreds of minimum-size fills sharing a single exchange millisecond stamp.
A reader watching print size alone will see nothing unusual; a reader watching prints per unit time
will see the whole event.

The row adds a second observation from the same population: **32 of 53 follow-through rows sit within
ten milliseconds of a large-print alert**, because the print that tips a directional window over the
line is very often itself a large print. Proximity between the two events is ordinary, not evidence
that one caused the other.

*Overlaps nothing in the ledger.* Section 1 covers what a resting level does; nothing yet covers what
an aggressive order looks like when it arrives.

---

## 9. A trend does not flip; it goes flat first, and the turn takes about an hour to confirm

**Manual:** trader. **Evidence:** *measured*, with a *mechanism* for the shape. **Date:** 2026-07-26.

**Source:** `work-inventory.md` D74 (same row as candidate 4). The measurement:

> All 22 FADEs leave a `TRENDING_*` label and all 120 ONSETs enter from `BALANCED` ... Pairing each
> FADE with a later opposite ONSET on the same `(instrument, window)`: **1** hit at ≤30 min, **6** at
> ≤60, **9** at ≤90, **10** at ≤120.

Over one census of the stored transition record (S&P 150 rows, Nasdaq 117, gold 50, at 2026-07-26
22:30Z), **every fade left a trending state and every onset entered from the neutral state**. So a
reversal is a three-step sequence with an intermediate flat state in the middle, not a two-step flip.
On the sixteen fades that landed in a drift rather than in neutral, the hop through neutral is a
separate event.

The confirmation lag is long and the choice of window is the whole signal. Pairing each fade with a
later opposite-direction onset on the same instrument and horizon gives **1 pairing within 30
minutes, 6 within 60, 9 within 90 and 10 within 120**. At thirty minutes the signature fires about
once in six days; at two hours the median entry is about an hour after the trend broke, by which time
a good part of the reversal has already happened. There is no window that gives both frequency and
timeliness.

*Overlaps nothing in the ledger.*

---

## 10. An individual option prints every few minutes at best, and the options tape repeats itself

**Manual:** trader. **Evidence:** *measured*, with a *mechanism* for the cause. **Date:** 2026-07-29
(D143) and 2026-07-30 (D145).

**Source:** `work-inventory.md` D143. The row header:

> **#133 MEASURED and the replay hypothesis is ACCEPTED as the mechanism ...**

And the measurement:

> Median seconds to that symbol's next print, by copy count: **1 copy → 361 s · 2-3 → 782 s · 4-6 →
> 1,085 s · 7+ → 23,893 s**.

The options feed republishes a symbol's most recent print as a snapshot on every re-subscription, so
a print collects one extra copy for every re-subscription that lands while it is still the newest
thing that symbol has done. That turns the copy count into a measurement of how thin the option is:
**a symbol whose print stood alone waited a median 361 seconds for its next print; a symbol that
collected seven or more copies waited a median 23,893 seconds**, about six and a half hours. Mean
copies peak at **04:00 UTC** and **20:00 to 21:00 UTC**, which is the thinnest options tape of the
day.

Two further numbers, from D145, that a study designer needs: a print stays the newest for a **median
279 seconds with a p95 of 4,826 seconds**; and the busiest options hour in the week of 2026-07-22
carried **23,591 prints**, all on the S&P. D145 also records a fact about the exchange rather than
the platform: **two genuinely distinct fills of the same option in the same microsecond happen
routinely at CME**, so an identity built from symbol plus exchange timestamp collides on real trades.

*Complements 3.10*, which covers options **hours**. This covers per-symbol print **cadence** inside
those hours, and the two together say how old a chain-derived number can be.

---

## 11. Most stack and pull happens at a key level, and gold produces most of it

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-30.

**Source:** `work-inventory.md` D160 and D159. D160's row header runs into an em dash; the
measurement:

> stack/pull events present in only **11%** of 30-min buckets over 14d (73/672) vs GC **46%** (311)
> and NQ **38%** (258), p50 events per active bucket ES 3 / GC 27 / NQ 7.

Over fourteen days of thirty-minute buckets, stack and pull events were present in **46% of gold's
buckets (311 of 672), 38% of the Nasdaq's (258) and 11% of the S&P's (73)**, with a median of **27
events per active bucket on gold, 7 on the Nasdaq and 3 on the S&P**. D159 adds the top of that
distribution: gold exceeded fifty events in **100 of its 311 active buckets**, peaking at **238
events across 69 distinct price levels** in one thirty-minute window, where the S&P and Nasdaq peaked
at 36 and 27.

Two more from D159. The at-a-key-level flag is **true on 59% to 83% of events with no nulls
anywhere**, so most of this activity is happening at levels a trader already has on the chart rather
than at random prices. And the typical size change differs about ninefold across products: median
absolute volume change **S&P 126, Nasdaq 44, gold 14**.

⚠️ **The S&P column is a floor, not a measurement of the S&P's book.** D160 traces the S&P's low
count to a detection threshold left at an unrevised placeholder, so the true S&P rate is higher by an
unknown amount. Gold and the Nasdaq stand.

*Extends 1.1 to 1.5*, which say what a stack or a pull **means** but not how often either occurs.

---

## 12. A percentile ladder has to loosen as the horizon lengthens, or the cross-horizon read means nothing

**Manual:** trader. **Evidence:** *measured*, with a structural argument. **Date:** 2026-07-28.

**Source:** `work-inventory.md` D118:

> **#129 RULED and BUILT: the regime ladder is re-seeded onto a TAPERED anchor schedule ...**

And the argument:

> Structural: a flat percentile makes the cross-horizon read **tautological**, because every rung then
> leaves BALANCED equally often by construction, so "15m drifting while 8h trends" can no longer mean
> the horizons differ.

If every horizon on a multi-timeframe ladder is seeded at the same percentile of its own
distribution, then every horizon leaves its neutral state equally often **by construction**, and a
statement like "fifteen minutes is drifting while eight hours is trending" carries no information.
The ladder is read for alignment, and alignment is informative only if the horizons are allowed to
differ.

Measured against the alternative on 120 days: a flat ladder took gold's published transitions from
41.1 to **129.6 a day for zero gain in persistence**. The adopted taper runs the drift threshold from
the 85th percentile at five minutes down to the 63rd at twenty-four hours, and the trend threshold
from the 96th down to the 86.5th, interpolated in log2 of the window length, with each product seeded
from its own 120-day distribution. It publishes **more** total events than a flat ladder while
feeding **fewer** into the decision path, because it keeps short windows tight where onsets are
frequent and spends the loosening on long windows where they are rare.

*Overlaps nothing in the ledger,* and it is the design rule behind the numbers in candidate 5.

---

## 13. The equity index futures halt for fifteen minutes every weekday and gold does not

**Manual:** both. **Evidence:** *mechanism*, with a doctrine ruling on what it means. **Date:**
2026-07-27 (D95) and 2026-07-28 (D123).

**Source:** `work-inventory.md` D123:

> **#112 RULED: a scheduled 15-minute CME halt must NOT render as MARKET CLOSED ...**

And from the same row:

> The 16:15–16:30 ET equity-futures halt requires no action whatsoever, and it fires **5 times a week
> on ES and NQ** ... GC's is `extra_breaks=()`, which is why this only ever looked like an ES/NQ bug.

The S&P and Nasdaq futures carry a **16:15 to 16:30 New York maintenance break, five times a week**.
Gold carries no such break. D95 measured it directly: at 16:27 New York time gold was open and both
index products were closed; at 16:10 and 16:35 all three were open. The exchange genuinely stops and
no data flows, so on any feed the break is indistinguishable from an outage unless the calendar is
consulted.

The doctrine half, and it is the part worth keeping: **a routine halt must not be presented to a
trader with the same language as a market closure.** A closure tells the trader to stop trusting what
is on the screen; a fifteen-minute scheduled halt requires no action at all. Rendering the two
identically five times a week is how a real alarm becomes wallpaper, and the day it matters is the
day the trader has already learned to ignore it.

*Distinct from 3.7's halt clause*, which measures the **daily hour-long** halt at 60.0 to 71.8
minutes. These are two different breaks on two different product families and a reader will conflate
them. *Related to 3.11*, which measures what the break hour contains in the record.

---

## 14. One market turn prints on every timeframe and on both index products at once

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-26.

**Source:** `work-inventory.md` D74 (same row as candidates 4 and 9):

> **(3) The 10 pairings are TWO market episodes, so dedup is mandatory, not a nicety.** 07-23
> 13:18–15:49 (all DOWN-fade → UP-onset: GC 15m, ES 1h ×2, NQ 1h) and 07-24 15:30–16:13 (all UP-fade
> → DOWN-onset: ES 15m/30m/1h ×2, NQ 1h ×2).

The ten reversal signatures found in that six-day window are **two market episodes, not ten
independent events**. The first, on 2026-07-23 between 13:18 and 15:49, was a single down-to-up turn
that printed on gold's fifteen-minute horizon, the S&P's hourly horizon twice and the Nasdaq's hourly
horizon. The second, on 2026-07-24 between 15:30 and 16:13, was a single up-to-down turn that printed
on the S&P at fifteen minutes, thirty minutes and one hour twice, and on the Nasdaq at one hour
twice.

So one turn appears **on several rungs of the timeframe ladder and on both correlated index products
at the same time**. A reader counting confirmations across timeframes, or across the S&P and the
Nasdaq, is counting one event several times and will read a rare signature as a strong one.

*Related to 2.4*, "Two windows on one series are not two sides". This is the same error committed
across **products** rather than across windows, and it is the more tempting of the two.

---

## 15. Sustained follow-through after a large print is rare and clusters into a handful of days

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-27.

**Source:** `work-inventory.md` D104 (same row as candidate 8):

> Base rate: **53 follow-throughs against 1,261 large-trade alerts = 4.2 %**, and even that
> overstates the independence, since a burst of alerts on one `(instrument, side, stage)` key shares
> ONE window.

Over a 43-day history, sustained directional follow-through was recorded **53 times against 1,261
large-print alerts, a 4.2% base rate**, and the row notes the true rate is lower still because a
burst of alerts on one instrument and side shares a single measurement window rather than opening
several.

The distribution across days matters more than the rate. The rows land on **16 days and none on 27**,
including a ten-day silence from 2026-07-10 to 07-19, and the four longest quiet stretches are
**252.6, 204.2, 118.7 and 97.1 hours**. So several days with no follow-through at all is the ordinary
condition of this measurement, not a sign that anything has broken. The row was filed after a
previous reading took the densest five-day stretch in the record as the baseline and read the return
to normal as a regression.

*Overlaps nothing in the ledger,* and it is directly useful as a prior: a large print is followed by
sustained directional volume about one time in twenty-five.

---

## 16. The size of a single price level's change is four times larger on the S&P than on gold

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-07-29.

**Source:** `work-inventory.md` D149 and D156. D156's row header:

> **#121 Step 2 EXECUTED ...**

And the measurements, from D149 first:

> **median** per-window per-level impact (`gross_impact / accumulator_count`): **GC 1.045, ES 4.341,
> NQ 1.441**.

Over one shared 87-minute wall clock, the **median change at a single price level per minute** was
gold 1.045, S&P 4.341, Nasdaq 1.441. The S&P runs about three times the Nasdaq and four times gold
per level. Use the median rather than the pooled mean: the pooled mean gives 4.85 for the same ratio,
inflated by one S&P window that reached 11,383.

D156 measured the tail of the same quantity on about 35 one-minute windows per product: the
**largest** per-level change inside a window ran **gold p50 5, p90 10.0, max 14; S&P p50 52, p90 106,
max 225; Nasdaq p50 15, p90 36.5, max 114**. D149 adds that the S&P also carries far more active
levels, a **median 249 changing levels per minute with a maximum of 752**.

*Complements 1.7 and 1.8.* Those measure resting **size** and message **rate**; this measures the
size of the **change** at a level, which is the third quantity and is not derivable from the other
two.

---

## 17. Gold's overnight tape runs at three prints a minute and sometimes one

**Manual:** both (trader, and study design). **Evidence:** *measured*. **Date:** 2026-07-28.

**Source:** `work-inventory.md` D108. The row header runs into an em dash; the measurement:

> That is the live shape, not a synthetic one: overnight (02–07 UTC, 7 d) GC runs a p01 of **3
> trades/min** and a floor of 1.

Over seven days, in the 02:00 to 07:00 UTC window, gold's **first-percentile minute holds three
trades and the floor is one**. That is healthy quiet rather than a failure, and it is the reason any
coverage statistic built on prints per unit time will reject genuinely quiet gold tape as cold: a
complete four-hour window carrying one trade every five seconds scores 0.1999 on a count-based
measure and 0.9993 on a reach-based one, and only the second reading is right.

The same row records a bar-level number worth keeping separately: **gaps longer than 60 seconds are
0.4% to 0.8% of consecutive minute-bar transitions, and the 99th percentile inter-bar gap is exactly
60.0 seconds.**

*Puts a rate on 3.7's finding*, which says gold goes at most about two minutes without a print inside
a session. This says how thin the tape gets without stopping.

---

## 18. The daytime depth wire is faster than the overnight one on the S&P and slower on the Nasdaq

**Manual:** trader. **Evidence:** *measured*, and it disagrees with an existing entry. **Date:**
2026-07-29.

**Source:** `work-inventory.md` D150 and D147. D150's measurement:

> `rithmic.mbo.*` delivers **0 messages on all three products** while `rithmic.mbp.*` flows normally
> (ES 22.5/s, NQ 36.8/s)

And D147's:

> Live 60 s census 2026-07-29 ~13:25Z on the futures subjects: **NQU6 66.8 msg/s, ESU6 41.8, GCQ6
> 10.4.**

Ledger entry 1.8 measures depth edits per second overnight (Nasdaq 55.1, gold 29.9, S&P 14.9) and
names the daytime multiplier as its open question. Two daytime numbers exist in the decision log.
Depth only, in the New York afternoon: **S&P 22.5 a second, Nasdaq 36.8**. All futures subjects
together, trades and quotes and depth, over one sixty-second census the same day: **Nasdaq 66.8, S&P
41.8, gold 10.4**.

Read against 1.8's overnight figures, the S&P's depth rate rises about 1.5 times into the day while
the Nasdaq's **falls**. Both daytime readings were taken on a different day and by a different method
from 1.8, so the honest statement is that the direction is indicative and **the multiplier is still
not measured**. What is settled is that the ordering is not stable across the session, so an overnight
message rate cannot be used to size anything that runs in the cash session.

⚠️ **One data fact that belongs with this.** The order-by-order feed delivered **zero messages on all
three products** in that period while the price-level feed flowed normally. Any statistic computed
from individual orders over that window is empty by construction and not by market behaviour.

*Answers the open question named at the end of 1.8*, and partially disagrees with the ordering in 1.8
and 1.6. Both entries should say so.

---

## 19. Stack and pull arrive in bursts with hours of nothing between them

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-08-11.

**Source:** `work-inventory.md` D172:

> Arrival is bursty: median gap 0.0s but max **43,001s (11.9h) on ES**, so any load inside a gap shows
> nothing

The gap between one liquidity marker and the next has a **median of zero seconds and a maximum of
43,001 seconds, which is 11.9 hours** on the S&P. Both ends are the finding. Markers arrive several
at a time or not at all, so a trader looking at the surface at a random moment is quite likely to see
either a cluster or an empty panel, and neither is representative of the day.

The same row measures how long the order-book regime classifier needs before it can say anything:
**3,000 frames, which is 4.8 minutes on the S&P, 8.9 on the Nasdaq and 17.0 on gold**, at cadences of
10.43, 5.62 and 2.95 frames a second.

⚠️ **That cadence ordering disagrees with 1.8.** 1.8 has the Nasdaq fastest and the S&P slowest on
depth edits per second overnight; this has the S&P fastest and gold slowest on classifier frames in
the day. They are probably different quantities on different sessions and are certainly not the same
measurement, but a reader will treat "how fast does this book move" as one number. Record the
disagreement rather than picking a winner.

---

## 20. A coverage gap tells you which failure it was by its length

**Manual:** risk (study design). **Evidence:** *measured*. **Date:** 2026-07-26.

**Source:** `work-inventory.md` D43:

> Its own measurement ... gives **457 missing of 1,997 expected open slots = 22.88 % raw** ...
> Decomposed by gap run-length: runs of 1–2 slots = **30 slots = 1.50 %** is the genuinely
> overrun-attributable share; everything else is runs of 4–106 slots, which cannot be overruns (max
> latency in 6,688 rows is 1560 s = 2.6 slots) and are **whole-process downtime**

Across three instruments over five days, **457 of 1,997 expected slots were missing, 22.88%**. Run
length separates two failures that look identical in a count. **Runs of one or two slots come to 30
slots, 1.50% of the total**, and those are the only ones a slow cycle can explain, because the
maximum observed latency across 6,688 rows is 1,560 seconds, which is 2.6 slots. Everything else is
runs of **4 to 106 slots**, simultaneous across all three products, with every minute bar in the
window written by the history side and backfilled. That is whole-process downtime.

So a gap census that reports one number is reporting two mechanisms added together, and the smaller
one is what most instrumentation is built to see.

*Complements 3.7.* 3.7 separates genuine quiet from a recording failure by **coincidence across
products**. This separates two kinds of recording failure by **run length**. Together they classify a
gap three ways.

---

## 21. Two flow legs agree on about one evaluated cycle in forty, and mostly because one is absent

**Manual:** trader. **Evidence:** *measured*. **Date:** 2026-08-12.

**Source:** `work-inventory.md` D191:

> Of the 579, agreement reads **WARMING 418 / INCONCLUSIVE 148 / COHERENT 13 / INTERNAL_DISAGREE 0**.

Over 1,095 stored decision cycles from 2026-07-19 to 2026-08-12 across all three products, 579
reached the stage where the fast and slow flow readings are compared. Of those, **418 had one leg
still warming, 148 were inconclusive, 13 were coherent and none disagreed outright.** So a coherent
flow read is about **2% of evaluated cycles**, and outright internal disagreement occurred **four
times in 1,095 cycles**.

The shape matters more than the rate. The common failure is not that the two readings **contradict**
each other; it is that one of them is **unavailable**, which happens on 64.3% of stored readings
(801 of 1,245). A design that spends its effort on resolving disagreement is optimising the rare case.

*Sharpens 2.5*, "Fast and slow flow disagreeing is ordinary, not a signal". This says that outright
disagreement is not merely uninformative but nearly absent, and that absence of one leg is the real
population. Worth noting in both.

---

## 22. A per-window peak needs tens of windows before its fraction stabilises

**Manual:** risk (study design). **Evidence:** *measured*. **Date:** 2026-07-29.

**Source:** `work-inventory.md` D156:

> At n=3 I read ES peaks of 20/28/28 against threshold 90 and the tempting conclusion was "90 is ~3×
> too high" ... Then at n≈13 I concluded the opposite, that ES was "~4× more permissive than NQ" off
> ES 36.4% vs NQ 7.7%; at n≈35 those are 20.6% and 25.0%.

Measuring how often a per-minute **peak** clears a fixed threshold, the answer at three windows was
"the threshold is about three times too high", at thirteen windows it was the opposite direction
("the S&P is four times more permissive than the Nasdaq", from 36.4% against 7.7%), and at
thirty-five windows the two products were 20.6% and 25.0% and the difference had gone. Both early
readings were the same error, and both were confident.

A per-window maximum is a high-variance statistic. A handful of windows will produce a decisive wrong
answer in whichever direction the sample happened to fall, and the sign of the error is not
predictable. The row's own conclusion is that the fraction needed tens of windows before it settled,
and even at thirty-five it is called a confirmation rather than a calibration.

*Same family as 3.6*, "A large margin from a small sample is what chance looks like". This is a
worked instance with the sample sizes attached, and it adds that the error can reverse direction as
the sample grows.

---

## 23. The trading day turns over at the Sydney open and the session counters reset about a second late

**Manual:** both. **Evidence:** *convention*, with a *measured* offset. **Date:** 2026-07-27.

**Source:** `work-inventory.md` D85:

> Live DB across today's 07:00 LONDON open: `06:59:50 | −525`, `07:00:00.06 | −518`, `07:00:01 | 0`,
> `07:00:02 | 5` ...

Two conventions and one measurement. The running day-total resets **once a day at the Sydney open**,
which is the trading-day boundary, and there are **four named sessions inside that day**. A
session-scoped total resets at each of the four boundaries. The two are different quantities and are
easy to confuse: at three of the four boundaries, the day-total is not the closing value of the
session that just ended.

Measured across one 07:00 London open on the live record, the per-session reset lands about **one
second after the boundary**: 06:59:50 read minus 525, 07:00:00.06 read minus 518, 07:00:01 read 0,
07:00:02 read 5. So the closing value of a session must be read strictly **before** the boundary
second; reading at or after it returns the new session's opening zero. The cost of reading strictly
before is at most the final sub-second of tape.

*Mechanics for 2.2*, "Gold dies after the COMEX pit close, and session totals are hostage to where
you cut". 2.2 is the doctrine; this is where the cut actually falls and by how much it misses.

---

## 24. The buy and sell split of a minute bar is complete, so a bar-derived delta is measured rather than inferred

**Manual:** risk (study design). **Evidence:** *measured*. **Date:** 2026-07-27.

**Source:** `work-inventory.md` D84:

> on the live DB, `minute_bars.bid_volume`/`ask_volume` are **100 % populated** over 48 h across
> ESU6/GCQ6/NQU6 (666/664/666 rows, **0** nulls, **0** rows with volume but a zero split)

Over 48 hours across the three front months, the buy and sell volume columns of the minute-bar record
were **100% populated: zero nulls, and zero rows carrying volume with a zero split**. So a signed
volume figure seeded from bars is a real measurement rather than a fallback, which is not obvious and
was worth checking before trusting it.

The reconciliation rule the same row establishes is the more transferable part. **Extremes and sums
do not merge the same way.** A high or a low merges by widening, which is order-free and idempotent,
so re-reading the same window twice costs nothing. **A delta is a sum**, and a bar carries a
**complete** minute, so adding a bar's delta to a minute that a live stream already summed
double-counts that whole minute. A bar may only fill a minute nothing else covered.

*Sits beside 3.14*, "The trade record has permanent holes, and the bar record does not, so the two
disagree by design". This is the same asymmetry from the merge side.

---

## 25. The S&P's event rate is above gold's around the clock, and peaks at the New York cash open

**Manual:** trader. **Evidence:** *measured*, with a stated confound. **Date:** 2026-07-29.

**Source:** `work-inventory.md` D141:

> ... 00:00–06:00 UTC it averages 2,000–8,400 while GC averages 0–1 over the same hours

Over 26.4 hours sampled at about 36-second cadence, the pipeline's pending-event depth was **gold p50
0, p95 0, p99 46, non-empty on 4.2% of samples**, against the **S&P mean 5,548, non-empty 43.4% of
the time**. Between 00:00 and 06:00 UTC the S&P averaged 2,000 to 8,400 pending events where gold
averaged 0 to 1 over the same hours, so this is not a peak-load story; the asymmetry runs all night.
The peak of the day is the **New York cash open**: hour 13 UTC averaged 18,729 and hour 14 averaged
17,660. The Nasdaq sits between them and its excess is concentrated in 12:00 to 16:00 UTC.

⚠️ **Read the ordering and the shape, not the numbers.** A queue depth is arrivals minus
consumption, so it is a lower bound on the arrival asymmetry and it is contaminated by whatever the
consumer was doing. This is the weakest of the per-product rate candidates and candidates 7 and 18
are the ones to prefer if only one is wanted.

---

# Rejected in bulk

These ranges were walked and contain no market fact. They are code, config, deploy, review, tooling
and process decisions. Listed so the next session does not re-walk them.

| Range | What they are |
|---|---|
| **D3 to D12** | Data-purge policy, log configuration, error-string truncation, semaphore tuning, provider probing, cron staggering |
| **D13 to D42** | Fetch ownership, secret handling and rotation, fusion-arm reverts, README rewrite, review routing, deploy timing, badge wording |
| **D44 to D51** | Model routing, test-baseline rebuild, phase-review verdicts, retracted claims about the baseline |
| **D52 to D73** | Dead-code deletion, ruff rule adoption, Telegram formatter wiring and text splitting, emoji pass, deploy-script blockers, passphrase reset |
| **D75, D77 to D83** | Frontend rulings: chart pin rendering, achromatic star, view caching, filter persistence, column derivation, scope stops |
| **D86 to D94** | Options poll phasing, thread offloading, inert config edits, scheduled-writer triage, live-stack outage |
| **D96 to D103** | Tile refutations, top-bar deletion, card restructure, seeding early-return, deploy trap, gateway TLS outage, alarm calibration, feed-gap handling |
| **D105, D106, D109 to D117** | Council rounds, latch retention, coverage-field repairs that were measured and rejected, clock-skew dismissal, palette axis, CVD history build |
| **D119 to D122, D124 to D129** | Deploy harness gaps, in-cell rendering ruling, CSS specificity defect, read-side dedup placement, wire tristate implementation, deploy deferral, Docker auto-heal |
| **D131, D133 to D137, D139** | Classifier-blocked measurement rounds, frozen-clock test pinning, skills adoption, document splits, seeder re-seeding wiring |
| **D142, D144, D146 to D148** | Missing instrumentation, harness reproducibility, queue shedding, consumer localisation, recorder-epoch refutation |
| **D151 to D155, D157, D161, D163 to D167** | Env-override precedence, orphaned wake removal, stale developer manual, subscription overflow, popover focus theft, gear wiring, DNS failures, lane selection |
| **D169 to D171, D173 to D190** | Probe-method discards, sprint-document namespaces, operator UI rulings R1 to R5, bridge image rebuild, counter labelling, migration ride-along, wall-clock bounds, `schtasks` control |
| **D192 to D194** | Prompt and dimension cleanup after a retired specialist leg |
| **D221 to D230, D232, D233, D235 to D239, D241** | Auto-heal timing, stop grace periods, deploy routing, WSL memory, seed-yield refutation, options-poll root cause, panel gauge replacement, Telegram config restoration, decision-number allocation |

**Partial extractions.** D1, D2, D43, D74, D76, D84, D85, D95, D104, D107, D108, D118, D123, D130,
D132, D138, D140, D141, D143, D145, D147, D149, D150, D156, D158, D159, D160, D162, D168, D172, D191
each contain a market fact inside a decision about code. The fact was taken; the decision was not.
D1's gold clock percentiles (median 440 s, p75 722 s between flow readings) and D2's contract-roll
dates were left out as too close to 2.1, 2.13, 3.1 and 3.3 to be worth a separate heading, but they
are real and a writer working on those sections should read both rows.

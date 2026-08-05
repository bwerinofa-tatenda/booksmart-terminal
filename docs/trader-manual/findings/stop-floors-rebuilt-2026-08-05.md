# The stop floors, rebuilt on front-month data: 2026-08-05

## Verdict: the floors were not wrong. They were imprecise, and nobody said so.

C-083 found that the bar history mixes a traded contract with an untraded one, and listed C-053's
stop floors as the most damaging casualty, because those numbers set every stop in the manual. This
rebuilds them properly. The result is not the one the contamination finding predicted.

**On ES and NQ the published floors sit inside the new uncertainty band.** The point estimate moved
down, but not by more than the measurement can tell apart from nothing. **On gold the floor did not
move at all** for the conditions being traded now. What the rebuild actually establishes is that
these numbers were always published to a precision the sample never supported.

---

## First: can the missing history be recovered? No.

The provider's history plant was asked directly for the four contracts the database is missing.

| contract | what it was | plant response |
|---|---|---|
| ESM6 | the ES front month, Feb to mid-June | `rp_code 7, reference data not available` |
| NQM6 | the NQ front month, Feb to mid-June | `rp_code 7, reference data not available` |
| GCJ6 | the gold front month before GCM6 | `rp_code 7, reference data not available` |
| GCG6 | the gold front month before that | `rp_code 7, reference data not available` |
| **ESU6 (control)** | **live, still trading** | **9,850 bars in 5.5 seconds** |

The control matters. Without it, four identical failures look like a broken script rather than four
absent contracts. The path works; the contracts are gone.

**Expired contracts are deleted from the plant.** This is not a gap that can be filled later, and it
has a standing consequence: **research depth on any product is capped at the life of the contract
currently trading.** For ES and NQ that is about three months. The only defence is to keep
collecting, because once a contract expires its history cannot be bought back at any price.

## Second: gold was carrying nine extra weeks nobody was using

The same weekly-volume check that found the contamination also found something free. `GCM6` is
already in the database, and it was a properly traded front month from **23 March to 26 May**. Every
gold study so far had thrown it away and used `GCQ6` alone.

The full front-month map, with every boundary measured from daily volume crossovers rather than
assumed:

| instrument | front month from | to | note |
|---|---|---|---|
| GCM6 | 2026-03-23 | 2026-05-26 | was being discarded |
| GCQ6 | 2026-05-27 | 2026-07-28 | earlier start than the 06-04 previously used |
| GCZ6 | 2026-08-02 | current | |
| ESU6 | 2026-06-15 | current | roll was 06-11, first four days excluded as transitional |
| NQU6 | 2026-06-15 | current | same |

Gold goes from about 8 usable weeks to about 18.7. **ES and NQ cannot be improved at all.** There is
also a four-day hole, 29 July to 1 August, where GCQ6 had rolled off and GCZ6 was not yet being
collected.

---

## The rebuilt floors

Median 30-minute range, front month only, near-complete buckets (28 of 30 minutes present). All
three products measured over the **same eight weeks**, so they can be compared with each other. The
interval is a 95% bootstrap band resampling **whole trading days**, because half-hours from one day
are not independent readings.

| | session | published | **rebuilt** | 95% band | days |
|---|---|---|---|---|---|
| **ES** | New York | 17.75 | **15.50** | 13.25 to 18.25 | 31 |
| **ES** | outside | 9.00 | **8.50** | 7.75 to 9.50 | 37 |
| **GC** | New York | 11.80 | **11.60** | 10.50 to 13.20 | 31 |
| **GC** | outside | 11.30 | **11.10** | 10.30 to 12.10 | 41 |
| **NQ** | New York | 119.50 | **100.25** | 88.25 to 122.75 | 32 |
| **NQ** | outside | 65.00 | **63.50** | 57.75 to 69.12 | 40 |

**Read the band, not the number.** On ES the published 17.75 is inside 13.25 to 18.25. On NQ the
published 119.50 is inside 88.25 to 122.75. On gold the published figures are inside as well. Not
one of the six published floors is refuted by this rebuild.

That is a different statement from "the floors were right". The point estimates did move, and on NQ
the move is 16%. It means the sample cannot tell 100 from 119, and the manual has been printing
119.50 as though it could.

### The method was verified against its own published output first

Before trusting any of the above, the original C-053 query was re-run exactly as published, on the
same pooled data:

| | published | reproduced |
|---|---|---|
| ES New York | 17.75 | 17.63 |
| ES outside | 9.00 | 9.00 |
| GC New York | 11.80 | 11.80 |
| GC outside | 11.30 | 11.30 |
| NQ New York | 119.50 | 119.00 |
| NQ outside | 65.00 | 64.75 |

It reproduces. So every difference in the table above is caused by the front-month restriction and
nothing else.

---

## What the contamination was actually doing

108 buckets from the untraded period passed a gate that requires 28 of 30 minutes to carry a bar.
That should be impossible for a contract trading single digits a day, so it was worth checking where
they came from.

| dates | buckets per day | median 30m range |
|---|---|---|
| 18 to 21 May | 1 to 3 | 27.75 to 33.50 |
| 1 to 12 June (the roll ramp) | 3 to 13 | 9.63 to 48.00 |
| **front month, for comparison** | **13** | **15.50** |

Two separate mechanisms, both pushing the floor too wide. In May a handful of half-hours squeaked
past the gate on sparse prints, and sparse prints jump, so those buckets carry ranges twice the true
one. Through early June the contract was filling up during the roll, and its ranges swing from 9.63
to 48.00 with no stability at all.

## What genuinely improved: the scaling rule

C-053 reported that range grows slightly faster than the square root of time at the short end. On
front-month data that anomaly disappears.

| step | ES | GC | NQ | theory |
|---|---|---|---|---|
| 5m to 15m | 1.76 | 1.80 | 1.74 | √3 = 1.732 |
| 15m to 30m | 1.41 | 1.40 | 1.34 | √2 = 1.414 |

Published, the first row read 1.81 / 1.83 / 1.89. **The "slightly super-diffusive short end" was the
contamination, not the market.** Range scales as the square root of time, cleanly, on both steps and
all three products. The practical consequence stands and is now better supported: a floor measured
at one timeframe can be converted to another without measuring again.

The session rule also stands. At 15 minutes the New York band is 1.83x the overnight band on ES and
1.70x on NQ, against 1.06x on gold. **Gold barely changes overnight; the index futures nearly halve.**

### The other two timeframes, same matched window

| | ES NY | ES out | GC NY | GC out | NQ NY | NQ out |
|---|---|---|---|---|---|---|
| **5 minutes** | 6.25 | 3.25 | 4.60 | 4.40 | 43.00 | 24.75 |
| **15 minutes** | 11.00 | 6.00 | 8.30 | 7.80 | 74.75 | 44.00 |
| **30 minutes** | 15.50 | 8.50 | 11.60 | 11.10 | 100.25 | 63.50 |

Published, the New York rows read 6.75 / 4.70 / 46.00 at five minutes and 12.25 / 8.60 / 86.75 at
fifteen. **Gold moves by 2% or less at every timeframe.** ES and NQ move down by 7% to 16%.

C-053's independent reproduction of C-023 also survives: gold's 5-minute New York band measures
**4.60** against the 4.70 originally reported, and C-023's average stop of 4.29 points remains about
a third of a 30-minute bar.

## What did not survive: gold's regime is drifting

Measuring gold over its full 18.7 weeks gives 13.20, not 11.60. That is not a better number. It is
an older one.

| month | median 30m New York range | days |
|---|---|---|
| March (from the 23rd) | 25.60 | 7 |
| April | 14.70 | 21 |
| May | 12.05 | 20 |
| June | 12.55 | 21 |
| July | 10.10 | 12 |

Gold's typical half hour has more than halved since late March. Pooling all of it imports seven
extreme days from a regime that ended four months ago. This is why the table above uses a matched
eight-week window for all three products rather than using everything available for gold.

**It also means the floor is not a constant.** A number measured over eight weeks describes those
eight weeks. Gold's floor was 14.70 in April and 10.10 in July, and both were correct at the time.

---

## What this changes

- **C-053 keeps its numbers within their bands but loses its false precision.** The manual must
  print the band, or print a rounded number and say the sample is 31 days.
- **C-083's damage assessment was overstated for this claim.** It recorded ES and NQ as 20% and 23%
  too wide. The faithful rebuild gives 13% and 16%, and neither is outside the measurement's own
  uncertainty. That entry needs correcting, and the correction matters more than the original
  finding did.
- **C-055 and C-056 are now stale, and not in a small way.** C-055's closing comparison and all of
  C-056 are built by dividing a measured excursion by these floors. Both the floors and the
  excursions were computed on pooled data. C-056's headline, that the typical three-hour move falls
  short of 1R inside New York hours, was ES 0.86R / GC 0.92R / NQ 0.83R. Holding the old excursions
  and substituting only the new floors moves those to roughly 0.98 / 0.93 / 0.99. **The gap that
  claim is about very nearly closes.** The excursions themselves still need rebuilding before
  anything is concluded, and until that is done neither claim should be quoted.

## Limits

31 to 41 trading days per product. The bands are wide because that is what 31 days buys, and no
amount of care in the query narrows them. Gold could be measured over 87 days but only by mixing
regimes, which trades one error for a worse one. **The honest position is that all six floors are
known to about plus or minus 15%, and that the next real improvement comes from waiting, not from
better analysis.**

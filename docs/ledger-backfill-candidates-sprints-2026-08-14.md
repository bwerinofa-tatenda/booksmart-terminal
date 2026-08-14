# Ledger backfill candidates: the two sprint documents and the calibration record

**Written 2026-08-14.** These are proposals for `docs/market-dynamics-ledger.md`, section 4 of which
lists all three of these bodies of work as "Not started". **Nothing here has been written into the
ledger.** Another writer owns that file. This document is a queue.

**What was read.** `docs/tape-svi-sprint-2026-08-06.md` (627 lines, including its D169 to D218
decision table, closed to new numbers on 2026-08-14 by D241), `docs/vp-dp-sprint-plan.md` (482 lines,
VD1 to VD14), and the calibration and regime-ladder material, which is not one file:
`docs/es-calibration-plan.md`, `docs/nq-calibration-plan.md`, `docs/calibration-guide.md`,
`scripts/gc_regime_cdf.json`, `scripts/calibrate_regime_cdf.py`, the five product templates under
`config/templates/`, and the D162 and D118 rows in `docs/work-inventory.md`.

**Selection rule applied.** Only claims about how the market or the tape behaves. Decisions about
code, config, deploys, process and tooling were dropped unless a measured market fact sat inside
them, in which case only the fact was lifted. Where a row records that a headline number failed to
reproduce, the current claim is carried and the superseded one is named only when the correction is
itself the lesson.

**Every entry carries an evidence label from the fixed vocabulary** (*measured*, *convention*,
*mechanism*, *not measured and it matters*), a source with a line reference, a verbatim quote of the
sentence carrying the number, and an overlap note. Sample sizes are carried where the source has
one. Derived ratios show their inputs so they can be checked.

Two conventions of my own, stated so they are not mistaken for the sources' own words. A quote broken
by `[...]` is two fragments of one sentence; the omitted piece is always a dash the writing rules here
forbid me to reproduce, never a qualifier. Percentages and multiples that the source did not state are
marked "derived" and show their inputs.

---

## The three strongest

1. **A5 (calibration): gold's move distribution across nine horizons**, from `scripts/gc_regime_cdf.json`.
   Nine horizons, two quantities, 56,072 bars, and the ledger currently holds two horizons (2.6). It
   yields two separate insights: how displacement scales with time, and the ratio between range and
   displacement.
2. **A1 (calibration): the top-of-book table**, ES 17.86 against GC 1.96 and NQ 1.86 with n = 20.0M
   values, and ES the only one of the three whose touch changes across the session.
3. **A2 (calibration): the print-size tail**, where the measured p99.75 is 10, 10 and 6 contracts
   against shipped "large trade" thresholds of 100, 20 and 15.

Close behind: **B1**, gold's flow regime distribution, and **C1**, the doctrine on what a volume node
built on one-sided trade means on the retest.

---

# A. Calibration and the regime ladder

Two further regime-ladder candidates live under heading B, because their source file is the tape/SVI
sprint. They are B7 and B8.

## A1. The best bid and offer on ES is nine times the size of gold's or NQ's, and ES is the only one of the three whose touch changes across the session

**Evidence:** *measured*. n = 20.0M ES RTH values, both sides pooled, 7 weekdays.
**Source:** `docs/es-calibration-plan.md:188-198`, restated in `docs/work-inventory.md:327` (D162).

> **The ES touch figure was a guess, and it was wrong by ~140×.** Measured from `bbo_quotes` over the
> last 7 weekdays, full population (n = 20.0M ES RTH values), both sides pooled

| | mean | p50 | p90 | p99 | overnight mean |
|---|---|---|---|---|---|
| **ES** | **17.86** | 17 | 31 | 52 | 9.36 |
| GC | 1.96 | 1 | 3 | 7 | 1.85 |
| NQ | 1.86 | 2 | 3 | 5 | 1.61 |

> **Measure RTH, not "recent".** ES touch is the most session-sensitive of the three: RTH 17.86 vs
> **9.36** outside it, a clean 1.9×, where GC (1.96/1.85) and NQ (1.86/1.61) barely move.

The resting size at the best price is a different market on ES than on the other two. ES shows about
18 contracts at the touch in the cash session and 9 overnight; gold and NQ show about 2 at any hour,
with a median of 1 on gold. So a resting order of 5 lots is invisible on ES and sits at roughly the
99th percentile of gold's touch. The session sensitivity is the part a desk would get wrong by
instinct: the product with the deepest book is also the only one that halves overnight, and a
threshold set on an unqualified "recent" window lands on the wrong number by a factor of two. The
source records that this happened: the first run of the measurement drew 22:34Z to 04:34Z, entirely
outside RTH, and returned about 22 rather than about 45 for the derived quantity.

**Overlap:** touches 1.7 and 1.9 (p99 of *all* resting levels, NQ 28 and gold 11 overnight, gold 27
at the open) and 1.6 (gold's touch flickers four times as much as ES's). Different quantity: this is
L1 only, on 20M samples over seven days, and it adds ES, which 1.7 and 1.9 do not cover. It also
supplies a mechanism for 1.6: a touch holding one contract is rewritten by any small order.

## A2. A large trade in these futures is a handful of contracts, and every shipped threshold sits two to ten times above the tape's own extreme

**Evidence:** *measured*. GC distribution over 844k prints; the p99.75 comparison over 10 days.
**Source:** `docs/es-calibration-plan.md:41-42` and `:158`; `docs/work-inventory.md:327` (D162).

> | Print size p50/p90/p95/p99/**p99.75**/p99.9 | 1 / 3 / 5 / 10 / **20** / 30 (avg 1.63) | DB `trades`, 844k prints |
> | Volume share of prints ≥20 | **5.3%** | DB `trades` |

> The p99.75 rule was never the rule that produced any shipped value. Measured over 10 days,
> print-size p99.75 is **ES 10 / GC 10 / NQ 6**; the shipped 100 / 20 / 15 are **notional-parity**
> values (GC 20 = $8.10M, NQ 15 = $8.24M) wearing a percentile label.

The print distribution is extraordinarily compressed. Half of gold's prints are one contract, 99% are
10 or smaller, and the largest one in four hundred is 10 to 20 depending on the window. The tail
carries real weight even so: prints of 20 or more are one in four hundred and carry 5.3% of volume.
The second measurement is the interesting one, because gold's own p99.75 read 20 in the July window
and 10 in the later ten-day window, which is a halving of the same statistic on the same product; a
reader should treat "the largest quarter percent of prints" as a number with a window attached, not a
constant. What ships as a "large trade" alert is therefore not a percentile of anything: gold fires at
2.0 times its own p99.75, NQ at 2.5 times, and ES fired at 10.0 times until it was moved to 25.

**Overlap:** extends the incidental note in 2.3's control section ("the median trade on all three
products is **one contract**, and the mean is between 1.09 and 1.29"). This adds the whole upper tail,
the volume share of the tail, and the cross-product p99.75. Also touches 3.14's closing sentence,
which already warns that anything anchored above p99 should come from `minute_bars` rather than from
the trade record; that warning applies directly to the p99.75 print anchor.

## A3. Gold quotes a five tick spread while showing one contract at the touch

**Evidence:** *measured*. 5.15M quotes.
**Source:** `docs/es-calibration-plan.md:43-44`.

> | Top-of-book depth p50/p75/p90/p99 | 1 / 2 / 3 / 5 (avg 1.8/side) | DB `bbo_quotes`, 5.15M quotes |
> | Avg spread | **5.2 ticks ($0.52)** | DB `bbo_quotes` |

Gold's tick is $0.10 and its average spread is five of them. So the quoted market is not a one tick
market, and crossing it costs about $52 per contract before any slippage. Read with the depth figure
on the line above it, the picture is a market that is wide and thin at the same time: a trader lifting
two contracts is usually taking the whole displayed offer. This is also the number that makes the
platform's own $0.50 price tolerance sensible, since that band is one average spread.

**Overlap:** none directly. It sits under 1.6, which measures how often the two views of gold's best
price disagree but not what the best price costs to cross. It is also the missing denominator for 1.7
and 1.9, which give resting size without spread.

## A4. Which of the three products moves most depends entirely on whether you count in points or in percent

**Evidence:** *measured* for gold's own tape; the ES and NQ figures are vendor ATR readings rather
than this system's measurements, and the source flags them M and M-H rather than H.
**Source:** `docs/es-calibration-plan.md:73-75` and `docs/nq-calibration-plan.md:73-75`.

> | ATR(14) | $120 = 2.87% | **100.3 pts = 1.33%** | ES vol% ≈ half of GC → ATR- and price-fraction diverge ~2.2× |

> | ATR(14) | $120 = 2.87% | **738 pts = 2.47%** (20d ADR 858 = 2.87%) | ATR% ≈ GC's → families agree |

Gold's average true range is 2.87% of its price, NQ's is 2.47%, and ES's is 1.33%. In percentage
terms ES is half as volatile as the other two, and gold and NQ are near twins. Any threshold carried
between products has to declare which frame it is in, because the two frames disagree by a factor of
2.2 on ES and by almost nothing on NQ; the source says so directly in its NQ plan, that "the families
rarely fight here, unlike on ES". For a risk reader this is the cleanest single statement of why one
contract of ES is not one unit of anything shared with the other two.

**Overlap:** none. The ledger has no volatility-normalisation entry. It is the natural companion to
A6, which gives the notional of one contract.

## A5. Gold is a random walk out to about an hour and slightly faster than one beyond it

**Evidence:** *measured*, with a stated limit on the two longest horizons.
**Source:** `scripts/gc_regime_cdf.json`, GCQ6, 2026-05-11 to 2026-07-10.

> "lookback_days": 60,
> "bar_count": 56072

> "5m": { "seconds": 300, "n_samples": 53657, "displacement": { "grid": { "p50": 2.0, "p60": 2.6,
> "p70": 3.3, "p80": 4.3, "p90": 6.1, "p95": 8.0, "p99": 13.5 } } }

> "24h": { "seconds": 86400, "n_samples": 42591, "displacement": { "grid": { "p50": 45.8, "p60": 58.5,
> "p70": 74.9, "p80": 95.4, "p90": 125.8, "p95": 144.6, "p99": 174.61 } } }

Net displacement is `|close[t] - close[t - window]|` with the anchor bar required to exist exactly,
so no window straddles a gap. The median across all nine horizons runs 2.0, 2.9, 3.5, 4.9, 7.0, 14.6,
22.8, 30.3 and 45.8 dollars at 5m, 10m, 15m, 30m, 1h, 4h, 8h, 12h and 24h. **Derived:** from 5 minutes
to 1 hour the median grows 3.5 times over 12 times the clock, against 3.46 for a pure random walk,
which is agreement to under 2%. Over the full span it grows 22.9 times over 288 times the clock,
against 17.0 for a random walk, an implied exponent of 0.55 rather than 0.50; so gold's longer moves
compound a little faster than chance, which is what a mild trend looks like.

**The shape of the distribution is constant over the same range and then compresses.** Derived p99
over p50: 6.75, 6.69, 6.80, 7.02, 7.34, 6.74, 5.59, 4.27, 3.81 across the nine horizons. So from five
minutes to four hours the tail sits a little under seven times the median, and only past eight hours
does it fall in.

⚠️ **The two longest rows cannot carry a p99.** The samples are rolling windows: 42,591 of them at 24h
over 60 days is about 60 independent observations, so the 24h p99 is one or two episodes and the
compression at 12h and 24h may be sampling rather than market. The 5m to 1h rows have 1,440 to 17,280
independent windows and are safe. One contract, one 60 day window, and gold trended through part of
it.

**Overlap:** extends 2.6, which gives range only, at 15 and 30 minutes only, on all three products.
This is gold only but covers nine horizons and adds displacement, which the ledger has nowhere. It
independently reproduces 2.6's headline: derived from this file, the 15 to 30 minute range step is
11.9 / 8.5 = 1.40 against 2.6's measured 1.38 on a different source and a different window.

## A6. Gold travels about two and a half dollars of range for every dollar it ends up moving, and that ratio holds from five minutes to a day

**Evidence:** *measured*, derived from two grids in one file.
**Source:** `scripts/gc_regime_cdf.json`, the `displacement` and `range` grids of all nine windows.

> "range": { "anchor_percentiles": { "p97.7": 16.3, "p99.7": 28.9 }, "grid": { "p50": 5.0, "p60": 5.8,
> "p70": 6.7, "p80": 8.0, "p90": 10.3, "p95": 12.8, "p99": 20.7 } }

The file reports, for the same spans, both the net displacement and the high-to-low range. **Derived**
median range over median displacement, horizon by horizon: 2.50, 2.41, 2.43, 2.43, 2.43, 2.41, 2.35,
2.17, 2.25. The ratio is essentially flat at about 2.4 across a span of three orders of magnitude in
time. Read plainly, the typical stretch of gold tape covers about two and a half times as much ground
as it keeps, at any horizon a trader might hold for; a five minute window that ends $2 higher has
usually swung $5. A target set from a range figure and a stop set from a displacement figure are
therefore not on the same scale, and the correction between them is roughly a factor of 2.4 rather
than something that has to be measured per horizon.

**Overlap:** none directly. 2.6 measures range and 2.11 records that range goes as the square root of
time while volume goes linearly; neither has the range-to-displacement relation. This also supplies
the honest reading of A5: displacement and range scale together, so the persistence in A5 is not an
artefact of measuring the wrong one.

## A7. The gold ladder in force was not monotone in the horizon, so the same word meant a rarer event at thirty minutes than at fifteen or at sixty

**Evidence:** *measured*, and the correction is the lesson.
**Source:** `scripts/calibrate_regime_cdf.py:77-83`.

> Re-derived 2026-07-28 (#129 / D118). The anchors are now a SCHEDULE, not a per-window measurement:
> linear in log2(window seconds), p85 -> p63 for drift and p96 -> p86.5 for trend across 5m..24h. The
> values this replaces were read off GC's 60d CDF one window at a time and were not monotone [...]
> 30m sat at p95.5, above both 15m (p89.9) and 1h (p89.7) [...] so a 30m read was less likely to leave
> BALANCED than either neighbour, and the five short rungs labelled BALANCED 88-97% of the time.

The rungs that decide whether gold is called balanced, drifting or trending were round dollar figures
on a coarse grid ($10 at 5m through 15m, $20 at 30m and 1h, and so on), while the underlying
distribution grows smoothly with the horizon. The consequence was not a small mismatch: the same $10
rung sat at the 97.5th percentile of five minute moves and the 89.2nd percentile of fifteen minute
moves, and the step to $20 at thirty minutes overshot so far that a thirty minute reading was harder
to move off BALANCED than either of its neighbours. Five of the nine horizons returned BALANCED
between 88% and 97% of the time, which is a label that carries almost no information. The fix was to
stop reading the rung off the distribution one horizon at a time and to impose a smooth percentile
schedule instead.

**Overlap:** touches 2.3's ruling that the neutral band is each product's own p67, which is the same
idea applied to a different statistic. Nothing in the ledger yet says that a ladder in price units
cannot hold one meaning across horizons.

## A8. "Drifting" is deliberately a common event at long horizons and a rare one at short ones

**Evidence:** *convention*.
**Source:** `scripts/calibrate_regime_cdf.py:73-85`, and the `implied_label_freq` blocks of
`scripts/gc_regime_cdf.json`.

> Per-window lock anchors (drift_anchor, trend_anchor). A target's rung locks at the value its OWN CDF
> takes at the window's anchor percentile (vol rungs matched on the range CDF) [...] this is what
> makes the ladder cross-asset comparable.

> _ANCHOR_LO, _ANCHOR_HI = 85.0, 63.0        # drift / elevated, 5m -> 24h
> _TREND_LO, _TREND_HI = 96.0, 86.5          # trend / expanded, 5m -> 24h

The rung is not a price, it is a percentile of that product's own distribution, and the percentile
slides with the horizon: the drift rung is the 85th percentile at five minutes and the 63rd at
twenty-four hours, with the trend rung sliding from the 96th to the 86.5th. So at five minutes only
the top 15% of moves are called drift and at a day the top 37% are. This is a choice, not a
measurement, and a reader has to know it: the same label does not describe the same rarity at two
horizons, and it was made that way on purpose so that a long horizon is not permanently balanced. The
schedule is linear in the logarithm of the window length, which is why the intermediate values are not
round numbers.

**Overlap:** none. It is the missing definition behind any ledger entry that uses the words BALANCED,
DRIFT or TRENDING, including B7 below.

## A9. Gold's net delta accumulates almost exactly as a random walk, and the same ladder for ES and NQ has never been measured on ES or NQ

**Evidence:** *measured* for gold; ***not measured and it matters*** for ES and NQ.
**Source:** `docs/es-calibration-plan.md:48` and `:225`; `config/templates/es-draft.yaml:128` and
`config/templates/nq-draft.yaml:135`.

> | \|net delta\| p95 per tf | 5m 221 · 10m 344 · 15m 431 · 30m 619 · 1h 866 · 4h 1554 · 8h 1839 | DB `delta_metrics` |

> **Delta floors = p95 of |net delta| per timeframe** [...] Interim seed = ×8.5 ADV ratio; lock =
> measured ES p95 from `delta_metrics`.

Gold's 95th percentile of net signed volume runs 221 contracts over five minutes and 1,839 over eight
hours. **Derived:** that is 8.3 times over 96 times the clock, against 9.8 for a random walk, so
order-flow imbalance accumulates very slightly more slowly than chance; a trader waiting for a longer
window to produce a proportionally bigger imbalance will be disappointed in the same way and for the
same reason as with price. The second half matters more for anyone reading an ES or NQ number: their
floors are gold's multiplied by an average-daily-volume ratio, 8.5 for ES and 3.1 for NQ, and the
templates still label them interim at confidence M. No ES or NQ delta percentile has been measured
into them.

**Overlap:** B8 below is the direct test of these floors against the tape and it confirms the gold
figure independently. Touches 2.3, which measures signed imbalance as a share of bucket volume rather
than in contracts.

## A10. One contract is a different amount of money on each product, and the spread is 50%

**Evidence:** *measured*, from the tape's own prices.
**Source:** `docs/work-inventory.md:331` (the D162 working).

> (ES 7372 × $50, GC 4049 × $100, NQ 27481 × $20): GC 20 = **$8.10M**, NQ 15 = **$8.24M**

At those prices one contract carries about $369k of notional on ES, $405k on gold and $550k on NQ.
**Derived** from the same figures: NQ is 1.49 times ES per contract. So a position of equal contract
count across the three is not a position of equal size, and the ordering is not the one a desk would
guess from either price or tick value. This is the arithmetic behind the house rule that a large trade
threshold is set by notional parity rather than by contract count.

**Overlap:** none. It is the missing denominator for any cross-product sizing statement, and it pairs
with A4, which gives the same comparison in volatility rather than in money.

## A11. Gold puts 46% of its volume into the six and a half hours of the New York cash session

**Evidence:** *measured*, 30 trading days.
**Source:** `docs/es-calibration-plan.md:45-47`.

> | Per-minute volume avg/p50/p90 | 91 / 55 / 193 | DB `minute_bars` |
> | Per-5-min volume avg/p50/p90 | 451 / 299 / 931 | DB `minute_bars` |
> | RTH (09:30–16:00 ET) volume share | **46%** | DB hourly shape |

Gold trades a median of 55 contracts a minute and a mean of 91, so the distribution is strongly right
skewed and the average minute is not the typical minute. Just under half its volume falls in the six
and a half hour cash session, which is 27% of the trading day, so the concentration is real but far
from total; the other 54% is spread across the remaining seventeen and a half hours. Read against the
ledger's existing session tables, this is the whole-day denominator those tables lack.

**Overlap:** supports 2.2 and 2.11 rather than adding to them; both already measure gold's session
shape and both warn that where the cuts fall changes the answer. The per-minute mean of 91 also agrees
exactly with a completely independent August measurement, the 91 contracts per ticked minute for GCZ6
in `docs/tape-svi-sprint-2026-08-06.md:72`.

---

# B. `docs/tape-svi-sprint-2026-08-06.md`

## B1. Gold's flow sits in different states than the index futures' flow, and two of the eight states almost never occur

**Evidence:** *measured*. 1,503 buckets across three products over 7 days.
**Source:** `docs/tape-svi-sprint-2026-08-06.md:434-445`, with the correction at `:424-432`.

> Observed regime distribution over 7 days:

| Regime | ES | GC | NQ |
|---|---|---|---|
| NEUTRAL | 73.4% | 51.9% | 65.9% |
| DRIFT_LONG | 12.9% | 5.9% | 5.6% |
| DRIFT_SHORT | 4.0% | 28.0% | 7.8% |
| CHOPPY | 6.2% | 0.3% | 17.3% |
| ABSORBING | 0% | 11.5% | 0% |
| WARMING_UP | 3.5% | 2.4% | 3.4% |
| TRENDING_LONG | **0%** | **0%** | **0%** |
| TRENDING_SHORT | **0%** | **0%** | **0%** |

The three products do not distribute their flow the same way at all. ES is neutral three quarters of
the time; gold is neutral only half the time and spends 28% of its buckets drifting short, seven times
ES's rate in that state. Gold is the only product that ever reads ABSORBING, at 11.5%, and NQ is the
only one that is meaningfully choppy, at 17.3% against gold's 0.3%. The two trending states are
effectively empty on all three, which the sprint later corrected to "not literally zero": the same
window carries three TRENDING_LONG rows on gold, so the table reads 0% at one decimal place rather
than recording no occurrences. A reader should take from this that sustained one-sided flow at this
scale is a genuinely rare event, on the order of one bucket in two hundred, and that everything else a
flow reading says is a statement about degree.

⚠️ The zero rows are partly an artefact of a shared threshold, which B2 explains, so do not read
"trending never happens" as a pure market fact until it is re-measured on the per-product thresholds
that shipped on 2026-08-13.

**Overlap:** strongly complementary to 2.3, which finds gold's buckets about 1.7 times as lopsided as
the index futures'. Two different statistics, same conclusion, which is worth saying in both.

## B2. The extreme of the flow-imbalance statistic is twice as large on gold as on ES, and one number was serving all three products

**Evidence:** *measured*. 7 days of `svi_metrics`, n = 698 / 353 / 553.
**Source:** `docs/tape-svi-sprint-2026-08-06.md:424-432`, with the earlier claim at `:415-419` and the
live-trigger figure at `:661`.

> Over 7 days of `svi_metrics`, p95 of `|signed_pressure_short|` is **GC 0.1316 (n=698), ES 0.0647
> (n=353), NQ 0.0753 (n=553)**.

The 95th percentile of the short-window pressure reading is 0.132 on gold against 0.065 on ES and
0.075 on NQ, so gold's flow runs about twice as one-sided at the same rarity. The same window puts
ES's 99th percentile at 0.1059 and NQ's at 0.1412, and the seven day maximum at 0.1805 on ES and
0.1653 on NQ, so the whole ES distribution lives inside gold's upper half. A single threshold of 0.13
was applied to all three; on gold it sat exactly at p95 where it was designed to sit, on NQ between
p95 and p99, and on ES beyond p99. The trap this documents is not that the number was stale, it is
that it was correct for the product it was fitted to and had no per-product override path, so two
products silently inherited a gate they could not reach.

**Overlap:** 3.12 already cites the 0.1316 figure and measures how much it moves between windows (12%
across three windows), so this entry must be written to agree with it and to carry the same caveat.
2.3 gives the same product ordering on a related statistic. The correction it supersedes, at `:415`,
quoted GC 0.110, ES 0.085, NQ 0.076 and is worth naming only because the ES and NQ values moved in
opposite directions when re-measured.

## B3. Gold restructures its book about five times as often as ES, and the events arrive in bursts separated by hours

**Evidence:** *measured*, 24 hours, from `liquidity_dynamics` (46,158 rows all time).
**Source:** `docs/tape-svi-sprint-2026-08-06.md:518-522` and `:533-539`.

> | GCZ6 | 19.33 | 15.25 | **34.6** |
> | NQU6 | 7.54 | 5.83 | 13.4 |
> | ESU6 | 4.54 | 2.75 | 7.3 |

> This matters because arrival is **bursty**. Median gap 0.0s, but:

| | mean gap | max gap |
|---|---|---|
| ESU6 | 483.9s | **43,000.9s (11.9h)** |
| NQU6 | 268.0s | 16,912.0s (4.7h) |
| GCZ6 | 103.8s | 15,496.8s (4.3h) |

Detected stacking and pulling events fire 34.6 times an hour on gold, 13.4 on NQ and 7.3 on ES, so
the thinnest book produces by far the most visible restructuring. The arrival pattern matters as much
as the rate: the median gap between events is zero, meaning they come in clusters, while ES went
almost twelve hours without one at some point in the same day. So a trader watching this surface sees
either several events at once or nothing for hours, and "nothing on screen" is the normal quiet state
rather than a fault.

⚠️ Both the rate and the gap are detector-dependent: the size threshold that decides what counts as a
stack or a pull is set per product and, per `docs/es-calibration-plan.md:196`, was known to be loose
on ES and NQ at the time. So the ordering is safe and the absolute rates are not.

**Overlap:** the same ordering as 1.6 (gold's touch flickers about four times as much as ES's) on a
different instrument, which strengthens both. It is the opposite ordering to 1.8, where NQ leads on
total book churn; 1.8 already explains why those are different phenomena and this is a third one.

## B4. The volume the tape misses is the busy volume, and how much bias that is depends on whether the clock is held fixed

**Evidence:** *measured*, 7 days to 2026-08-12, all three products, full outer join of tick minutes
against bar minutes. **The disagreement with the existing entry is the point of this candidate.**
**Source:** `docs/tape-svi-sprint-2026-08-06.md:29-33` and `:66-78`.

> Dark minutes carry **1.27x to 2.32x** the volume of captured ones, so outages preferentially miss the
> **busiest** minutes and every percentile or floor derived from observed tick minutes **understates
> the upper tail**.

| Product | source | ticked min | dark min | vol/ticked min | vol/dark min | **dark / ticked** |
|---|---|---|---|---|---|---|
| ESU6 | live | 4,075 | 1,521 | 428 | 994 | **2.32** |
| NQU6 | live | 3,522 | 1,674 | 245 | 487 | **1.99** |
| GCZ6 | live | 3,541 | 1,513 | 91 | 116 | **1.27** |

The stored tick tape holds 40.8% of ES volume, 57.5% of gold's and 44.1% of NQ's over the week, split
into whole dark minutes (34.8% to 46.6% of volume) and partial loss inside minutes that were captured
(7.7% to 12.6%). The rider is that the missing minutes are the busy ones, by a factor of 1.27 on gold
and 2.32 on ES.

🔴 **That factor disagrees with the ledger's own 3.14**, which measured the same idea on ES over a
nearly identical nine day window and found uncovered minutes carrying 21% more volume, not 132% more.
The obvious candidate explanation is that this table pools all twenty-four hours while 3.14 is RTH
only, so the pooled figure is scoring outages that land in the busy part of the day against an average
that includes the overnight; if that is the whole story, the within-session bias is the smaller number
and most of the 2.32 is the clock. **Not tested.** The control is one query, splitting this table by
session.

**Overlap:** heavy, with 3.7 and 3.14, and that is why it is worth adding rather than skipping: it
extends 3.14 to all three products and to a whole-versus-partial decomposition, and it produces a
number that contradicts 3.14's. Per the ledger's own rule, both stay and each notes the other.

## B5. The depth feed loses messages where the trade feed does not, by two orders of magnitude

**Evidence:** *measured*, one 3h53m window.
**Source:** `docs/tape-svi-sprint-2026-08-06.md:94-95`.

> The book tape is lossy in the same window: queue-overflow drops were **mbp 50,625, mbo 39,194, bbo
> 18,020 against trade 742**.

In the same period the market-by-price stream dropped 50,625 messages to queue overflow and the trade
stream dropped 742, a ratio of 68 to 1. The mechanism is simply arrival rate: the book generates far
more messages than the tape does, which the ledger already measures directly at 15 to 55 depth edits
per second. The consequence for anyone designing a study is that the two records are not equally
trustworthy: a trade-side conclusion and a book-side conclusion from the same window carry very
different amounts of missing data, and the book side has no equivalent of the bar record to repair it.

**Overlap:** quantifies a consequence of 1.8 (depth edits per second by product) and extends 3.14,
which establishes that the trade record has permanent holes; this says the book record's holes are far
larger and have no second source at all.

## B6. A measurement taken at the quietest hour does not refute an incident filed at the busiest, and on ES that is a factor of twenty-two

**Evidence:** *measured*, one day, trade row counts by UTC hour.
**Source:** `docs/tape-svi-sprint-2026-08-06.md:658` and `:720` (D203).

> It is the clock: ESU6 carries 12,314 trades in the 05Z hour against 271,675 at 14Z (22x; NQ 11x,
> GC 2.2x), the close was taken at `19:09Z`, and this row's incidents were at `05:23` and `08:07`.

The hour-of-day swing in the number of prints is a product signature: twenty-two to one on ES between
05Z and 14Z, eleven to one on NQ, and only 2.2 to one on gold. Gold is much the flattest of the three
across the clock, which is consistent with its volume concentrating around the pit open rather than
the New York equity morning. The lesson the source draws from it is a study-design one and it
generalises: a defect that reproduces at 05:23Z and is checked at 19:09Z has been checked against an
hour twenty-two times more favourable, and a "does not reproduce" from that check is not a refutation.
The same holds for any threshold, rate or alert count validated at a single time of day.

**Overlap:** 2.11 already carries a wider hourly measurement (ES 418 contracts at 19:00 ET against
16,648 at 10:00, about 40x, and gold about 6.6x, citing
`docs/trader-manual/findings/volume-thresholds-2026-08-05.md`). This one is on print counts rather than
volume and adds NQ, which that study's quoted figures do not include. Its real value is the
methodological rule, which the ledger states nowhere.

## B7. The gold ladder in force reads the market as quieter than it was designed to, and the miscalibration grows with the horizon

**Evidence:** *measured*, 30 days per product, and one contract-selection trap that has to be carried
with it. **Source:** `docs/tape-svi-sprint-2026-08-06.md:213-223` and `:244-249`.

> | 5m | p85 | **+6.3** | +4.8 | +4.5 | +3.2 |
> | 8h | p67.3 | **+10.9** | +1.0 | +2.0 | +0.1 |

> Measured GC 5m BALANCED is 90.8%. NQ is the best calibrated of the three, within about 4 points
> everywhere.

Each rung is supposed to sit at a designed percentile of that product's own distribution. Measured
against thirty days of tape, every rung on every product sits above its design, meaning the market is
being called balanced more often than intended; gold on a 30 day window is the worst, 6.3 percentile
points high at five minutes and 10.9 high at eight hours, while NQ is within about 4 points
everywhere. So gold reads BALANCED 90.8% of the time at five minutes against a designed 85%.

⚠️ **Carry the trap with the number.** The 30 day gold figure was measured on GCQ6, a contract whose
bars stop on 2026-08-03, because the loader picks one volume-dominant contract for the whole window.
Shortening the window to reach the live contract leaves only about 3.3 days, whose long horizon rows
are roughly three independent observations and were correctly not treated as evidence.

**Overlap:** the direct measurement of A8's convention, and it needs A7 to be read correctly. Touches
3.1 (pooled history spans a contract roll), which the trap above is a fresh instance of.

## B8. The same fixed delta floor is a one-in-ten event on gold and a one-in-three event on ES

**Evidence:** *measured*, 30 days per contract.
**Source:** `docs/tape-svi-sprint-2026-08-06.md:225-234`.

> | 5m | 150 | 4.96% | 10.5% | 31.9% | 19.2% |
> | 30m | 300 | 7.68% | 21.8% | 39.9% | 27.2% |
> | 1h | 400 | 9.13% | 19.1% | 41.9% | 30.1% |

> The floors demand 150 to 800 contracts and GC delivered 3 to 369.

A flat floor of 150 contracts of five minute net delta is exceeded 31.9% of the time on ES, 19.2% on
NQ and 10.5% on the live gold contract, so one threshold produces three completely different event
rates. Two further readings sit inside the table. The gold column splits by contract, 4.96% on GCQ6
against 10.5% on GCZ6, which is a two-fold difference between two contracts of the same product and a
warning against pooling across a roll. And the gold figure independently confirms A9: if gold's p95 of
five minute net delta is 221 contracts, a floor of 150 should be exceeded a little over 10% of the
time, and it is exceeded 10.5%.

**Overlap:** the empirical test of A9's ladder, measured on a different table and a different window.
Touches 3.1 on the contract-roll point.

## B9. Most strikes in the gold options chain never trade, and the feed reports them anyway

**Evidence:** *measured*, one 3h53m window, cross-checked against an earlier 1,392 interval sample.
**Source:** `docs/tape-svi-sprint-2026-08-06.md:86-89`.

> The 32,119 are chain snapshots of untraded strikes returning price 0 and size 0, exactly as
> `0fe47fe` measured over 1,392 intervals.

In just under four hours the options path emitted 32,119 snapshots carrying a price of zero and a size
of zero, against 191,726 real trade messages on the futures side. Those are strikes that exist in the
chain and did not trade. The practical reading is that an options chain is mostly empty at any moment
and that a zero in it means "no interest here", not "missing data"; a study that counts chain rows is
counting listings rather than activity.

⚠️ The counter carries no instrument attribution, so the attribution of these rows to the gold chain
rests on the earlier measurement rather than on this window.

**Overlap:** touches 3.10, which measures how the three products' options feeds differ in their hours.
Nothing in the ledger yet says how much of a chain is inert.

## B10. Two measurements of how fast the book updates disagree, and the disagreement is unresolved

**Evidence:** *measured*, but in conflict. Filed so it is not re-derived from either half alone.
**Source:** `docs/tape-svi-sprint-2026-08-06.md:574-582`, against the ledger's own 1.8.

> **Measured directly instead**, restart to first regime row, 25-26 clean observations per product:

| | median warm-up | mean | implied frames/sec |
|---|---|---|---|
| NQU6 | **10.2 min** | 12.3 | 4.90 |
| ESU6 | **13.7 min** | 18.1 | 3.64 |
| GCZ6 | **16.5 min** | 20.3 | 3.03 |

Inferring a book-update rate from how long a 3,000 frame buffer takes to fill gives NQ 4.90 per
second, ES 3.64 and gold 3.03. The ledger's 1.8 measures the depth wire directly and gets NQ 55.1,
gold 29.9 and ES 14.9 edits per second, which puts gold above ES rather than below it and is an order
of magnitude larger throughout. Capture is capped at 10 frames per second by a 100 ms timer, which
explains the level but not the reordering: at 29.9 edits per second gold should fill nearly every 100
ms slot and approach the cap, and it measures 3.03. The same sprint withdrew an earlier ES figure of
10.43 frames per second on exactly this reasoning, that a number above the cap cannot be a frame rate.

⚠️ **Do not lift either number as the book update rate until one query reconciles them.** The
candidate explanations are that the warm-up path is not counting what it appears to count, or that the
100 ms sampler is being starved by something other than message arrival.

**Overlap:** contradicts 1.8's product ordering. If the ledger takes this, it belongs beside 1.8 as an
open disagreement rather than as a second measurement of the same thing.

---

# C. `docs/vp-dp-sprint-plan.md`

This document is mostly design and code. Three of its findings are about the market, one is about how
a profile is built, and one is a data-quality warning that any study of stored profiles needs.

## C1. A high volume node built on two-way trade and one built on one-sided trade look identical and behave differently on the retest

**Evidence:** *convention*, the desk's own reading, with the outcome half ***not measured and it
matters***. **Source:** `docs/vp-dp-sprint-plan.md:47-49`, transcribing
`docs/feature-requests-operator-workflow.md:74-81`.

> The decision it serves is concrete: when price returns to a known high volume node, do you expect it
> to hold or to break through. A node built on balanced two-way trade is a genuine acceptance area and
> tends to hold. A node of the same height built almost entirely on one side is a node where one side
> was absorbed, and it behaves differently on the retest. The two profiles read together carry that
> distinction; either one alone does not.

Volume at a price says where trade happened; it cannot say who won there. Two nodes of identical
height mean different things depending on whether the volume was two-sided agreement or one side being
absorbed, and only the signed profile separates them. The trading decision this serves is stated
narrowly and is worth keeping narrow: on a return to a known node, expect the balanced one to hold and
treat the one-sided one as different. The source is the operator's own reading of a surface he uses;
**no measurement of what price actually does on the retest exists here**, and none is claimed.

**Overlap:** the same shape as 1.1, which distinguishes a level that was filled from one that was
cancelled and notes they are identical on a depth ladder and opposite in meaning. This is that
distinction applied to a completed profile rather than to live depth, and pairing them in the manual
would be strong.

## C2. A stored volume profile is not a session, because a restart truncates it silently and nothing on the row says so

**Evidence:** *mechanism*, with *measured* coverage figures.
**Source:** `docs/vp-dp-sprint-plan.md:641`, with the counts at `:180`.

> `price_buckets` and the session extremes are populated only by live `on_trade()` (`tracker.py:79-88`)
> and cleared by `reset_session()` (`:149-164`); `seed_bar()` (`:90-133`), the only method that could
> rebuild from history, has zero call sites in `src/booksmart`. So any mid-session restart silently
> truncates the profile and the snapshot carries no partial marker.

> Bucket counts measured 2026-07-23 (`docs/work-inventory.md:1434-1459`): GCQ6 **41 buckets** at 100.0%
> session coverage, ESU6 **13** at 37.6%, NQU6 **24** at 46.6%.

A stored volume profile is built only from ticks that arrived while the process was running, is
cleared at the session boundary, and has no path to rebuild itself from history. Any restart therefore
removes part of the session from the profile, and the stored row carries no field saying which part or
how much. The measured coverage shows this is not a rare edge: two of three products' snapshots on the
sampled day covered under half their session. Anyone studying stored profiles, or reading a POC or
value area off one, must check coverage first; a profile at 37.6% coverage is a profile of whichever
37.6% survived.

**Overlap:** the same shape as 3.14 for the trade record, and it should cite it. It is a distinct
mechanism: 3.14's holes come from flush loss, these come from a session-scoped accumulator with no
backfill path. It is also the reason the ES and NQ bucket counts in C3 cannot be trusted.

## C3. The price grid a volume profile is built on is the same fraction of price on all three products, and a different number of ticks on each

**Evidence:** *convention*, with the bin counts *measured* and one of them flagged
***not measured and it matters***. **Source:** `docs/vp-dp-sprint-plan.md:178-180`.

> Bin grid is `cluster_ticks x tick_size` (`docs/feature-requests-operator-workflow.md:116-127`): GC 20
> ticks = **$2.00**, ES 16 = **4.00 points**, NQ 60 = **15 points**.

The bin a profile counts into is $2.00 on gold, 4.00 points on ES and 15 points on NQ. **Derived**
against the prices in A10, those are 0.049%, 0.054% and 0.055% of price, so the grid is deliberately
one constant fraction of price rather than one constant number of ticks; the tick counts differ by a
factor of nearly four only because the tick sizes do. A gold session covered 41 of those bins, so
about $82 of price, which is a usable figure for how wide a day's trade is. The equivalent ES and NQ
figures, 13 and 24 bins, come from sessions 37.6% and 46.6% covered and are **not measured and it
matters**: the full-session bin count on ES and NQ is unknown.

**Overlap:** none. The ledger has no entry on how a profile is binned, and any statement it makes
about a POC, a value area or a node inherits this grid.

## C4. Spreading each side of the tape through the price grid and then adding is not the same profile as spreading the total

**Evidence:** *mechanism*.
**Source:** `docs/vp-dp-sprint-plan.md:365-369`, quoting
`docs/heatmap-architecture-decisions.md:1748-1752`.

> That is not a split *view*, it is how `seed_bar` distributes volume, and **the two sides' remainders
> divide differently, so summing after the spread is not the same number as spreading the sum.**

A bar's volume has to be distributed across the price bins it spanned, and the distribution leaves
remainders. Spreading buy volume and sell volume separately and then adding the two per bin gives a
different bin total than spreading the combined volume once. Neither is wrong, but they are different
profiles, and a study that reconstructs a profile from bars has silently chosen one. Anyone comparing
a reconstruction against a stored profile, or a client-side profile against a server-side one, needs to
match the order of operations before treating a difference as real.

**Overlap:** none. It belongs in section 3 with the other study-design entries, beside 3.5, which
covers scoring a mechanism against its own output.

## C5. Greyscale is the total and colour is the delta, read as a pair

**Evidence:** *convention*, the operator's own words.
**Source:** `docs/vp-dp-sprint-plan.md:694-696`, recovered from a session transcript and already
committed at `docs/feature-requests-operator-workflow.md:67-69`.

> the volume profile is on the right of the page, greyscale volume profile is the total volume profile
> and the color is delta volume profile, then the columns on the other side of price on the right are
> supposed to be resting liquidity

Two profiles are drawn at the same time and read together: an unsigned total in greyscale and a signed
delta in colour, on the same price rows. This is the reading convention C1's doctrine assumes, and it
is worth recording because the pairing is what carries the meaning; neither profile alone distinguishes
a balanced node from an absorbed one. A third column, resting liquidity, sits on the far side of the
price axis and is a different quantity again.

**Overlap:** supporting detail for C1. On its own it is thin, and it may be better folded into C1 than
given its own heading. Note also that the memory `manual-platform-detail-belongs-to-user-manual`
applies: how the surface is drawn belongs to the user manual, and only the reading convention belongs
here.

---

# Already in the ledger, checked and deliberately not proposed

These were found in the sources, look like candidates, and are already covered. Listed so the next
reader does not re-harvest them.

- **The short and long flow windows are one series averaged twice**, with the correlation floor of
  sqrt(10/50) = 0.447, the identical readings below ten buckets, and the standard-deviation ratio near
  sqrt(5). Covered by **2.4**, including the warm-up contamination that decided it
  (`docs/tape-svi-sprint-2026-08-06.md:729`, D212).
- **The volume bucket is a different length of time on each product**, and gold's is the longest.
  Covered by **2.1**, **2.11** and **2.13**; the sprint's "GC bucket ≈ 6.3 min of average tape"
  (`docs/es-calibration-plan.md:116`) is the same fact from the calibration side.
- **The median trade is one contract on all three products.** Covered by 2.3's control section.
- **Range goes as the square root of time.** Covered by **2.6** and **2.11**. A5 and A6 extend it
  rather than repeat it.
- **The three products' options do not keep the same hours**, and NQ's chain is RTH gated. Covered by
  **3.10**; the sprint's D210 is the mechanism behind it.
- **Everything in `docs/trader-manual/findings/`**, per the 2026-08-13 ruling in section 4. Where a
  candidate above touches one of those studies I have cited it by path rather than copying it.

---

# Surfaced, not patched

Found while reading. No code was touched, per the no-autonomous-fixes rule.

1. **The volume-profile restart truncation** (C2 above) is an open defect, already filed at
   `docs/work-inventory.md:1434-1459` and named as out of scope in the VP/DP sprint's §8. It is
   repeated here only because it invalidates stored profile data for study purposes, which is a
   consequence the defect row does not state.
2. **B4's disagreement with ledger 3.14** is unresolved and one query would settle it. It is not a
   code defect; it is two measurements of one quantity differing by a factor of two.
3. **B10's two book-rate measurements disagree**, including in product ordering. Also not a code
   defect, but either 1.8 or the warm-up inference is measuring something other than what it is
   labelled.
4. **This file is invisible to git.** `docs/` is gitignored, so it needs a
   `!docs/ledger-backfill-candidates-sprints-2026-08-14.md` line in `.gitignore` to be tracked. I did
   not add it, because the instruction for this task was that the candidates file is the only write,
   and `.gitignore` is a file two concurrent sessions both append to.

# Where the opportunity is, by hour: measured 2026-08-04

**This finding overturns a verdict in chapter 2.** The timing work measured *volume* and called the
quiet hours dead. Volume measures how many people are there. It does not measure how far price
moves, and a trader is paid for movement. Measured on range instead, several hours the manual
called dead are among the best of the day.

**Query:** `minute_bars`, `source='history'`, 2026-05-01 → 2026-08-04, 30-minute buckets,
near-complete only (28 of 30 bars present), grouped by ET hour. Median range and median volume per
bucket. n per hour: ES 52–72, GC 69–98, NQ 53–80.

---

## The three clearest cases

**Gold's overnight block out-ranges its own New York afternoon.**

| GC, ET hour | median range | | GC, ET hour | median range |
|---|---|---|---|---|
| 20:00 | 13.45 | | 13:00 | 9.35 |
| **21:00** | **18.60** | | 14:00 | 8.60 |
| 22:00 | 12.65 | | 15:00 | 9.40 |

The 21:00 ET bucket is the second-best range hour of gold's entire day, behind only the 09:00 open
and ahead of the 10:00 volume peak (17.70). It carries **half** the volume of that peak. In your
local time that is around 03:00, which is the window you named.

**ES gives the same movement at 02:00 as at 14:00, with one-sixth of the participation.**

| ES, ET hour | median range | median volume |
|---|---|---|
| 14:00 (New York afternoon) | 12.50 | 38,306 |
| **20:00 (Asia open)** | **12.25** | **6,024** |

**NQ at 20:00 ET beats three of its own RTH hours outright.**

Range 97.75 against 90.25 at noon, 91.00 at 13:00 and 77.75 at 14:00, on roughly a third of the
volume.

---

## Movement per unit of participation

Range per 1,000 contracts, best volume hour against the best overnight hour:

| | peak-volume hour | overnight hour | ratio |
|---|---|---|---|
| ES | 0.31 (10:00) | **2.03** (20:00) | 6.6× |
| NQ | 5.49 (10:00) | **17.66** (20:00) | 3.2× |
| GC | 4.00 (10:00) | **8.18** (21:00) | 2.0× |

Thin does not mean still. On all three products, a contract traded overnight is attached to several
times more price movement than a contract traded at the volume peak.

---

## The full picture

Two windows outside New York carry real range on every product.

**Asia open, 20:00–21:00 ET.** The strongest overnight window across all three. ES 12.25, NQ 97.75,
GC 18.60 at its 21:00 peak.

**London morning, 02:00–04:00 ET.** ES 8.38 to 10.50, NQ 57.25 to 74.88, GC 11.35 to 11.60. Steady
rather than spectacular, and it builds into the New York open rather than fading.

The genuinely quiet hours are narrower than the manual claimed. ES bottoms at 7.38 (00:00 and
23:00), GC at 6.20 (16:00, just after the New York close), NQ at 48.25 (06:00). Note that gold's
quietest hour of the day sits **inside** regular trading hours, not outside it.

---

## The honest counterweight

Thin books fill worse. A 12-point range at 6,000 contracts and a 12-point range at 38,000 contracts
are not the same trade, because the second one lets you in and out at the price you wanted.
**Slippage has never been measured on this system**, so the size of that penalty is unknown. The
finding here is that the *opportunity* exists overnight, which is not the same as saying the *net
result after costs* is equal. Treat the overnight windows as real and size for worse fills until
somebody measures them.

Two smaller cautions. The overnight sample is thinner because history coverage is worse there:
roughly 54 of a possible 130 buckets per ES hour survive the completeness gate, against 98 for
gold's best hour. And this is one volatility regime, May to August 2026.

---

## What this changes

1. **chapter 2's dead-time verdict is wrong as written** and has to be rebuilt on range. The hours it
   dismissed include the second-best range hour in gold's day.
2. **"Significance" cannot be a volume measure.** Weighting a window by participation weights it by
   how many people are watching, not by how much money is on the table.
3. **The overnight session needs its own treatment**, not a footnote. For gold it is not a lesser
   version of the day session, it is a comparable one.
4. **Not yet measured, and it should be:** whether a move made overnight continues into the New York
   session or gets reversed by it. That is the question that decides whether an overnight trade is
   held or closed at the open, and it is a read off the forward-path dataset the trade-management
   sprint already needs.

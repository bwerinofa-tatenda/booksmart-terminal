# Does the value-area construction change C-087? 2026-08-08

The second of the two follow-ups the value-area study records as owed. C-087 draws the value area
as the 15th to 85th percentile of volume, walking price upward. It calls that an approximation of
the classic contiguous band, and it says the classic band would settle whether the approximation
matters. This settles it.

**Short answer.** The verdict does not move. Every construction returns a null. **The one cell
C-087 leaves not excluded does move, and it changes sign.** Fading a departure below prior value,
held two hours, runs from **+11.6 to minus 6.7** depending only on how the value area is drawn.
That is an 18-point spread on a cell whose own standard error is about 6.

---

## 1. Four definitions, one variable moving at a time

| name | band | histogram |
|---|---|---|
| `p_typical` | percentile, 15th to 85th | one price per minute bar. **This is C-087.** |
| `c_typical` | classic contiguous, 70 percent | the same histogram |
| `p_spread` | percentile | volume spread across each bar's high-to-low range |
| `c_spread` | classic contiguous | the spread histogram |

**Why the second histogram is here, and it is not scope creep.** The classic band grows outward
from the point of control. Under the typical-price histogram that point holds **1.6 to 2.9 percent**
of the day's volume, on **4 to 10 minute bars out of 388**. It is the mode of a nearly flat
histogram. A contiguous band grown from it is a band grown from noise. A comparison against the
percentile band therefore tests the sparsity and not the construction.

| histogram | ES levels per day | GC | NQ |
|---|---|---|---|
| typical | 158 | 233 | 312 |
| spread | 287 | 677 | 1977 |

**The pipeline is verified.** `va_contiguous.py` computes the percentile band from the typical
histogram and reproduces `research.value_areas` on all 127 sessions. Both edges and the point of
control match, maximum difference 0.0000.

---

## 2. How far apart are the bands?

Distances are in C-053 noise floors, because the target and the stop are each one floor. A shift
smaller than one floor cannot move a barrier race.

| definition | product | median VAL shift | median VAH shift | days moving over one floor |
|---|---|---|---|---|
| `p_spread` | ES | 0.02 | 0.02 | **0%** |
| `p_spread` | GC | 0.02 | 0.02 | **0%** |
| `p_spread` | NQ | 0.02 | 0.01 | **0%** |
| `c_spread` | ES | 0.47 | 0.34 | 22% |
| `c_spread` | GC | 0.45 | 0.43 | 25% |
| `c_spread` | NQ | 0.55 | 0.36 | 24% |
| `c_typical` | ES | 0.65 | 0.45 | 43% |
| `c_typical` | GC | 0.62 | 0.61 | 46% |
| `c_typical` | NQ | 0.77 | 0.34 | **52%** |

**The percentile band does not care about the histogram at all.** Spreading each bar's volume
across its range moves the edges by two hundredths of a noise floor and moves no day past one
floor. That is a real robustness result for C-087 as published.

**The contiguous band is a different band.** On roughly half of NQ sessions it draws an edge more
than a whole noise floor away from where the percentile method draws it.

---

## 3. The definition changes what a crossing is

Anchors are crossings from inside prior value to outside it.

| definition | GC crossings | GC days | below value | above value |
|---|---|---|---|---|
| `p_typical` | 197 | 34 | 100 | 97 |
| `p_spread` | 190 | 34 | 99 | 91 |
| `c_typical` | 222 | 37 | 104 | 118 |
| `c_spread` | 187 | 32 | 77 | 110 |

On NQ the effect is larger than a count. `p_typical` gives 66 crossings below value against 25
above. `c_typical` gives 31 below against 44. **The two definitions do not agree about which side
of value the session spent its day on.**

---

## 4. The answer: the null holds under every construction

Pooled fade, three-hour limit, excess over a random entry on the same product on the same day.

| definition | product-days | trades | excess | 95% interval |
|---|---|---|---|---|
| `p_typical` | 62 | 355 | +5.4 | minus 3.8 to +14.5 |
| `p_spread` | 62 | 348 | +4.9 | minus 4.0 to +13.9 |
| `c_typical` | 65 | 356 | +8.6 | minus 0.5 to +17.8 |
| `c_spread` | 64 | 310 | minus 0.2 | minus 9.5 to +9.2 |

**Every interval covers zero. C-087 stands as written, and it stands for the reason it gave.** The
registered question, read literally as `c_typical` against `p_typical`, is answered: the classic
band does not change the verdict.

---

## 5. The cell that does move

C-087 leaves one thing not excluded. Buying below prior value and holding two to three hours ran
about +11 points against the day, the most persistent non-zero cell in that sprint.

| definition | 2 hours | 3 hours |
|---|---|---|
| `p_typical` | **+11.6** (minus 0.5 to +23.7) | **+11.4** (minus 0.4 to +23.1) |
| `p_spread` | +9.2 (minus 3.7 to +22.0) | +9.0 (minus 3.4 to +21.5) |
| `c_typical` | +8.0 (minus 5.4 to +21.4) | +10.1 (minus 3.3 to +23.5) |
| `c_spread` | **minus 6.7** (minus 21.1 to +7.7) | **minus 6.3** (minus 20.6 to +8.0) |

**The cell flips sign.** All four still cover zero, so none of them is a finding. That is the point.
A cell that ran +11.6 under one drawing of the level runs minus 6.7 under another. The two drawings
differ by less than half a noise floor at the median.

**A second cell appears and it belongs in the same bin.** Under `c_typical` the fade SHORT side at
two hours reads +10.5 (minus 0.5 to +21.5). No other definition produces it: the other three run
+4.2, +4.4 and +4.0. It is printed here so that nobody rediscovers it later as an edge.

---

## 6. Which construction should be believed?

**Nothing in the data adjudicates this, and I looked.** The production volume-profile snapshots
overlap the study on 15 gold sessions, 4 NQ and 2 ES. They are unusable as a reference: they carry
5 to 59 price buckets per session and record session volumes of 37, 191, 3,209 and 14,455
contracts on four consecutive gold days. That is a gapped live capture, not a session profile.

So the ranking rests on argument, and the argument is stated rather than measured.

- `c_spread` is the classic definition computed on the denser histogram. It is the closest of the
  four to what the practitioner literature means by a value area, and to what a charting platform
  draws.
- `c_typical` is the classic definition computed on a histogram too sparse to support it. Its point
  of control is a coin toss among near-equal levels. **It should not be used**, and the fact that
  it produces the largest bands and the most anchors is a symptom of that.
- `p_typical` and `p_spread` are the same band to within two hundredths of a floor. They are stable
  and they are not the classic definition.

**The practical consequence.** Any future test of a value-area trade must fix the construction in
advance and should fix it at `c_spread`. A test that leaves the construction open can produce +11.6
or minus 6.7 from the same sessions, which is the whole width of the argument.

---

## 7. A trap found while doing this, recorded so it is not repeated

My first run scored a two-hour fade against a three-hour random entry, because it reused the fixed
three-hour `research.day_base`. That reads about **three points high**: the fade-LONG cell came out
at +14.5 instead of +11.6.

`va_fade_horizons.sql` rebuilds the baseline at the matching horizon and is correct. The error was
caught by refusing to accept the comparison until `p_typical` reproduced the published cells. It
now reproduces all four of them exactly: +11.6 and +11.4 on the long side, +4.2 and +3.5 on the
short side, with identical intervals.

**Shortening the horizon of a trade without shortening the horizon of its comparator manufactures
an edge.**

---

## 8. Limits

- **Four definitions on one sample are four looks.** No cell here can create a claim. The reading
  is about stability, and instability is evidence against a cell rather than for one.
- **The spread histogram is still an approximation.** It assumes volume is uniform across each
  bar's range. Real volume is not uniform. Only tick data fixes this and none is stored.
- **The day set is 127 sessions**, pinned to `research.value_areas` so every construction runs on
  identical days. ES contributes 23 and NQ 25, which is too few to say anything per product.
- **No external reference exists**, per section 6. The ranking in that section is an argument.

**Day-to-day spread of the fade-LONG excess at two hours, for the power tables:**

| definition | product-days | trades per day | standard deviation of daily excess |
|---|---|---|---|
| `p_typical` | 40 | 4.9 | 38.3 |
| `p_spread` | 40 | 4.8 | 40.5 |
| `c_typical` | 37 | 4.2 | 40.8 |
| `c_spread` | 38 | 3.8 | 44.5 |

---

## Reproducing this

Run `harness/va_hist_dump.sql`, pipe it through `harness/va_contiguous.py`, load the result into
`research.value_areas_x`, then run `harness/va_contiguous_fade.sql`. The first depends on
`research.front_month` and `research.value_areas`, the last also on `research.day_base` and
`research.day_base_t`. Tables left behind: `research.value_areas_x`, `research.va_defs`,
`research.va_fade_x`.

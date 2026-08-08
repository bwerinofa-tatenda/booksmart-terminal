# PRE-REGISTRATION: buying below prior value, held two to three hours

**Filed 2026-08-08. Nothing below may change after anyone examines product-sessions from 2026-08-05
onward.**

C-087 records this as owed. Its words: the fade-LONG cell "is one hypothesis owed a
pre-registration, not a result". The value-area study adds that it "must be specified before it is
run rather than after". This is that specification.

---

## 1. The hypothesis

Price crosses from inside the previous day's value area to below it. **Buy.** Put the target and
the stop at the noise floor, and hold for a maximum of two hours. This beats a random entry on the
same product, the same day and the same side.

**Direction is predicted, so the primary test is one-sided upward.**

## 2. Where it came from, and what happened to it since

The cell was the most persistent non-zero result of the directional sprint. It gave about +11
points against the day at two hours and at three hours. Its lower bound sat just under zero.

**Then the construction of the value area was tested and the cell changed sign.**

| value-area construction | 2 hours | 3 hours |
|---|---|---|
| `p_typical`, which is C-087's | **+11.6** (minus 0.5 to +23.7) | **+11.4** (minus 0.4 to +23.1) |
| `p_spread` | +9.2 (minus 3.7 to +22.0) | +9.0 (minus 3.4 to +21.5) |
| `c_typical` | +8.0 (minus 5.4 to +21.4) | +10.1 (minus 3.3 to +23.5) |
| `c_spread`, **the construction fixed below** | **minus 6.7** (minus 21.1 to +7.7) | **minus 6.3** (minus 20.6 to +8.0) |

**This test therefore runs against its own prior.** Under the construction this document fixes, the
existing sample points the other way. That is stated here rather than buried, because a
pre-registration that quietly adopts the construction flattering the hypothesis is not a
pre-registration.

Every product-session from the study window was used to generate the hypothesis. Those rows can
never enter the primary test.

## 3. The specification, fixed

| element | value |
|---|---|
| products | **ES, GC and NQ pooled.** Section 6 shows gold alone needs 17 months. |
| data | front-month history bars, regular hours, 09:30 to 16:00 New York |
| holdout | product-sessions from **2026-08-05 onward**. Nothing earlier. |
| **value area** | **`c_spread`.** The classic contiguous 70 percent band, grown outward from the point of control, on a histogram that spreads each bar's volume evenly across its high-to-low range. |
| anchor | a **crossing** from inside the prior day's band to below it. Not every bar spent outside. |
| side | **long only.** The fade-SHORT side is reported and counts for nothing. |
| barriers | target and stop both at the C-053 regular-hours floor: ES 15.50, GC 11.60, NQ 100.25 |
| horizon | **120 minutes**, first barrier touched wins |
| completeness gate | `n180 >= 170`, applied to the three-hour window, so the anchor set does not move with the horizon |
| comparator | a random entry on the same product-day, long side, **rebuilt at 120 minutes** |
| unit of observation | **one product-day.** Not one trade. |
| interval | mean of daily excess, plus or minus two standard errors of that mean |

**The comparator must be rebuilt at the horizon of the trade.** A two-hour fade scored against a
three-hour random entry reads about three points high. That error was made and caught during the
construction study, and it is the single easiest way to manufacture an edge here.

**Why `c_spread` and not the construction that produced +11.6.** Section 6 of
`value-area-construction-2026-08-08.md` argues it: the classic band on the denser histogram is the
closest of the four to what the practitioner literature means by a value area. **No measurement
adjudicates this.** The production profile snapshots were checked and are unusable, carrying 5 to
59 buckets a day and session volumes as low as 37 contracts. The choice is an argument and it is
recorded as one.

## 4. The single primary criterion

**The mean daily excess on the fade-LONG side at 120 minutes is positive and its lower bound
exceeds zero.**

**Everything else is reported and counts for nothing.** The three-hour horizon, the short side, the
per-product split, the split by opening location, the other three constructions.

## 5. Null conditions, declared in advance

The hypothesis is refuted, and C-087's "not excluded" clause is removed from the register, if any
of these holds:

1. The lower bound covers zero.
2. The point estimate is negative.
3. The test reaches its stopping rule without the primary criterion being met.

**A positive result under a different construction is not a rescue.** Four constructions on one
sample already produced results from +11.6 to minus 6.7. If the specified construction fails and
another succeeds, the honest reading is that the cell tracks the drawing of the level rather than
the market.

**A positive three-hour cell with a failed two-hour cell is not a rescue either.** The two horizons
are the same anchors resolved later, not two tests.

## 6. Power

Three measured inputs come from the construction study. The daily standard deviation of the
fade-LONG excess at two hours under `c_spread` is **44.5**. A fade-LONG anchor resolves on **30
percent** of product-sessions. The three products together accrue about **10.7 usable
product-sessions per week**, which gives about **3.2 fade-LONG product-days per week**.

38 product-days are held, and they are burned.

| true effect | product-days needed | more needed | forward time |
|---|---|---|---|
| +5 | 622 | 584 | over 3 years |
| **+10** | **155** | 117 | **37 weeks, about 8.5 months** |
| +15 | 69 | 31 | 10 weeks, about 2.2 months |

80 percent power, 95 percent confidence. A band of plus or minus 5 points needs 304 product-days.

**The design target is +10 points.** A smaller edge does not change what the manual tells a reader
to do, once the trade pays the noise floor and the spread. That puts the earliest honest run at
about **2027-05**.

**Pooling the three products is not a preference, it is the only route.** Gold alone yields 1.7
fade-LONG days a week and would need about 17 months.

## 7. Preconditions that are not about time

- **Load each contract before it expires. Rows already stored are safe.** Rithmic deletes an expired
  ES or NQ contract from the history plant, and those contracts roll about every three months.
  `minute_bars` carries no retention policy, so a bar already loaded stays. The exposure is a
  session that nobody loaded before the plant dropped it. Two thirds of the accrual rate above comes
  from ES and NQ.
- **Gap detection now demands a history row.** Until 2026-08-08 a minute the live feed wrote counted
  as present, so its history replay never ran and the harnesses never saw it. The repair applies
  from 2026-08-05 forward, which is the first holdout day. Sessions before that date keep the
  coverage they had.
- **Rebuild `research.value_areas_x` on each new contract.** The value area is a daily input, and
  the band exists only where the prior session exists.
- **The `rth_bars >= 300` gate on value areas is a feed-health gate.** Recorded tick-feed uptime on
  ES and NQ is 68 to 74 percent, so the accrual rate above is optimistic rather than pessimistic.

**Corrected 2026-08-08.** The first bullet told the reader to archive the bars. That overstated the
risk to bars the table already holds. The second bullet names the exposure that is real. Section 8
governs the specification, and none of it changes here.

## 8. What would invalidate this pre-registration

- Any change to the value-area construction, the barrier, the horizon, the comparator or the anchor
  definition.
- Any examination of product-sessions after 2026-08-04 before the test is run.
- Reporting the primary criterion on the three-hour horizon, or on a construction other than
  `c_spread`.
- Pooling the holdout with the study sample in the primary test.

If any of these happens, this document is void and the test becomes exploratory. Say so in print
rather than filing an amended version.

## 9. Sources

`findings/value-area-fade-2026-08-05.md` for the original cell and the four-horizon breakdown.
`findings/value-area-construction-2026-08-08.md` for the construction comparison, the standard
deviation, the yield and the comparator trap. `harness/va_contiguous.py`,
`harness/va_hist_dump.sql` and `harness/va_contiguous_fade.sql` for the specification in runnable
form. Register entries C-087 and C-088.

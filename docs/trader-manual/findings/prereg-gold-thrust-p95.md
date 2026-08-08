# PRE-REGISTRATION: the gold-only delta thrust at p95 and above

**Filed 2026-08-08. Nothing below may change after anyone examines gold data from 2026-08-05 onward.**

C-089 records this as owed. Its words: very large delta thrusts on gold specifically may carry
something, and "that is a hypothesis with a pre-registration owed, not a finding". This is that
pre-registration.

**Read section 6 first, before you decide to run this.** The power table says the test cannot
answer its own question before 2028. The effect it rests on already halved.

---

## 1. The hypothesis

Enter **with** a ten-minute delta thrust on **gold only**. The thrust must reach the 95th percentile
of its own recent distribution. That entry beats a random entry on the same product, the same day
and the same side.

**Direction is predicted, so the primary test is one-sided upward.** The hypothesis came from a
positive cell and it gets no credit for a negative one.

## 2. Where it came from, and why the existing rows are burned

| run | threshold | gold sessions | excess at p95 | 95% interval |
|---|---|---|---|---|
| C-089, as published | in-sample quantile | 85 | +8.8 | minus 5.0 to +22.6 |
| control, same threshold, fewer sessions | in-sample quantile | 75 | +6.7 | minus 8.5 to +21.9 |
| trailing threshold | prior 10 to 20 sessions | 75 | **+3.6** | minus 12.0 to +19.2 |

Every gold session from **2026-03-23 to 2026-08-04** was used to generate this hypothesis. Those
rows can never enter the primary test. Pooling them in would be the fishing this document exists to
prevent.

**The effect to be powered for is +3.6, not +8.8.** The honest threshold halved it, and section 4
of `thrust-trailing-threshold-2026-08-08.md` shows why: the cell is not stable to a defensible
change in a nuisance parameter.

## 3. The specification, fixed

| element | value |
|---|---|
| product | **GC only.** ES and NQ are excluded and their results will not be reported. |
| data | front-month history bars, regular hours, 09:30 to 16:00 New York |
| holdout | sessions from **2026-08-05 onward**. Nothing earlier. |
| anchor grid | every 15 minutes, full ten-minute lookback required |
| thrust | `ask_volume - bid_volume` per minute bar, summed over the trailing ten minutes including the anchor |
| direction | the sign of the thrust |
| firing threshold | the 95th percentile of the absolute thrust over the **prior 10 to 20 sessions**, this session excluded |
| barriers | target and stop both at the C-053 regular-hours gold floor, 11.60 |
| horizon | 180 minutes, first barrier touched wins |
| completeness gate | `n180 >= 170` |
| comparator | a random entry on the same day, same side, from `research.day_base`, `n_base >= 8` |
| unit of observation | **one gold session.** Not one trade. |
| interval | mean of daily excess, plus or minus two standard errors of that mean |

**The grid stays at 15 minutes and this is a decision, not an oversight.** A five-minute grid would
triple the anchors and would raise power on paper. It is rejected for three reasons. Overlapping
three-hour windows inside one session are strongly correlated, so the effective count rises far
less than three times. The day is the unit of observation either way. And a different grid makes
the forward result non-comparable with the sample that produced the hypothesis, which is the one
comparison worth having.

## 4. The single primary criterion

**The mean daily excess at p95 is positive and its lower bound exceeds zero.**

That is the whole test. One number, one direction, one threshold.

**Everything else is reported and counts for nothing.** The p75 and p90 cells, the fade mirror, the
direction split, the per-month breakdown. None of them can rescue a failed primary.

## 5. Null conditions, declared in advance

The hypothesis is refuted, and C-089's "not excluded" clause is removed from the register, if any
of these holds:

1. The lower bound covers zero.
2. The point estimate is negative.
3. The test reaches its stopping rule without the primary criterion being met.

**A large p90 cell is not a rescue.** **A large single-month cell is not a rescue.** **The pooled
three-product result is not part of this test.**

## 6. Power, and the reason to think hard before running this

Three measured inputs come from the trailing-threshold run. The daily standard deviation of the
gold p95 excess is **46.8**. A p95 firing occurs on **48 percent** of gold sessions. Gold accrues
about **4.1 usable sessions per week**.

| true effect | gold p95-days needed | gold sessions needed | forward years |
|---|---|---|---|
| **+3.6** (the honest estimate) | 1326 | 2763 | **13.0** |
| +5.0 | 688 | 1433 | 6.7 |
| +8.8 (the original estimate) | 222 | 462 | 2.2 |
| +15.0 | 76 | 159 | **0.7** |
| +20.0 | 43 | 90 | 0.4 |

80 percent power, 95 percent confidence. A band of plus or minus 5 points needs 337 p95-days, which
is 701 gold sessions.

**The plain reading.** The earliest date this test can run with any power is about **2027-05**. At
that date it can detect only an effect of 15 points, which is **four times the honest estimate**.
To detect +3.6 it needs thirteen years of gold.

**This pre-registration therefore recommends against the test.** It exists to stop an underpowered
run in six months that reports whatever the cell says. An underpowered run is worse than no run. A
reader takes its null for a refutation, and the null is only silence.

## 7. Preconditions that are not about time

- **Load each contract before it expires. Rows already stored are safe.** Rithmic deletes an expired
  contract from the history plant. `minute_bars` carries no retention policy, so a bar already
  loaded stays. The exposure is a session that nobody loaded before the plant dropped it. Gold rolls
  about every two months.
- **Gap detection now demands a history row.** Until 2026-08-08 a minute the live feed wrote counted
  as present, so its history replay never ran and the harnesses never saw it. The repair applies
  from 2026-08-05 forward, which is the first holdout day. Sessions before that date keep the
  coverage they had.
- **The threshold window needs a warm-up.** The first ten sessions of each new contract carry no
  tradeable anchors under this specification.
- **`research.front_month` must be extended** as each roll happens. A gap there silently drops
  sessions, as the four dark gold days at the end of July 2026 already did.

**Corrected 2026-08-08.** The first bullet told the reader to archive the bars. That overstated the
risk to bars the table already holds. The second bullet names the exposure that is real. Section 8
governs the specification, and none of it changes here.

## 8. What would invalidate this pre-registration

- Any change to the barrier, the horizon, the grid, the threshold window or the comparator.
- Any examination of gold sessions after 2026-08-04 before the test is run.
- Reporting the primary criterion at a threshold other than p95.
- Pooling the holdout with the 2026-03-23 to 2026-08-04 sample in the primary test.

If any of these happens, this document is void and the test becomes exploratory. Say so in print
rather than filing an amended version.

## 9. Sources

`findings/directional-results-symmetric-2026-08-05.md` part 1 for the original result.
`findings/thrust-trailing-threshold-2026-08-08.md` for the honest estimate, the standard deviation
and the firing rate. `harness/delta_thrust_trailing.sql` for the specification in runnable form.
Register entry C-089.

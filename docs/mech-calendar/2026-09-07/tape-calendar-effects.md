# Calendar effects on our own tape: GC, ES, NQ

Leg 3 of 4 of `tasks/mech-calendar-opex-2026-09-07.md`. Brief:
`docs/mech-calendar/2026-09-07/briefs/tape-brief.md`. Written alone, on Opus, no nested dispatch.

**Commit under review:** `7f36c4f3540834ee3950ee8aa8fe0b5c91f83657`. Resolve every repo citation
against that revision with `git show <sha>:<path>`, not against the working copy.

**Written:** 2026-09-07, Labor Day, US markets closed. Host clock is UTC+2, so a `Z` timestamp taken
from this shell reads two hours fast. Expiration dates are taken from leg 2's
`docs/mech-calendar/2026-09-07/exchange-calendars.md` sections 4.1 and 4.2 and are not recomputed
here, per amendment 1 of the brief.

**Database:** reachable. `public.minute_bars` on the live TimescaleDB, read through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`.
The catalog was asked first: `minute_bars` exists in `public` only, not in `booksmart_data` or
`research`.

**What this report is.** Every number below is a query against our own bars, with the prediction
stated before the query and a refuted prediction reported as a result. Where an effect does not
survive the hour-of-day control, that is written as the finding. Where the sample is too thin, the
row says *description* or *not established* rather than being rounded into a verdict.

**The headline, stated once at the top because it governs everything after it.** The usable sample
is far smaller than the brief assumed, for three independent reasons measured in section 0: ES and
NQ carry only back-month tape before 2026-06-15, a five-week window of history is written under
`source='live'` instead and is therefore excluded by the timing study's own rule, and the whole
sample is seven months. What survives is **89 GC sessions, 37 ES sessions and 39 NQ sessions**. That
is enough to test weekday on GC and nothing else on ES or NQ, and it is not enough to measure a
quad-witch effect at all.

---

## 0. Sample construction and the controls

### 0.1 What is in the table

```sql
select instrument, exchange, source, count(*) as bars,
       min(timestamp at time zone 'America/New_York')::date as first_et,
       max(timestamp at time zone 'America/New_York')::date as last_et,
       round(avg(volume)) as avg_vol
from public.minute_bars group by 1,2,3 order by 1,3;
```

```
 instrument | exchange | source  | bars  |  first_et  |  last_et   | avg_vol
------------+----------+---------+-------+------------+------------+---------
 ESU6       | CME      | history | 86019 | 2026-02-12 | 2026-09-07 |     640
 ESU6       | CME      | live    | 20827 | 2026-07-19 | 2026-08-19 |     785
 GCM6       | COMEX    | history | 76609 | 2026-03-04 | 2026-06-03 |      69
 GCQ6       | COMEX    | history | 88870 | 2026-03-04 | 2026-08-03 |      51
 GCQ6       | COMEX    | live    | 10279 | 2026-07-08 | 2026-08-03 |      57
 GCZ6       | COMEX    | history | 24752 | 2026-08-02 | 2026-09-07 |     113
 GCZ6       | COMEX    | live    | 10220 | 2026-08-03 | 2026-08-13 |     100
 NQU6       | CME      | history | 86982 | 2026-02-13 | 2026-09-07 |     268
 NQU6       | CME      | live    | 17999 | 2026-07-19 | 2026-08-19 |     367
```

Five instruments, three products. `source='live'` is excluded throughout, on the timing study's
reason: live bars carry the known ES and NQ tick-feed outages and those outages are not uniform
across the clock, so including them manufactures the very time-of-day structure being tested for.

### 0.2 The session day, and why the calendar date is the wrong unit

**Prediction:** none stated in the brief; this came out of a coverage check and is reported because
it changes a headline. A naive per-calendar-date weekday count should give roughly equal bars per
weekday.

**Measured, and the prediction is refuted.** Bars per **calendar date**, `source='history'`,
whole sample:

```
 dow | es_bars_per_day | nq_bars_per_day
-----+-----------------+-----------------
 Mon |           571.5 |           600.4
 Tue |           597.1 |           624.0
 Wed |           595.4 |           580.1
 Thu |           586.9 |           624.8
 Fri |           478.9 |           472.8
```

Friday carries about 20% fewer bars than any other weekday. That is not a market fact. A CME
calendar date from Monday to Thursday contains the 00:00 to 17:00 portion of its own session **plus**
the 18:00 to 23:59 opening of the next session; a Friday calendar date contains only the first half,
because the market closes for the weekend at 17:00 ET Friday and does not reopen. Any statistic
computed per calendar date is therefore comparing 23 hours of Wednesday against 17 hours of Friday.

**The fix used throughout this report is the CME session date:**
`session_date = ((timestamp at time zone 'America/New_York') + interval '7 hours')::date`. This
assigns 18:00 to 23:59 ET on day D and 00:00 to 16:59 ET on day D+1 both to session date D+1, which
is what the exchange means by a trading day. Re-measured on session dates, with GC's front month
resolved:

```
 dow | es_bars | es_days | nq_bars | gc_bars | gc_days
-----+---------+---------+---------+---------+---------
 Mon |   597.7 |      29 |   625.3 |  1162.3 |      26
 Tue |   601.7 |      29 |   636.7 |  1173.2 |      26
 Wed |   568.1 |      28 |   556.8 |  1122.0 |      27
 Thu |   589.6 |      28 |   641.4 |  1197.2 |      25
 Fri |   627.4 |      30 |   625.0 |  1123.8 |      26
```

The Friday deficit is gone entirely. **This is the first result of the leg and it is a
methodological one: a weekday study on this table run per calendar date would report Friday as 20%
quieter on a pure artifact.** The course document the operator uses says exactly that Friday is
quieter, so this is the specific shape in which a confound would have confirmed a prior belief.

### 0.3 Control 1, the timezone hole. PASSES.

**Prediction:** if the ET conversion is right, the CME maintenance break at 17:00 to 18:00 ET must
appear as a volume hole.

```sql
with b as (select instrument, extract(hour from (timestamp at time zone 'America/New_York')) h, volume
           from public.minute_bars where source='history' and instrument in ('ESU6','NQU6','GCZ6'))
select h, sum(case when instrument='ESU6' then 1 else 0 end) es_bars, ... from b group by h order by h;
```

Hour 17 ET returns **0 bars for ESU6, 0 for NQU6 and 1 for GCZ6**, and **0.000% of volume on all
three**. Clock handling verified. This is a cleaner hole than the timing study reported (it had 0.5%
of expected bars) and agrees in direction.

### 0.4 Control 2, bar labelling. REFUTED, and it contradicts the timing study.

**Prediction, taken from `docs/trader-manual/findings/timing-study-2026-08-04.md` section 0:** bars
are end-labelled, so a bar stamped `m` covers clock minute `m-1`, the last bar before the break is
labelled 17:00 and the first bar after it is labelled 18:01.

**Measured, and the prediction is refuted on two independent discriminators.**

Discriminator 1, the session boundary:

```
 hhmm  | es | nq | gc
-------+----+----+----
 16:59 | 64 | 60 | 19
 17:00 |  0 |  0 |  1
 18:00 | 80 | 85 | 19
 18:01 | 72 | 68 | 19
```

The bar labelled 16:59 is present, 17:00 is absent, and 18:00 is present. Under end-labelling 17:00
would be the last pre-break bar and would be present, and 18:00 would cover 17:59 (inside the break)
and would be absent. The observed pattern is the start-labelled one.

Discriminator 2, the cash open. Average volume per bar by label:

```
 hhmm  | es_vol | nq_vol | gc_vol
-------+--------+--------+--------
 09:29 |   1302 |    641 |    232
 09:30 |   5043 |   2304 |    661
 09:31 |   3512 |   1498 |    441
```

The most extreme minute of the day carries the label **09:30**, not 09:31. Under end-labelling the
09:30:00 to 09:30:59 minute would be labelled 09:31.

**Control on the control: is this a change in the data or an error in the study?** The study's
sample ends 2026-08-03. Split at that boundary:

```
    era     | hhmm  | es_vol | nq_vol |  n
------------+-------+--------+--------+-----
 thru 08-03 | 09:29 |   1057 |    578 | 106
 thru 08-03 | 09:30 |   3561 |   1676 | 172
 thru 08-03 | 09:31 |   2654 |    994 | 157
 from 08-04 | 09:29 |   2146 |    832 |  33
 from 08-04 | 09:30 |  13009 |   5479 |  33
 from 08-04 | 09:31 |   7430 |   3986 |  33
```

Label 17:00 returns zero rows in both eras and both discriminators point the same way in both. **The
convention is stable and start-labelled across the study's own window, so this is an error in the
study rather than a drift in the writer.**

⚠️ **2026-09-11: this conclusion is WRONG, and the timing study's control was right for the table it
read.** The change was not in the writer at the study's boundary. It was in the whole table at once,
which is the one kind of change an era split cannot see. Until 2026-08-20 `public.minute_bars` stored
Rithmic's end-of-interval stamp verbatim. Migration 0037 then rebuilt every row, both eras included,
one minute earlier onto the opening edge (D303, carried into production by D306), and kept the old
rows in `public.minute_bars_pre0037`. Every query in this section read the rebuilt table, so both
halves of the split show the new convention. Discriminator 1, re-run on the archive with
`source='history'` and `timestamp < '2026-08-04'`, comes out the way the study reported:

```
 table               | 16:59 es/nq/gc | 17:00 es/nq/gc | 18:00 es/nq/gc | 18:01 es/nq/gc
---------------------+----------------+----------------+----------------+----------------
 minute_bars_pre0037 |  42 / 38 / 101 |  46 / 42 / 105 |   0 /  0 /   0 |  63 / 66 / 131
 minute_bars, today  |  46 / 42 / 105 |   0 /  0 /   0 |  63 / 66 / 131 |  55 / 49 / 113
```

The archive has a 17:00 bar and no 18:00 bar, and today's table carries the same counts one label
earlier. **What stands:** every reading in this section, the start-labelled convention of today's
table, and this report's rule of applying no shift to it. **What falls:** "an error in the study".
The study shifted end-of-interval labels to reach clock minutes, and today's opening-edge labels
already are clock minutes, so the two agree and nothing downstream moves.

**What it does and does not change.** It does not change the timing study's headline. Its
minute-resolution table is numerically consistent with unshifted labels: the ratio structure of its
rows `09:28:00` through `09:32:00` (1.29, 1.94, 6.55, 4.88, 4.02) matches my labels 09:28 through
09:32 (890, 1302, 5043, 3512, 2832) and does not match those labels shifted by one. So its
conclusion that the single minute 09:30:00 to 09:30:59 is the most extreme minute of the ES and NQ
day is **correct**, and only its stated reason for it is wrong. **This report uses the raw label as
the clock minute and applies no shift.** At hour-band resolution the difference is one minute in
sixty and changes nothing below; it is recorded because the study is cited as the methodological
authority for this leg and one of its three controls does not hold.

### 0.5 Control 3, coverage per present bar. PASSES, and is then made irrelevant by the sample filter.

**Prediction:** history bars cover only 24% to 45% of clock minutes and coverage rises with activity,
so every metric must be normalised per present bar rather than per clock minute.

Measured over the whole sample, coverage as bars present against calendar-date minutes:

```
 h  | es_cov | nq_cov | gc_cov
----+--------+--------+--------
  0 |   30.6 |   31.0 |   66.8
  9 |   43.5 |   46.6 |   57.6
 10 |   47.9 |   52.3 |   57.7
 17 |    0.0 |    0.0 |    0.1
 23 |   31.0 |   31.1 |   69.0
```

Confirmed: 30.6% to 47.9% on ES, 31.0% to 52.3% on NQ, rising with activity, so the study's warning
holds for the pooled sample.

**But inside the analysis window the picture is different and better.** A complete CME session is
1,380 minutes (23 hours). Once a contract is the front month and the history backfill has run, this
table returns **1,380 bars out of 1,380** on an ordinary session. Coverage is 100%, not 45%. The 45%
figure is an average over a sample that mixes complete sessions with back-month contracts and with
sessions the backfill never wrote. **The sample filter in section 0.6 therefore removes the coverage
problem instead of normalising around it**, which is stronger: every retained session carries a
complete and identical hour mix, so an hour-band comparison across sessions has no coverage
confound in it at all. All ratios below are still computed per present bar.

### 0.6 The three reasons the usable sample is much smaller than the brief assumed

**Reason 1, back-month contamination on ES and NQ. Measured.**

```sql
select to_char((timestamp at time zone 'America/New_York'),'YYYY-MM') ym, instrument,
       count(*) bars, round(avg(volume)) avg_vol, round(avg(num_trades),1) avg_trades
from public.minute_bars where source='history' and instrument in ('ESU6','NQU6')
group by 1,2 order by 2,1;
```

```
   ym    | instrument | bars  | avg_vol | avg_trades
---------+------------+-------+---------+------------
 2026-02 | ESU6       |   111 |       1 |        1.2
 2026-03 | ESU6       |  3349 |       3 |        2.5
 2026-04 | ESU6       |  5713 |       3 |        2.4
 2026-05 | ESU6       |  8153 |       5 |        3.3
 2026-06 | ESU6       | 26821 |     605 |      484.1
 2026-07 | ESU6       | 18048 |     976 |      762.7
 2026-08 | ESU6       | 18213 |     868 |      639.7
 2026-09 | ESU6       |  5611 |     950 |      705.8
 2026-02 | NQU6       |    70 |       1 |        1.2
 2026-05 | NQU6       |  8327 |       4 |        2.8
 2026-06 | NQU6       | 25288 |     250 |      230.1
 2026-07 | NQU6       | 20530 |     404 |      370.6
```

`minute_bars` holds one contract per product at a time, and the contract it holds for ES and NQ is
**ESU6 and NQU6, the September 2026 quarterlies, for the whole sample**. Those are not the front
month before the June quarterly expiry. From February through May they trade **1 to 5 contracts and
2 to 3 trades per minute**: that is back-month noise, not a market. The timing study's stated sample
of "ESU6 143 days (2026-02-12 to 08-03)" therefore includes about four months in which the
instrument it measured was not the instrument anyone traded.

The transition is datable to the day:

```
     sd     | es_vol  | es_tr | nq_vol
------------+---------+-------+--------
 2026-06-10 |   68737 |  45.5 |  11058
 2026-06-11 |  211675 | 134.1 |  31334
 2026-06-12 |  390961 | 233.3 | 101764
 2026-06-15 |  923610 | 501.4 | 338019
 2026-06-17 | 1463018 | 875.8 | 531548
```

**ES and NQ are usable from session date 2026-06-15**, which is the roll week into the 2026-06-18
quarterly. That is the start of the ES and NQ window in this report.

**Reason 2, the same check on GC, which passes.** GC's stored contract is a genuinely traded one
throughout: GCM6 runs 31 to 80 trades per minute, GCQ6 62 to 80, GCZ6 96 to 113. The one
qualification is early March, where GCM6 is the second month behind GCJ6. It becomes the front month
on a datable day:

```
     sd     | instrument |  vol   |  tr   | bars
------------+------------+--------+-------+------
 2026-03-26 | GCM6       |  60162 |  33.4 | 1364
 2026-03-27 | GCM6       | 149435 |  96.9 | 1379
 2026-03-30 | GCM6       | 145612 |  94.0 | 1380
```

**GC is usable from session date 2026-03-27.** Note 2026-04-03 is absent from the series entirely:
that is Good Friday, and its absence is the expected healthy result, not a gap.

GC's front month is resolved per session by taking the instrument with the highest volume that
session, which gives GCM6 to late May, GCQ6 through July, GCZ6 from August. All GC ratios below are
normalised **within contract**, so the volume step at each roll cannot leak into a calendar cell.

**Reason 3, and this is the one that would have been misread: five weeks of history are missing, and
the market was open the whole time.**

Sessions in the analysis window carrying fewer than 1,380 history bars run to 143 rows. The dense
part of that list is 2026-07-10 to 2026-08-13, where sessions return 9, 32, 39, 47, 50, 60, 113, 122
and so on out of 1,380. **Before reading that as an outage, the healthy case for the same query:** an
ordinary session returns 1,380. So these are real absences in `source='history'`.

The refuting query, run in the same breath rather than after the fact: *was the market open, and did
anything capture the tape?*

```sql
select ((timestamp at time zone 'America/New_York') + interval '7 hours')::date sd,
       count(*) filter (where source='history') hist_bars,
       count(*) filter (where source='live') live_bars,
       sum(volume) filter (where source='live') live_vol
from public.minute_bars where instrument='ESU6'
  and ((timestamp at time zone 'America/New_York') + interval '7 hours')::date
      between '2026-07-20' and '2026-08-14' group by 1 order by 1;
```

```
     sd     | hist_bars | live_bars | live_vol
------------+-----------+-----------+----------
 2026-07-29 |        50 |      1311 |  1783845
 2026-08-06 |         0 |      1380 |  1196658
 2026-08-10 |         0 |      1380 |   864855
 2026-08-12 |         0 |      1379 |   891051
 2026-08-13 |       139 |      1227 |   774844
 2026-08-14 |      1366 |         0 |
```

**The two sources are complementary and sum to about 1,380 on every day in the window.** The market
was open, the tape was captured, and it was captured by the live writer, so the history backfill had
nothing to write. This is not an outage; `source` records which writer ran, not whether data exists.
The exclusion still stands, because the timing study's reason for excluding live bars is unchanged,
but the cost is a five-week hole in the middle of the sample rather than a fault to investigate.

**A trap inside this that I walked into and had to back out of, recorded because the next reader
will hit it.** The short-session query used `having count(*) < 1380`, and I first read the days
*absent* from its output as complete. Three of them (2026-08-06, 08-10, 08-12) are absent because
they have **zero** history rows and therefore form no group at all. A zero from a `having` filter is
not evidence of completeness any more than a zero from a graph is evidence of absence.

### 0.7 The final sample

Rules, applied in this order:

1. `source='history'` only.
2. ES is `ESU6` from session date 2026-06-15; NQ is `NQU6` from 2026-06-15; GC is the highest-volume
   contract of `GCM6`/`GCQ6`/`GCZ6` per session, from 2026-03-27.
3. A session is retained only if it carries **at least 1,250 history bars**, which is 90.6% of a
   complete 1,380-minute session. This one rule removes the July and August history hole, both
   holiday-shortened sessions (2026-06-19 Juneteenth and 2026-07-03 Independence observed, 1,140
   bars each) and today's partial Labor Day session, with no hand-coded date list.

```
 product | dow | sessions |  first_sd  |  last_sd
---------+-----+----------+------------+------------
 ES      | Mon |        8 | 2026-06-15 | 2026-08-31
 ES      | Tue |        8 | 2026-06-16 | 2026-09-01
 ES      | Wed |        7 | 2026-06-17 | 2026-09-02
 ES      | Thu |        7 | 2026-06-18 | 2026-09-03
 ES      | Fri |        7 | 2026-06-26 | 2026-09-04
 GC      | Mon |       17 | 2026-03-30 | 2026-08-31
 GC      | Tue |       19 | 2026-03-31 | 2026-09-01
 GC      | Wed |       18 | 2026-04-01 | 2026-09-02
 GC      | Thu |       18 | 2026-04-02 | 2026-09-03
 GC      | Fri |       17 | 2026-03-27 | 2026-09-04
 NQ      | Mon |        8 | 2026-06-15 | 2026-08-31
 NQ      | Tue |        9 | 2026-06-16 | 2026-09-01
 NQ      | Wed |        7 | 2026-06-17 | 2026-09-02
 NQ      | Thu |        8 | 2026-06-18 | 2026-09-03
 NQ      | Fri |        7 | 2026-06-26 | 2026-09-04
```

**GC 89 sessions, ES 37, NQ 39.** Read against the brief's own rule that anything resting on about
seven observations is a description rather than a finding: **every ES and NQ weekday cell is at or
barely above that line**, and GC's are three times it.

### 0.8 Method, stated once

- The unit of observation is the **session**, never the bar. Minutes inside a session are not
  independent, and treating 1,380 of them as 1,380 observations is the pseudo-replication ledger
  8.23 exists to warn against. Every error bar below is computed across sessions.
- Each session is reduced to an **index** rather than a raw level. The clock is cut into 48
  half-hour cells. For each cell the product's own mean volume per present bar and mean range per
  present bar are computed across all retained sessions of that contract; a session's index for a
  band is then the mean, over the cells in that band, of that session's cell mean divided by the
  cell baseline. An index of 1.20 means "20% above this product's own normal, for the same clock
  cells".
- **That construction is the hour-of-day control, and it is built in rather than bolted on.** A
  session's index cannot be moved by having a different mix of hours in it, because every cell is
  compared only against itself. The uncontrolled ratio is reported beside it wherever the two
  disagree.
- Bands: **ALL** is the 46 cells of the 23-hour session; **RTH** is 09:30 to 15:59 ET (13 cells);
  **OPEN** is 09:30 to 10:29 (2 cells); **CLOSE** is 14:00 to 15:59 (4 cells).
- Range is `high - low` per bar, in points.

### 0.9 The shared prelude

Every query in sections 1 to 5 opens with the same block. It is pasted once here and referred to
below as *the prelude*; only the distinctive tail of each query is pasted again.

```sql
with base as (
  select instrument,
         (timestamp at time zone 'America/New_York') et,
         ((timestamp at time zone 'America/New_York') + interval '7 hours')::date sd,
         volume::numeric v, high::numeric h, low::numeric l, (high-low)::numeric r
  from public.minute_bars
  where source='history' and instrument in ('ESU6','NQU6','GCM6','GCQ6','GCZ6')),
gfm as (select sd, instrument from (
    select sd, instrument, row_number() over (partition by sd order by sum(v) desc) rn
    from base where instrument like 'GC%' group by sd, instrument) t where rn=1),
sel as (select case when b.instrument like 'GC%' then 'GC'
                    when b.instrument='ESU6' then 'ES' else 'NQ' end product, b.*
        from base b left join gfm g on g.sd=b.sd and g.instrument=b.instrument
        where (b.instrument in ('ESU6','NQU6') and b.sd >= date '2026-06-15')
           or (g.instrument is not null and b.sd >= date '2026-03-27')),
ok as (select product, sd from sel group by 1,2 having count(1) >= 1250),
bars as (select s.product, s.instrument, s.sd, s.et, s.v, s.h, s.l, s.r,
                extract(hour from s.et)::int*2
                + case when extract(minute from s.et)>=30 then 1 else 0 end cell
         from sel s join ok o on o.product=s.product and o.sd=s.sd),
cellday  as (select product, instrument, sd, cell, avg(v) mv, avg(r) mr from bars group by 1,2,3,4),
cellbase as (select product, instrument, cell, avg(mv) bv, avg(mr) br from cellday group by 1,2,3),
dayidx as (select c.product, c.sd,
    avg(c.mv/nullif(b.bv,0)) filter (where c.cell not in (34,35))   v_all,
    avg(c.mr/nullif(b.br,0)) filter (where c.cell not in (34,35))   r_all,
    avg(c.mv/nullif(b.bv,0)) filter (where c.cell between 19 and 31) v_rth,
    avg(c.mr/nullif(b.br,0)) filter (where c.cell between 19 and 31) r_rth,
    avg(c.mv/nullif(b.bv,0)) filter (where c.cell between 19 and 20) v_open,
    avg(c.mr/nullif(b.br,0)) filter (where c.cell between 19 and 20) r_open,
    avg(c.mv/nullif(b.bv,0)) filter (where c.cell between 28 and 31) v_close,
    avg(c.mr/nullif(b.br,0)) filter (where c.cell between 28 and 31) r_close
  from cellday c join cellbase b
    on b.product=c.product and b.instrument=c.instrument and b.cell=c.cell
  group by 1,2),
dr as (select product, instrument, sd,
         max(h)-min(l) full_rng,
         max(h) filter (where et::time >= time '09:30' and et::time < time '16:00')
       - min(l) filter (where et::time >= time '09:30' and et::time < time '16:00') rth_rng,
         max(h) filter (where et::time >= time '14:00' and et::time < time '16:00')
       - min(l) filter (where et::time >= time '14:00' and et::time < time '16:00') pm_rng
       from bars group by 1,2,3),
nb as (select product, instrument, avg(full_rng) bf, avg(rth_rng) br, avg(pm_rng) bp
       from dr group by 1,2),
dayrng as (select d.product, d.sd, d.full_rng/nullif(n.bf,0) dr_full,
             d.rth_rng/nullif(n.br,0) dr_rth, d.pm_rng/nullif(n.bp,0) dr_pm
           from dr d join nb n on n.product=d.product and n.instrument=d.instrument)
```

Two families of statistic come out of it and they answer different questions.

- `v_*` and `r_*` from `dayidx` are the **hour-controlled per-bar indices**. They are mean volume and
  mean range per present bar, each half-hour cell divided by that contract's own baseline for the
  same cell. These are the numbers the brief's hour control asks for.
- `dr_*` from `dayrng` is the **extremal range**, session high minus session low within a fixed clock
  window, divided by the contract's own average of the same. This is the ATR analogue, and it is the
  statistic the course claim in item 1 is actually about. It is not a per-bar mean and cannot be
  decomposed into cells, so its hour control is the fixed clock window rather than cell
  normalisation.

Both are needed. A session can hold its per-bar range flat while travelling much further, and the
two disagree in exactly that way below.

Queries were run through `psql` reading from standard input rather than with `-c`, because two
attempts at `-c` with a long query were refused by the shell layer on a parse of `/sqrt` inside the
SQL text. `stddev(x)/(count(1)^0.5)` replaces `sqrt()` throughout for the same reason. This is a
harness note, not a result.

---

## 1. Day of week

### 1.1 The predictions, stated before the queries

**Prediction A, from the course document the operator uses:** Friday ATR is 60 to 80 percent of
Wednesday's, and Friday afternoon breakouts fail.

**Prediction B, from ledger 8.21:** hour of day dominates everything at this scale, so any weekday
effect measured across the whole day is a candidate confound until it is shown inside a fixed hour
band.

**Prediction C, from the timing study's own C-014**, which already ran a version of this test on an
earlier sample and returned Friday ATR at 92 percent of Wednesday's for ES and 82 percent for GC,
verdict NOT SUPPORTED: prediction A will fail again, and by a similar margin.

**Prediction C is the one that holds.** Predictions A fails. Prediction B holds in an unexpected
direction: the hour control does not destroy a whole-day Friday effect, it reveals one that the
whole-day number was hiding.

### 1.2 The extremal range by weekday, which is the direct test of prediction A

Prelude, then:

```sql
idx as (select d.product, d.sd, d.full_rng/nullif(n.bf,0) fi, d.rth_rng/nullif(n.br,0) ri
        from dr d join nb n on n.product=d.product and n.instrument=d.instrument)
select product, to_char(sd,'Dy') dow, count(1) n,
       round(avg(fi),3) full_mean,
       round(percentile_cont(0.5) within group (order by fi)::numeric,3) full_med,
       round((stddev(fi)/(count(1)^0.5))::numeric,3) full_se,
       round(avg(ri),3) rth_mean,
       round(percentile_cont(0.5) within group (order by ri)::numeric,3) rth_med,
       round((stddev(ri)/(count(1)^0.5))::numeric,3) rth_se
from idx group by 1,2, extract(isodow from sd) order by 1, extract(isodow from sd);
```

```
 product | dow | n  | full_mean | full_med | full_se | rth_mean | rth_med | rth_se
---------+-----+----+-----------+----------+---------+----------+---------+--------
 ES      | Mon |  8 |     0.939 |    0.841 |   0.106 |    0.886 |   0.815 |  0.123
 ES      | Tue |  8 |     1.007 |    0.980 |   0.116 |    0.857 |   0.861 |  0.096
 ES      | Wed |  7 |     1.052 |    0.932 |   0.150 |    1.140 |   1.089 |  0.206
 ES      | Thu |  7 |     1.132 |    1.113 |   0.102 |    1.175 |   1.064 |  0.155
 ES      | Fri |  7 |     0.877 |    0.900 |   0.114 |    0.979 |   1.073 |  0.149
 GC      | Mon | 17 |     0.881 |    0.829 |   0.059 |    0.760 |   0.730 |  0.055
 GC      | Tue | 19 |     1.009 |    0.975 |   0.072 |    1.045 |   0.874 |  0.115
 GC      | Wed | 18 |     1.099 |    1.072 |   0.100 |    1.041 |   0.860 |  0.116
 GC      | Thu | 18 |     0.998 |    0.866 |   0.095 |    1.071 |   0.897 |  0.114
 GC      | Fri | 17 |     1.006 |    0.973 |   0.089 |    1.072 |   0.884 |  0.160
 NQ      | Mon |  8 |     0.930 |    1.004 |   0.120 |    0.886 |   0.755 |  0.164
 NQ      | Tue |  9 |     1.166 |    1.078 |   0.112 |    1.002 |   1.129 |  0.100
 NQ      | Wed |  7 |     0.926 |    0.941 |   0.141 |    0.964 |   0.882 |  0.166
 NQ      | Thu |  8 |     1.164 |    1.109 |   0.150 |    1.207 |   0.934 |  0.231
 NQ      | Fri |  7 |     0.752 |    0.647 |   0.137 |    0.927 |   0.902 |  0.142
```

The Friday over Wednesday ratio the course claim names, taken straight off that table:

| product | n Fri / n Wed | full session | full session, medians | RTH only | RTH, medians |
|---|---|---|---|---|---|
| ES | 7 / 7 | 0.83 | 0.97 | 0.86 | 0.99 |
| GC | 17 / 18 | 0.92 | 0.91 | **1.03** | **1.03** |
| NQ | 7 / 7 | 0.81 | 0.69 | 0.96 | 1.02 |

**Prediction A is not supported, and this is the third independent sample to say so.** Only one cell
in that table falls inside the claimed 60 to 80 percent band, NQ's median on the full session, and it
rests on 7 Fridays against 7 Wednesdays. On the product with three times the sample, GC, the full
session ratio is 0.92 and the cash session ratio is above 1. The GC and ES figures reproduce the
timing study's 82 percent and 92 percent closely enough that the two studies should be read as one
result measured twice, not as confirmation.

None of the Friday against Wednesday gaps is separable from noise. Welch t on the full session,
computed from the standard errors above: ES 1.19, GC 0.07, NQ 1.99. Not one reaches 2 with the
degrees of freedom available, and the largest is NQ's, on the smallest sample.

**The important structural point is in the last two columns.** On ES and NQ the whole-session Friday
deficit is real in the point estimate (0.83 and 0.81) and it **is not in the cash session** (0.86 and
0.96 against Wednesday, and 0.97 and 0.91 against all other days in the next table). Whatever
depresses the ES and NQ Friday session range sits in the overnight portion, which for a Friday
session date is Thursday 18:00 ET onward. A trading rule keyed to the RTH day would not see it.

### 1.3 Friday against Monday to Thursday, every metric

Prelude, then an unpivot of `dayidx` and `dayrng` joined on `(product, sd)`, split on
`extract(isodow from sd)=5`.

```
 product |    metric     | fri_n | fri_mean | fri_se | oth_n | oth_mean | oth_se | ratio | med_ratio
---------+---------------+-------+----------+--------+-------+----------+--------+-------+-----------
 ES      | dayrange_full |     7 |    0.877 |  0.114 |    30 |    1.029 |  0.058 | 0.852 |     0.898
 ES      | dayrange_pm   |     7 |    0.913 |  0.304 |    30 |    1.020 |  0.136 | 0.895 |     0.692
 ES      | dayrange_rth  |     7 |    0.979 |  0.149 |    30 |    1.005 |  0.074 | 0.974 |     1.181
 ES      | rng_all       |     7 |    0.926 |  0.190 |    30 |    1.018 |  0.048 | 0.910 |     0.791
 ES      | rng_close     |     7 |    0.885 |  0.163 |    30 |    1.027 |  0.114 | 0.861 |     0.766
 ES      | rng_open      |     7 |    0.918 |  0.130 |    30 |    1.019 |  0.057 | 0.900 |     0.803
 ES      | rng_rth       |     7 |    0.975 |  0.145 |    30 |    1.006 |  0.066 | 0.970 |     0.923
 ES      | vol_all       |     7 |    0.951 |  0.117 |    30 |    1.012 |  0.038 | 0.940 |     0.842
 ES      | vol_close     |     7 |    0.864 |  0.081 |    30 |    1.032 |  0.071 | 0.837 |     0.888
 ES      | vol_open      |     7 |    0.929 |  0.097 |    30 |    1.017 |  0.049 | 0.914 |     0.836
 ES      | vol_rth       |     7 |    0.973 |  0.089 |    30 |    1.006 |  0.040 | 0.967 |     0.956
 GC      | dayrange_full |    17 |    1.006 |  0.089 |    72 |    0.999 |  0.042 | 1.007 |     1.079
 GC      | dayrange_pm   |    17 |    0.814 |  0.084 |    72 |    1.044 |  0.090 | 0.780 |     0.792
 GC      | dayrange_rth  |    17 |    1.072 |  0.160 |    72 |    0.983 |  0.053 | 1.090 |     1.061
 GC      | rng_all       |    17 |    0.965 |  0.045 |    72 |    1.008 |  0.028 | 0.958 |     0.974
 GC      | rng_close     |    17 |    0.900 |  0.092 |    72 |    1.020 |  0.075 | 0.882 |     0.931
 GC      | rng_open      |    17 |    1.093 |  0.077 |    72 |    0.978 |  0.026 | 1.117 |     1.139
 GC      | rng_rth       |    17 |    1.025 |  0.089 |    72 |    0.993 |  0.036 | 1.031 |     1.014
 GC      | vol_all       |    17 |    0.954 |  0.049 |    72 |    1.010 |  0.029 | 0.944 |     0.966
 GC      | vol_close     |    17 |    0.876 |  0.096 |    72 |    1.025 |  0.100 | 0.854 |     0.894
 GC      | vol_open      |    17 |    1.157 |  0.118 |    72 |    0.963 |  0.038 | 1.201 |     1.175
 GC      | vol_rth       |    17 |    1.037 |  0.115 |    72 |    0.991 |  0.045 | 1.047 |     0.976
 NQ      | dayrange_full |     7 |    0.752 |  0.137 |    32 |    1.054 |  0.065 | 0.714 |     0.604
 NQ      | dayrange_pm   |     7 |    0.862 |  0.221 |    32 |    1.030 |  0.118 | 0.837 |     0.617
 NQ      | dayrange_rth  |     7 |    0.927 |  0.142 |    32 |    1.016 |  0.083 | 0.912 |     1.006
 NQ      | rng_all       |     7 |    0.913 |  0.167 |    32 |    1.020 |  0.043 | 0.894 |     0.727
 NQ      | rng_close     |     7 |    0.847 |  0.176 |    32 |    1.036 |  0.105 | 0.818 |     0.735
 NQ      | rng_open      |     7 |    0.921 |  0.119 |    32 |    1.017 |  0.052 | 0.905 |     0.881
 NQ      | rng_rth       |     7 |    0.936 |  0.153 |    32 |    1.015 |  0.066 | 0.922 |     0.917
 NQ      | vol_all       |     7 |    0.943 |  0.106 |    32 |    1.013 |  0.034 | 0.931 |     0.842
 NQ      | vol_close     |     7 |    0.865 |  0.068 |    32 |    1.030 |  0.056 | 0.840 |     0.857
 NQ      | vol_open      |     7 |    0.981 |  0.062 |    32 |    1.004 |  0.033 | 0.977 |     0.954
 NQ      | vol_rth       |     7 |    0.981 |  0.072 |    32 |    1.005 |  0.031 | 0.976 |     0.932
```

**One row is consistent across all three products, and it is the close band.** `vol_close` reads
0.837, 0.854 and 0.840. The medians agree at 0.888, 0.894 and 0.857, so it is not one outlier day
dragging a mean. `rng_close` reads 0.861, 0.882 and 0.818, medians 0.766, 0.931 and 0.735.

That is 14 to 18 percent less volume per bar in 14:00 to 16:00 ET on a Friday, measured against the
product's own 14:00 to 16:00 baseline. Being restricted to four fixed half-hour cells, it is
hour-controlled by construction and cannot be a different mix of hours.

**It is still not statistically separable on any single product.** Welch t on `vol_close`: ES 1.56,
GC 1.07, NQ 1.87. And the agreement of three products is worth less than it looks: **ES and NQ are
the same 7 calendar Fridays**, so there are two roughly independent observations here, equity index
and gold, not three.

A sign test does not rescue it either. Counting Fridays that fall below the non-Friday median:

```
 product |    metric     | fri_n | fri_below | pct_below
---------+---------------+-------+-----------+-----------
 ES      | vol_close     |     7 |         5 |      71.4
 GC      | rng_close     |    17 |        12 |      70.6
 GC      | vol_close     |    17 |        11 |      64.7
 GC      | rng_open      |    17 |         5 |      29.4
 GC      | vol_open      |    17 |         6 |      35.3
 NQ      | vol_close     |     7 |         5 |      71.4
```

GC `rng_close` at 12 of 17 is one-sided p = 0.072 on the binomial. GC `vol_close` at 11 of 17 is
p = 0.166. ES and NQ at 5 of 7 are p = 0.227. **Nothing reaches conventional significance.**

### 1.4 The GC result the whole-day number was hiding

Look at the two GC rows that run the other way. `vol_open` is **1.201** and `rng_open` is **1.117**,
with 12 of 17 Fridays **above** the non-Friday median on the range measure. Friday gold morning is
busier and wider than an ordinary morning, while Friday gold afternoon is quieter and narrower.

**The whole-day averages are consequently flat and say nothing happened:** GC `vol_all` 0.944,
`rng_all` 0.958, `dayrange_full` 1.007. A rule written off the whole-day number would conclude that
Friday is an ordinary day for gold. It is not an ordinary day; it is a **redistributed** day.

This is the clearest illustration in this report of why the hour-band control is not a formality. It
is usually described as a way to kill a false effect. Here it does the opposite and surfaces a real
one that averaging over the session cancels out.

The contrast that expresses it is the within-session tilt, open index minus close index, which is
paired inside the same day and therefore removes the day-level volatility that dominates the
unpaired comparisons above.

```sql
t as (select product, sd, extract(isodow from sd)=5 fri,
        v_open - v_close vtilt, r_open - r_close rtilt from dayidx)
```

```
 product |          metric           | fri_n | fri_mean | fri_se | oth_n | oth_mean | oth_se | diff  | fri_med | oth_med
---------+---------------------------+-------+----------+--------+-------+----------+--------+-------+---------+---------
 ES      | rng_tilt_open_minus_close |     7 |    0.033 |  0.052 |    30 |   -0.008 |  0.109 | 0.041 |   0.050 |   0.085
 GC      | rng_tilt_open_minus_close |    17 |    0.193 |  0.057 |    72 |   -0.042 |  0.075 | 0.235 |   0.253 |   0.076
 NQ      | rng_tilt_open_minus_close |     7 |    0.074 |  0.071 |    32 |   -0.019 |  0.091 | 0.093 |   0.136 |   0.077
 ES      | vol_tilt_open_minus_close |     7 |    0.065 |  0.044 |    30 |   -0.015 |  0.082 | 0.080 |   0.056 |   0.005
 GC      | vol_tilt_open_minus_close |    17 |    0.281 |  0.079 |    72 |   -0.062 |  0.104 | 0.343 |   0.397 |   0.087
 NQ      | vol_tilt_open_minus_close |     7 |    0.116 |  0.062 |    32 |   -0.026 |  0.059 | 0.142 |   0.134 |   0.010
```

GC: Welch t = 2.63 on volume tilt and 2.49 on range tilt, against a non-Friday baseline that is flat
(-0.062 and -0.042). Medians separate as cleanly as means, 0.397 against 0.087 and 0.253 against
0.076. ES and NQ carry the same sign at a third to a half the size, on 7 Fridays, t = 0.86 and 1.66
on volume.

**I chose this contrast after seeing the band numbers, so the p-value is not honest as stated.** It
is a re-expression of two rows I had already looked at, with better power, not an independent test.
The check that partly answers that objection is a split of GC's Fridays into two halves by date:

```
     half     |  metric  | fri_n | fri_mean | fri_se | fri_med | oth_n | oth_mean | oth_se | oth_med | diff
--------------+----------+-------+----------+--------+---------+-------+----------+--------+---------+-------
 H1 Mar-Jun14 | rng_tilt |    11 |    0.171 |  0.079 |   0.214 |    43 |   -0.002 |  0.060 |   0.093 | 0.173
 H2 Jun15-Sep | rng_tilt |     6 |    0.232 |  0.078 |   0.298 |    29 |   -0.102 |  0.165 |   0.059 | 0.334
 H1 Mar-Jun14 | vol_tilt |    11 |    0.274 |  0.109 |   0.445 |    43 |   -0.019 |  0.084 |   0.084 | 0.293
 H2 Jun15-Sep | vol_tilt |     6 |    0.292 |  0.111 |   0.348 |    29 |   -0.127 |  0.228 |   0.090 | 0.419
```

Both halves carry the same sign and a similar size, and the Friday means are stable across the split
(0.274 and 0.292 on volume, 0.171 and 0.232 on range) while the non-Friday means sit near zero in
both. Each half alone is t = 2.13 and 1.65 on volume. **That is about as much as 17 Fridays in one
calendar year can establish**, and it is not the same thing as an out-of-sample year.

### 1.5 The Wednesday spike, which does not survive

The unpaired band tables show a Wednesday close-band excess: `rng_close` means of 1.422 for ES,
1.272 for GC and 1.387 for NQ. It is an artifact of one session.

```
 product | dow | n  | vol_mean | vol_med | rng_mean | rng_med | rng_max | rng_max_day
---------+-----+----+----------+---------+----------+---------+---------+-------------
 ES      | Wed |  7 |    1.251 |   0.945 |    1.422 |   0.907 |    3.80 | 2026-06-17
 GC      | Wed | 18 |    1.412 |   0.860 |    1.272 |   0.848 |    5.26 | 2026-06-17
 NQ      | Wed |  7 |    1.175 |   0.908 |    1.387 |   0.970 |    3.55 | 2026-06-17
```

Every median is **below** 1.0 while every mean is well above it, and the maximum is the same calendar
date on all three products at once. Cross-product synchrony on a single date is the signature of a
scheduled macro event, not of a weekday. **Verdict: not a weekday effect.** This is also the reason
section 1.3's Friday close-band result is worth more than its t statistic alone: there the medians
move with the means, and here they do not.

### 1.6 Verdicts for section 1

| claim | product | measured | n | hour control | verdict |
|---|---|---|---|---|---|
| Friday extremal range is 60 to 80 percent of Wednesday's | GC | 0.92 full, 1.03 RTH | 17 v 18 | n/a, fixed window | **refuted** |
| same | ES | 0.83 full, 0.86 RTH | 7 v 7 | n/a, fixed window | **not supported**, and too thin |
| same | NQ | 0.81 full, 0.96 RTH | 7 v 7 | n/a, fixed window | **not supported**, and too thin |
| Friday 14:00 to 16:00 is quieter | all three | 0.84 to 0.85 volume, 0.82 to 0.88 range | 7, 17, 7 | **yes, by construction** | description |
| Friday gold is front-loaded, morning over afternoon | GC | tilt +0.34 vol, +0.24 range against a flat baseline | 17 v 72 | **yes, by construction** | **finding, weakly held**, post hoc contrast, split-half stable |
| Friday ES and NQ whole-session range deficit | ES, NQ | 0.85 and 0.71 | 7 each | fails: absent from RTH | inconclusive, and it is an overnight effect if real |
| Wednesday close-band expansion | all three | mean 1.27 to 1.42 | 7, 18, 7 | n/a | **refuted**, one shared date |

---

## 2. Month end and quarter end

### 2.1 The prediction

**Prediction:** index and fund rebalancing concentrates into the last few sessions of a month and
more strongly into the last few of a quarter, so volume should be elevated across the last three
trading days, with the excess concentrated in the closing band where the market-on-close imbalance
prints. Quarter ends should show a larger version of the same.

### 2.2 The census, run before any comparison

The brief asks for the number of month ends and quarter ends in the sample, and this is the step
that decides whether the section can be written at all.

The trading calendar is built from **history plus live** bars, not from the analysis sample. That
matters: the July history hole removes sessions from the measurement, and if the calendar were built
from the same filtered set, the last surviving day of July would be mislabelled as the month end.
Building the calendar from both sources keeps the true last trading day identified even where no
usable bars exist for it.

```sql
cal as (select product, sd from allb group by 1,2 having count(1) >= 1000),
ranked as (select product, sd,
    row_number() over (partition by product, date_trunc('month',sd) order by sd desc) rm,
    row_number() over (partition by product, date_trunc('quarter',sd) order by sd desc) rq
  from cal)
```

```
 product |   mth   | cal_last3 | kept_last3 |  last_td   | last_td_kept | cal_lastq5 | kept_lastq5
---------+---------+-----------+------------+------------+--------------+------------+-------------
 ES      | 2026-06 |         3 |          3 | 2026-06-30 | t            |          5 |           5
 ES      | 2026-07 |         3 |          0 | 2026-07-31 | f            |          0 |           0
 ES      | 2026-08 |         3 |          3 | 2026-08-31 | t            |          1 |           1
 ES      | 2026-09 |         3 |          3 | 2026-09-04 | t            |          4 |           4
 GC      | 2026-03 |         3 |          3 | 2026-03-31 | t            |          3 |           3
 GC      | 2026-04 |         3 |          3 | 2026-04-30 | t            |          0 |           0
 GC      | 2026-05 |         3 |          3 | 2026-05-29 | t            |          0 |           0
 GC      | 2026-06 |         3 |          3 | 2026-06-30 | t            |          5 |           5
 GC      | 2026-07 |         3 |          1 | 2026-07-29 | f            |          0 |           0
 GC      | 2026-08 |         3 |          3 | 2026-08-31 | t            |          1 |           1
 GC      | 2026-09 |         3 |          3 | 2026-09-04 | t            |          4 |           4
 NQ      | 2026-06 |         3 |          3 | 2026-06-30 | t            |          5 |           5
 NQ      | 2026-07 |         3 |          0 | 2026-07-31 | f            |          0 |           0
 NQ      | 2026-08 |         3 |          3 | 2026-08-31 | t            |          1 |           1
 NQ      | 2026-09 |         3 |          3 | 2026-09-04 | t            |          4 |           4
```

**Two traps are visible in that output and both would have produced a fake result.**

**Trap 1, the incomplete period.** The 2026-09 row claims a month end of 2026-09-04 with all three
days kept. September is not over. Ranking days descending inside a calendar month labels the last
day so far as the month's last day, and the same happens to the quarter: Q3 2026 runs to 09-30, so
its "last five" were assigned to 2026-08-31 plus 09-01 to 09-04. Every incomplete period is excluded
below. **The healthy case for this query is that the current month and quarter return nothing at
all**, and they did not, so the filter is required rather than defensive.

**Trap 2, July.** ES and NQ keep **zero** of July's last three sessions and GC keeps one; 2026-07-31
survives on none of the three products. A month end where the last trading day itself is missing is
not a partially observed month end, it is a different thing, so July is dropped whole rather than
measured on what remains.

**What is left after both filters:**

| period | GC | ES | NQ |
|---|---|---|---|
| complete month ends, all 3 days kept | 5 (Mar, Apr, May, Jun, Aug) | 2 (Jun, Aug) | 2 (Jun, Aug) |
| complete quarter ends | 2, one of them truncated | 1 | 1 |

**Quarter end cannot be measured on this sample and this section does not attempt it.** ES and NQ
have exactly one complete quarter end each (Q2 2026), and GC has two of which Q1 2026 is truncated by
the start of the sample to three of its last five days. One observation is not a comparison. This is
a limit of the window, not a result about quarter ends.

### 2.3 Month end, and the artifact that nearly became a finding

The first pass compared all retained last-three-day sessions against all other retained sessions.

```
 product |    metric     | me_n | me_mean | me_se | me_med | oth_n | oth_mean | oth_se | oth_med | ratio
---------+---------------+------+---------+-------+--------+-------+----------+--------+---------+-------
 GC      | dayrange_full |   15 |   1.166 | 0.091 |  1.109 |    70 |    0.957 |  0.042 |   0.889 | 1.218
 GC      | rng_all       |   15 |   1.069 | 0.056 |  0.965 |    70 |    0.985 |  0.028 |   0.928 | 1.086
 GC      | vol_all       |   15 |   1.053 | 0.042 |  1.012 |    70 |    0.984 |  0.031 |   0.918 | 1.069
 ES      | dayrange_full |    6 |   0.992 | 0.127 |  0.997 |    27 |    1.000 |  0.064 |   0.967 | 0.992
 NQ      | dayrange_full |    6 |   0.905 | 0.164 |  0.897 |    29 |    1.062 |  0.070 |   1.078 | 0.852
```

GC's daily range at 1.218 with Welch t = 2.09 is the only cell in this section that would have
passed a naive significance filter. **It is an artifact and the per-month breakdown is what exposes
it.** The three days of a month end are consecutive sessions and are not three independent
observations, so the honest unit is the month end. Listing them:

```
 product |   mth   | n_me | me_range | oth_range_same_month | n_oth | me_vol | oth_vol_same_month
---------+---------+------+----------+----------------------+-------+--------+--------------------
 ES      | 2026-06 |    3 |    1.252 |                1.277 |     8 |  1.109 |              1.081
 ES      | 2026-08 |    3 |    0.733 |                0.713 |     9 |  0.956 |              0.852
 GC      | 2026-03 |    3 |    1.611 |                      |     0 |  1.283 |
 GC      | 2026-04 |    3 |    1.035 |                0.981 |    18 |  0.970 |              1.064
 GC      | 2026-05 |    3 |    1.173 |                0.906 |    17 |  1.064 |              0.887
 GC      | 2026-06 |    3 |    0.985 |                1.045 |    18 |  0.927 |              1.085
 GC      | 2026-08 |    3 |    1.026 |                0.935 |     9 |  1.021 |              0.963
 NQ      | 2026-06 |    3 |    1.261 |                1.379 |     8 |  1.099 |              1.057
 NQ      | 2026-08 |    3 |    0.549 |                0.694 |     9 |  0.959 |              0.896
```

**Look at the GC 2026-03 row: `me_range` is 1.611 and `oth_range_same_month` is empty, on zero
ordinary sessions.** The GC sample begins on 2026-03-27, and 2026-03-27, 03-30 and 03-31 are the
last three trading days of March. So every GC session in March is flagged as month end, and that
block is being compared not against March but against the pooled average of five later months. It is
the first three days of the sample wearing a month-end label.

Requiring each month to carry at least five ordinary retained sessions of its own removes it:

```
 product |    metric     | me_n | me_mean | me_se | me_med | oth_n | oth_mean | oth_se | oth_med | ratio
---------+---------------+------+---------+-------+--------+-------+----------+--------+---------+-------
 ES      | dayrange_full |    6 |   0.992 | 0.127 |  0.997 |    17 |    0.978 |  0.096 |   0.846 | 1.014
 ES      | rng_all       |    6 |   1.109 | 0.180 |  0.923 |    17 |    0.969 |  0.081 |   0.912 | 1.145
 ES      | rng_close     |    6 |   0.965 | 0.129 |  0.865 |    17 |    1.112 |  0.198 |   0.862 | 0.867
 ES      | vol_all       |    6 |   1.033 | 0.069 |  1.011 |    17 |    0.960 |  0.065 |   0.897 | 1.076
 ES      | vol_close     |    6 |   1.025 | 0.057 |  1.059 |    17 |    1.050 |  0.121 |   0.900 | 0.976
 GC      | dayrange_full |   12 |   1.055 | 0.085 |  0.999 |    62 |    0.973 |  0.046 |   0.892 | 1.085
 GC      | rng_all       |   12 |   0.974 | 0.028 |  0.943 |    62 |    1.005 |  0.031 |   0.937 | 0.969
 GC      | rng_close     |   12 |   0.882 | 0.130 |  0.734 |    62 |    1.019 |  0.084 |   0.809 | 0.866
 GC      | vol_all       |   12 |   0.995 | 0.034 |  0.966 |    62 |    1.007 |  0.033 |   0.950 | 0.988
 GC      | vol_close     |   12 |   0.832 | 0.141 |  0.644 |    62 |    1.040 |  0.113 |   0.813 | 0.799
 NQ      | dayrange_full |    6 |   0.905 | 0.164 |  0.897 |    17 |    1.016 |  0.104 |   1.048 | 0.891
 NQ      | rng_all       |    6 |   1.051 | 0.158 |  0.879 |    17 |    0.951 |  0.070 |   0.900 | 1.106
 NQ      | rng_close     |    6 |   0.902 | 0.141 |  0.776 |    17 |    1.087 |  0.192 |   0.816 | 0.830
 NQ      | vol_all       |    6 |   1.029 | 0.080 |  0.965 |    17 |    0.971 |  0.061 |   0.977 | 1.059
 NQ      | vol_close     |    6 |   0.972 | 0.038 |  0.928 |    17 |    1.053 |  0.101 |   0.940 | 0.923
```

**GC's range ratio falls from 1.218 to 1.085 and its t from 2.09 to 0.85. Its volume ratio falls from
1.069 to 0.988, which is no effect at all.** The entire apparent month-end signal on the product with
the largest sample was one three-session block sitting on the sample boundary.

The within-month pairing in the per-month table says the same thing without any pooling. GC's four
comparable months split three up and one down on range (+0.054, +0.267, -0.060, +0.091) and two up
two down on volume. ES splits one up one down. NQ is down in both months.

### 2.4 What the closing band says, which is the opposite of the prediction

The prediction was that the month-end excess concentrates in the closing band. After the boundary
month is removed, `vol_close` reads 0.976 for ES, **0.799** for GC and 0.923 for NQ, and `rng_close`
reads 0.867, 0.866 and 0.830. Every one of the six is below 1.

The direction is consistent and it is the wrong direction for the prediction: the last three sessions
of a month are, if anything, **quieter** into the close than an ordinary session, not busier. GC's
0.799 carries t = 1.15 on 12 sessions from 4 month ends, so it is not established either. I record it
as a direction that is worth re-testing on a longer window rather than as a result. It should not be
used to write a rule in either direction.

### 2.5 Verdicts for section 2

| claim | product | measured | n (month ends) | hour control | verdict |
|---|---|---|---|---|---|
| Month end lifts volume | GC | 0.988 | 4 | yes, by construction | **no effect** |
| Month end lifts volume | ES, NQ | 1.076, 1.059 | 2 each | yes | inconclusive, too thin |
| Month end lifts daily range | GC | 1.085, t = 0.85 | 4 | fixed window | **not established**; 1.218 before the boundary fix |
| Month end lifts daily range | ES, NQ | 1.014, 0.891 | 2 each | fixed window | inconclusive, too thin |
| Month-end excess concentrates into the close | all three | 0.80 to 0.98, all below 1 | 4, 2, 2 | yes, by construction | **direction is opposite to the prediction**, not established |
| Quarter end does anything | all three | not measured | 1 each | n/a | **cannot be measured on this window** |

---

## 3. Options expiration days

### 3.1 Dates, and where they came from

**Dates are leg 2's, taken from `docs/mech-calendar/2026-09-07/exchange-calendars.md` sections 4.1 and
4.2. None was recomputed here**, per amendment 1. The brief's original instruction to derive them
from the exchange rule or from the persisted chain is superseded, and the options tables in the
database were not consulted.

ES and NQ, third-Friday expirations: 2026-02-20, 03-20 (quad witch), 04-17, 05-15, **06-18** (quad
witch, a **Thursday**, shifted off Juneteenth), 07-17, 08-21. 09-18 is in the future.

GC, COMEX gold monthly OG terminations: 2026-02-24, 03-26, 04-27, 05-26, 06-25, 07-28, 08-26. 09-24
is in the future.

**Per amendment 2, the ES and NQ options this system ingests are CBOE SPX and NDX chains rather than
CME ES and NQ options.** These dates are written as calendar dates. Nothing below asserts which
options pool caused any effect; attribution is leg 4's work.

### 3.2 Which dates survive, checked rather than assumed

```
 product |     sd     | dow |      kind       | history_bars | retained
---------+------------+-----+-----------------+--------------+----------
 ES      | 2026-02-20 | Fri | third Friday    |            0 | f
 ES      | 2026-03-20 | Fri | quad witch      |            0 | f
 ES      | 2026-04-17 | Fri | third Friday    |            0 | f
 ES      | 2026-05-15 | Fri | third Friday    |            0 | f
 ES      | 2026-06-18 | Thu | quad witch, Thu |         1380 | t
 ES      | 2026-07-17 | Fri | third Friday    |         1297 | t
 ES      | 2026-08-21 | Fri | third Friday    |         1366 | t
 GC      | 2026-02-24 | Tue | OG monthly      |            0 | f
 GC      | 2026-03-26 | Thu | OG monthly      |            0 | f
 GC      | 2026-04-27 | Mon | OG monthly      |         1378 | t
 GC      | 2026-05-26 | Tue | OG monthly      |         1380 | t
 GC      | 2026-06-25 | Thu | OG monthly      |         1379 | t
 GC      | 2026-07-28 | Tue | OG monthly      |         1253 | t
 GC      | 2026-08-26 | Wed | OG monthly      |         1380 | t
 NQ      | 2026-06-18 | Thu | quad witch, Thu |         1380 | t
 NQ      | 2026-07-17 | Fri | third Friday    |         1297 | t
 NQ      | 2026-08-21 | Fri | third Friday    |         1366 | t
```

The zeros before June for ES and NQ are the back-month exclusion of section 0.6, not missing data:
`ESU6` and `NQU6` existed then and were trading a handful of lots a minute as back months. The zeros
for GC in February and March are before the GC sample starts. **Both quad-witch dates the brief hoped
for, 2026-03-20 and the earlier one, are outside the usable window.** 2026-06-18 is in, and it is the
only quad witch measurable here.

**Retained: ES 3, NQ 3, GC 5.** Every one of these is at or below half the brief's description
threshold.

### 3.3 Three structural problems with the ES and NQ dates, and why GC is the cleaner test

1. **Two of the three ES and NQ dates are Fridays** (07-17, 08-21), and section 1 found a Friday
   closing-band effect. Any ES or NQ expiry statistic measured against all other days carries that
   Friday effect inside it.
2. **2026-06-18 is the quarterly roll.** It is the session on which the June contract expires and
   `ESU6` and `NQU6`, the contracts measured here, become the front month. Volume on that date is
   roll flow as much as expiry flow, and the two cannot be separated on this data.
3. **GC has none of these problems.** Its five OG terminations fall on a Monday, two Tuesdays, a
   Wednesday and a Thursday. **Not one is a Friday**, so the Friday effect cannot contaminate it, and
   COMEX gold's futures roll does not coincide with the OG termination.

So GC at n = 5 is both the largest and the cleanest expiry sample here, and it is still five.

### 3.4 A session can pass the bar-count filter and still be missing an hour

Auditing half-hour cell coverage across all 165 retained sessions:

```
 product |     sd     | dow | rth_cells | close_cells | all_cells
---------+------------+-----+-----------+-------------+-----------
 ES      | 2026-07-17 | Fri |        13 |           4 |        44
 GC      | 2026-04-17 | Fri |        13 |           4 |        45
 GC      | 2026-07-17 | Fri |        13 |           4 |        45
 GC      | 2026-07-28 | Tue |        11 |           2 |        42
 NQ      | 2026-07-17 | Fri |        13 |           4 |        44
 NQ      | 2026-07-28 | Tue |        11 |           2 |        42
```

**GC 2026-07-28 is an expiry date, it passed the 1,250-bar filter with 1,253 bars, and it has zero
history bars anywhere in 15:00 to 16:00 ET.** A closing-band index computed on it would silently
average two cells instead of four and report a number that looks like every other number. It is
excluded from everything in this section, because the pinning measure requires a 15:59 bar and the
join drops the whole row, which is the correct behaviour arrived at by luck rather than by design.

**Exposure elsewhere in this report:** 6 sessions of 165 miss any cell and only these two miss
closing-band cells. Both are Tuesdays, so both sit in the comparison group and not the treatment
group of every Friday test in section 1. The perturbation is one session in 72 and one in 32. I am
recording this rather than re-running sections 1 and 2, and a longer study should filter on cell
coverage rather than on a bar count.

**GC's usable expiry count is therefore 4, not 5.**

### 3.5 Every expiry day, individually

At this n a pooled mean hides more than it shows, so here is each day.

```
 product |     sd     | dow | v_all | v_close | r_close | dr_full | dr_rth | pin_own | pin_atr
---------+------------+-----+-------+---------+---------+---------+--------+---------+---------
 ES      | 2026-06-18 | Thu | 1.111 |   1.022 |   1.042 |   1.002 |  0.748 |   0.125 |   0.093
 ES      | 2026-07-17 | Fri | 1.436 |   1.161 |   1.358 |   1.180 |  1.073 |   0.136 |   0.146
 ES      | 2026-08-21 | Fri | 0.821 |   0.769 |   0.653 |   0.671 |  0.605 |   0.104 |   0.063
 GC      | 2026-04-27 | Mon | 0.648 |   0.507 |   0.514 |   0.558 |  0.570 |   0.101 |   0.057
 GC      | 2026-05-26 | Tue | 0.901 |   1.128 |   0.754 |   0.893 |  0.810 |   0.049 |   0.039
 GC      | 2026-06-25 | Thu | 1.076 |   0.851 |   1.021 |   0.757 |  0.670 |   0.090 |   0.060
 GC      | 2026-08-26 | Wed | 0.801 |   0.631 |   0.825 |   0.814 |  0.806 |   0.288 |   0.232
 NQ      | 2026-06-18 | Thu | 1.019 |   0.940 |   0.998 |   1.186 |  0.943 |   0.269 |   0.254
 NQ      | 2026-07-17 | Fri | 1.289 |   1.158 |   1.407 |   1.263 |  1.543 |   0.055 |   0.084
 NQ      | 2026-08-21 | Fri | 0.843 |   0.764 |   0.537 |   0.550 |  0.646 |   0.152 |   0.098
```

`pin_own` is the distance of the 15:59 close from the RTH midpoint, divided by that session's own RTH
range. It runs from 0 (closed exactly at the midpoint) to 0.5 (closed on an extreme) and is scale
free. `pin_atr` is the same numerator divided by the contract's average RTH range, so it is in ATR
units as the brief asked, but it shrinks mechanically on a narrow day and must be read beside
`dr_rth`.

**Volume and range on expiry days: nothing.** ES's three sessions read 1.111, 1.436 and 0.821 on
`v_all`; NQ's read 1.019, 1.289 and 0.843. 2026-07-17 is the busiest and 2026-08-21 among the
quietest, on both products, so the two ordinary third Fridays in the sample disagree with each other
about the sign of the effect. GC's four read 0.648, 0.901, 1.076 and 0.801, mean 0.857, which is
below its own baseline rather than above it.

### 3.6 The pinning proxy, which is the one thing here that points anywhere

Pooled, with `pin_own` as the honest measure:

```
 product |  metric  | ex_n | ex_mean | ex_med | oth_n | oth_mean | oth_se | oth_med | ratio
---------+----------+------+---------+--------+-------+----------+--------+---------+-------
 ES      | pin_own  |    3 |   0.122 |  0.125 |    34 |    0.251 |  0.021 |   0.241 | 0.486
 ES      | pin_atr  |    3 |   0.101 |  0.093 |    34 |    0.261 |  0.030 |   0.203 | 0.386
 GC      | pin_own  |    4 |   0.132 |  0.095 |    84 |    0.251 |  0.016 |   0.258 | 0.525
 GC      | pin_atr  |    4 |   0.097 |  0.059 |    84 |    0.283 |  0.028 |   0.219 | 0.344
 NQ      | pin_own  |    3 |   0.159 |  0.152 |    35 |    0.248 |  0.026 |   0.283 | 0.641
 NQ      | pin_atr  |    3 |   0.145 |  0.098 |    35 |    0.253 |  0.036 |   0.195 | 0.576
```

The non-expiry baseline is 0.248 to 0.251 on all three products, which is what a close distributed
without preference inside its own day's range would give, since the mean of a uniform draw on
[0, 0.5] is 0.25. Expiry days sit at 0.12 to 0.16, roughly half of that.

**GC's `pin_atr` of 0.344 is partly an artifact and `pin_own` is why we know.** GC expiry days are
narrow (`dr_full` 0.744), so dividing by a fixed contract average shrinks the number for a reason
that has nothing to do with where the close landed. The scale-free `pin_own` still falls to 0.525, so
a real part of it survives. ES and NQ have ordinary-width expiry days (`dayrange_full` 0.947 and
1.002) and their `pin_own` falls anyway.

**The weekday control, which the brief demands and which changes the reading for NQ.** Pinning by
weekday, across the whole sample:

```
 product | dow | n  | pin_own_mean | pin_own_med | pin_own_se
---------+-----+----+--------------+-------------+------------
 ES      | Mon |  8 |        0.267 |       0.307 |      0.050
 ES      | Tue |  8 |        0.217 |       0.220 |      0.038
 ES      | Wed |  7 |        0.222 |       0.240 |      0.047
 ES      | Thu |  7 |        0.248 |       0.225 |      0.054
 ES      | Fri |  7 |        0.247 |       0.237 |      0.042
 GC      | Mon | 17 |        0.214 |       0.208 |      0.035
 GC      | Tue | 18 |        0.345 |       0.393 |      0.032
 GC      | Wed | 18 |        0.242 |       0.233 |      0.039
 GC      | Thu | 18 |        0.220 |       0.259 |      0.031
 GC      | Fri | 17 |        0.203 |       0.179 |      0.035
 NQ      | Mon |  8 |        0.261 |       0.313 |      0.058
 NQ      | Tue |  8 |        0.226 |       0.196 |      0.055
 NQ      | Wed |  7 |        0.281 |       0.384 |      0.055
 NQ      | Thu |  8 |        0.249 |       0.276 |      0.057
 NQ      | Fri |  7 |        0.183 |       0.152 |      0.056
```

**ES Fridays do not pin.** 0.247 against a Monday to Thursday range of 0.217 to 0.267, so ES's expiry
result is not a Friday effect wearing an expiry label. **NQ Fridays are the lowest day of its week at
0.183**, and two of NQ's three expiry dates are Fridays, so NQ's expiry number is partly the Friday
effect. Note also that those Friday cells contain the expiry Fridays themselves, which makes the
control conservative rather than generous.

Comparing each expiry day against its own product and weekday mean:

| product | date | weekday | `pin_own` | that weekday's mean | below? |
|---|---|---|---|---|---|
| ES | 2026-06-18 | Thu | 0.125 | 0.248 | yes |
| ES | 2026-07-17 | Fri | 0.136 | 0.247 | yes |
| ES | 2026-08-21 | Fri | 0.104 | 0.247 | yes |
| GC | 2026-04-27 | Mon | 0.101 | 0.214 | yes |
| GC | 2026-05-26 | Tue | 0.049 | 0.345 | yes |
| GC | 2026-06-25 | Thu | 0.090 | 0.220 | yes |
| GC | 2026-08-26 | Wed | 0.288 | 0.242 | **no** |
| NQ | 2026-06-18 | Thu | 0.269 | 0.249 | **no** |
| NQ | 2026-07-17 | Fri | 0.055 | 0.183 | yes |
| NQ | 2026-08-21 | Fri | 0.152 | 0.183 | yes |

**8 of 10 close nearer the midpoint than their own weekday's average.** A sign test gives one-sided
p = 0.055, and the test is conservative because each weekday mean includes its own expiry days. But
10 product-days are not 10 observations: ES and NQ share three calendar dates, so the independent
units are 4 GC expiries and 3 equity-index dates, at most 7.

**Verdict: a description with a consistent direction, not a finding.** The direction agrees with what
pinning would predict and it survives a weekday control on ES and on GC. It rests on 4 and 3
independent dates and it must not be turned into a rule on this evidence.

### 3.7 Verdicts for section 3

| claim | product | measured | n (expiry days) | hour / weekday control | verdict |
|---|---|---|---|---|---|
| Expiry day lifts volume | GC | 0.857 | 4 | yes, by construction | **no effect, and the sign is negative** |
| Expiry day lifts volume | ES, NQ | 1.123, 1.050 | 3 each | fails: 2 of 3 are Fridays, 1 is the roll | inconclusive |
| Expiry day lifts range | all three | 0.744, 0.947, 1.002 | 4, 3, 3 | fixed window | **no effect** |
| Expiry day lifts closing-band activity | GC | 0.769 vol, 0.768 range | 4 | yes, by construction | **no effect, sign is negative** |
| Price closes nearer the midpoint on expiry (pinning) | ES | 0.486 scale free | 3 | **survives weekday control** | description |
| same | GC | 0.525 scale free | 4 | **survives weekday control** | description, the cleanest of the three |
| same | NQ | 0.641 scale free | 3 | **partly confounded**, NQ Fridays pin anyway | description, weakest |
| Quad witch differs from an ordinary expiry | ES, NQ | not measured | 1 | n/a | **cannot be measured**, and that one date is also the roll |

---

## 4. The day after monthly opex

### 4.1 The prediction, and why it cannot be tested

**Prediction:** with the expiring options gone, the pinning constraint releases, so the following
session should show more range and more directional travel than an ordinary Monday.

The sample contains three ES and NQ expiration dates, so there are three candidate follow-on
sessions. All three are named and checked rather than assumed:

```
 product |     sd     | dow |               kind               | history_bars | retained | v_all | r_all | dr_full
---------+------------+-----+----------------------------------+--------------+----------+-------+-------+---------
 ES      | 2026-06-19 | Fri | day after quad witch, Juneteenth |         1140 | f        |       |       |
 ES      | 2026-07-20 | Mon | Monday after 07-17               |          422 | f        |       |       |
 ES      | 2026-08-24 | Mon | Monday after 08-21               |         1366 | t        | 0.852 | 0.864 |   0.614
 NQ      | 2026-06-19 | Fri | day after quad witch, Juneteenth |         1140 | f        |       |       |
 NQ      | 2026-07-20 | Mon | Monday after 07-17               |          423 | f        |       |       |
 NQ      | 2026-08-24 | Mon | Monday after 08-21               |         1366 | t        | 0.977 | 0.890 |   0.921
```

**One session survives per product, and it is the same calendar date.**

- **2026-06-19** is the day after the June quad witch and it is **Juneteenth**, a US holiday with a
  shortened session of 1,140 bars. It is excluded by the sample rule, correctly. Note the shape of
  this: because the June expiration itself moved to Thursday 06-18 to avoid the holiday, the "day
  after" lands on the holiday. That is a structural consequence of the shift leg 2 documented, not
  bad luck, and it will recur whenever a third Friday is displaced by a Friday holiday.
- **2026-07-20** holds 422 history bars of 1,380, inside the July hole.
- **2026-08-24** is the only usable one.

### 4.2 The single observation, reported as a single observation

ES 2026-08-24: `v_all` 0.852 against a Monday baseline of 0.903 across 8 Mondays, `dayrange_full`
0.614. NQ: `v_all` 0.977 against a Monday baseline of 0.897, `dayrange_full` 0.921.

**One product is below its Monday baseline and the other above it.** Even taken at face value, one
date cannot distinguish a post-expiry effect from that particular Monday.

**Verdict: cannot be measured on this window. n = 1.** This is a limit of the sample, not evidence
that the effect is absent. A test needs roughly a year of clean history, which would give 12 dates,
and it needs the July hole backfilled.

---

## 5. Hour-band interaction

### 5.1 What this section is for

Section 1 measured the Friday effect in two named bands because the brief named them. That is not
enough to say where an effect lives, so this section profiles the whole clock. Every session is cut
into six bands, each session's index is computed inside each band against that band's own baseline,
and Friday is compared with Monday to Thursday.

**Means:**

```
 product |          band           | fri_n | fri_vol | oth_vol | vol_ratio | fri_rng | oth_rng | rng_ratio
---------+-------------------------+-------+---------+---------+-----------+---------+---------+-----------
 ES      | 1 overnight 18:00-08:59 |     7 |   0.920 |   1.020 |     0.902 |   0.887 |   1.027 |     0.864
 ES      | 2 pre-open 09:00-09:29  |     7 |   1.141 |   0.967 |     1.180 |   1.019 |   0.996 |     1.023
 ES      | 3 open 09:30-10:29      |     7 |   0.929 |   1.017 |     0.914 |   0.918 |   1.019 |     0.900
 ES      | 4 midday 10:30-13:59    |     7 |   1.048 |   0.989 |     1.060 |   1.044 |   0.990 |     1.054
 ES      | 5 close 14:00-15:59     |     7 |   0.864 |   1.032 |     0.837 |   0.885 |   1.027 |     0.861
 ES      | 6 post 16:00-16:59      |     7 |   1.201 |   0.953 |     1.260 |   1.144 |   0.966 |     1.184
 GC      | 1 overnight 18:00-08:59 |    17 |   0.900 |   1.024 |     0.879 |   0.927 |   1.017 |     0.912
 GC      | 2 pre-open 09:00-09:29  |    17 |   1.013 |   0.997 |     1.017 |   1.030 |   0.993 |     1.037
 GC      | 3 open 09:30-10:29      |    17 |   1.157 |   0.963 |     1.201 |   1.093 |   0.978 |     1.117
 GC      | 4 midday 10:30-13:59    |    17 |   1.095 |   0.977 |     1.121 |   1.076 |   0.982 |     1.096
 GC      | 5 close 14:00-15:59     |    17 |   0.876 |   1.025 |     0.854 |   0.900 |   1.020 |     0.882
 GC      | 6 post 16:00-16:59      |    17 |   1.175 |   0.955 |     1.231 |   1.105 |   0.972 |     1.137
 NQ      | 1 overnight 18:00-08:59 |     7 |   0.920 |   1.018 |     0.904 |   0.897 |   1.023 |     0.877
 NQ      | 2 pre-open 09:00-09:29  |     7 |   0.978 |   1.005 |     0.973 |   0.964 |   1.008 |     0.957
 NQ      | 3 open 09:30-10:29      |     7 |   0.981 |   1.004 |     0.977 |   0.921 |   1.017 |     0.905
 NQ      | 4 midday 10:30-13:59    |     7 |   1.048 |   0.990 |     1.059 |   0.991 |   1.002 |     0.989
 NQ      | 5 close 14:00-15:59     |     7 |   0.865 |   1.030 |     0.840 |   0.847 |   1.036 |     0.818
 NQ      | 6 post 16:00-16:59      |     7 |   1.034 |   0.992 |     1.041 |   0.961 |   1.009 |     0.953
```

**Medians, which change two of the readings:**

```
 product |          band           | fri_n | fri_vol_med | oth_vol_med | fri_rng_med | oth_rng_med
---------+-------------------------+-------+-------------+-------------+-------------+-------------
 ES      | 1 overnight 18:00-08:59 |     7 |       0.776 |       1.006 |       0.708 |       0.947
 ES      | 2 pre-open 09:00-09:29  |     7 |       1.268 |       0.866 |       0.935 |       0.896
 ES      | 3 open 09:30-10:29      |     7 |       0.850 |       1.017 |       0.784 |       0.977
 ES      | 4 midday 10:30-13:59    |     7 |       0.919 |       0.921 |       0.974 |       0.872
 ES      | 5 close 14:00-15:59     |     7 |       0.839 |       0.945 |       0.653 |       0.853
 ES      | 6 post 16:00-16:59      |     7 |       1.042 |       0.916 |       0.725 |       0.804
 GC      | 1 overnight 18:00-08:59 |    17 |       0.877 |       0.969 |       0.877 |       0.956
 GC      | 2 pre-open 09:00-09:29  |    17 |       0.724 |       0.835 |       0.841 |       0.893
 GC      | 3 open 09:30-10:29      |    17 |       1.074 |       0.913 |       1.080 |       0.949
 GC      | 4 midday 10:30-13:59    |    17 |       0.869 |       0.904 |       0.971 |       0.921
 GC      | 5 close 14:00-15:59     |    17 |       0.723 |       0.809 |       0.798 |       0.857
 GC      | 6 post 16:00-16:59      |    17 |       0.905 |       0.797 |       0.982 |       0.829
 NQ      | 1 overnight 18:00-08:59 |     7 |       0.799 |       1.005 |       0.732 |       0.998
 NQ      | 2 pre-open 09:00-09:29  |     7 |       1.127 |       0.916 |       0.889 |       0.935
 NQ      | 3 open 09:30-10:29      |     7 |       0.939 |       0.984 |       0.878 |       0.997
 NQ      | 4 midday 10:30-13:59    |     7 |       0.956 |       0.976 |       0.954 |       0.928
 NQ      | 5 close 14:00-15:59     |     7 |       0.805 |       0.940 |       0.633 |       0.861
 NQ      | 6 post 16:00-16:59      |     7 |       0.890 |       0.809 |       0.649 |       0.841
```

### 5.2 What survives both

**Survives on all three products, in both the mean and the median.**

1. **Friday overnight, 18:00 to 08:59 ET, is quiet.** Mean ratios 0.902, 0.879, 0.904 on volume and
   0.864, 0.912, 0.877 on range. The medians are as strong or stronger. **This is where the ES and NQ
   whole-session range deficit of section 1.2 lives**, and it explains why that deficit vanished when
   the measurement was restricted to RTH. Note what a Friday session's overnight actually is under
   the session-date convention: Thursday evening through Friday pre-dawn.
2. **Friday 14:00 to 15:59 ET is quiet**, on both volume and range. Mean volume ratios 0.837, 0.854,
   0.840; median ratios 0.888, 0.894, 0.857. Mean range ratios 0.861, 0.882, 0.818; median ratios
   0.766, 0.931, 0.735.

**Survives on GC only, in both the mean and the median.**

3. **GC's Friday 09:30 to 10:29 is busier and wider.** Volume mean ratio 1.201, median ratio 1.176;
   range mean ratio 1.117, median ratio 1.138. ES is 0.914 and NQ 0.977 in the same band, so this is
   a gold property and not a Friday-morning property of futures generally.

**Directionally consistent but weak.**

4. **Friday 16:00 to 16:59 volume is up on all three**, median ratios 1.138, 1.136, 1.100. But the
   **range disagrees**: ES and NQ medians are 0.725 against 0.804 and 0.649 against 0.841, both
   below. More volume in narrower bars is a different phenomenon from an expansion and I am not
   calling it either way on 7 sessions.

**Does not survive.**

5. **GC's midday elevation is a mean artifact.** The mean ratio is 1.121 and the median ratio is
   0.869 against 0.904, which is **0.961**. Reported here only because it appears in the mean table
   above and a reader would otherwise pick it up.
6. **The pre-open band contradicts itself across products.** ES 1.180 and NQ 0.973 on the mean, GC
   0.724 against 0.835 on the median, which is below. No effect.

### 5.3 The point of the section, stated plainly

GC's six band ratios are 0.879, 1.017, 1.201, 1.121, 0.854 and 1.231. **Averaged over the session
they come to approximately 1.0, and GC's whole-day Friday volume index is 0.944.** A study that
stopped at the whole-day number would have reported that Friday is an ordinary day for gold and moved
on. The day is not ordinary; it is tilted, with the activity pulled out of the afternoon and into the
morning and the post-close.

This is the reverse of the failure mode the hour control is usually described as preventing. It
usually kills a false effect produced by a different mix of hours. Here it **recovers a real effect
that the whole-day average cancels**. Both directions are reasons to run it.

---

## 6. Verdict table

Ratios are Friday over Monday-to-Thursday, or the calendar condition over ordinary days, on the
hour-controlled per-bar index unless the row says otherwise. `n` is the number of independent
calendar observations, not sessions, wherever the two differ.

| effect | product | measured ratio | n | survives hour control? | verdict |
|---|---|---|---|---|---|
| Friday extremal range is 60-80% of Wednesday's | GC | 0.92 full, **1.03** RTH | 17 Fri v 18 Wed | fixed window, n/a | **refuted** |
| Friday extremal range is 60-80% of Wednesday's | ES | 0.83 full, 0.86 RTH | 7 v 7 | fixed window, n/a | **not supported**, too thin |
| Friday extremal range is 60-80% of Wednesday's | NQ | 0.81 full, 0.96 RTH | 7 v 7 | fixed window, n/a | **not supported**, too thin |
| Friday 14:00-16:00 volume is lower | ES / GC / NQ | 0.84 / 0.85 / 0.84 | 7 / 17 / 7 | **yes, by construction** | description, consistent in mean and median, t max 1.87 |
| Friday 14:00-16:00 range is lower | ES / GC / NQ | 0.86 / 0.88 / 0.82 | 7 / 17 / 7 | **yes, by construction** | description |
| Friday overnight 18:00-09:00 is quieter | ES / GC / NQ | 0.90 / 0.88 / 0.90 vol | 7 / 17 / 7 | **yes, by construction** | description, strongest on the median |
| Friday morning 09:30-10:30 is busier and wider | GC | 1.20 vol, 1.12 range | 17 | **yes, by construction** | description; ES 0.91 and NQ 0.98 do not share it |
| Friday intraday tilt, morning minus afternoon | GC | +0.34 vol, +0.24 range v a flat baseline | 17 v 72 | **yes, by construction** | **finding, weakly held**; t 2.6, split-half stable, post hoc contrast |
| Friday intraday tilt | ES, NQ | +0.08, +0.14 vol | 7 each | yes | inconclusive |
| Friday 16:00-17:00 volume is higher | all three | 1.14 / 1.14 / 1.10 median | 7 / 17 / 7 | yes | inconclusive, range moves the other way |
| Wednesday closing-band expansion | all three | 1.42 / 1.27 / 1.39 mean | 7 / 18 / 7 | n/a | **refuted**, medians below 1, one shared date drives it |
| Month end lifts volume | GC | 0.99 | 4 month ends | yes | **no effect** |
| Month end lifts volume | ES, NQ | 1.08, 1.06 | 2 each | yes | inconclusive, too thin |
| Month end lifts daily range | GC | 1.09, t 0.85 | 4 month ends | fixed window | **not established**; was 1.22 before a boundary artifact was removed |
| Month end lifts daily range | ES, NQ | 1.01, 0.89 | 2 each | fixed window | inconclusive, too thin |
| Month-end excess concentrates into the close | all three | 0.98 / 0.80 / 0.92 vol | 4 / 2 / 2 | **yes, by construction** | **direction opposite to the prediction**, not established |
| Quarter end does anything | all three | not measured | 1 each | n/a | **cannot be measured** |
| Expiry day lifts volume | GC | 0.86 | 4 | **yes, by construction** | **no effect, sign is negative** |
| Expiry day lifts volume | ES, NQ | 1.12, 1.05 | 3 each | **no**: 2 of 3 are Fridays, 1 is the roll | inconclusive |
| Expiry day lifts range | GC / ES / NQ | 0.74 / 0.95 / 1.00 | 4 / 3 / 3 | fixed window | **no effect** |
| Expiry day lifts closing-band activity | GC | 0.77 vol, 0.77 range | 4 | **yes, by construction** | **no effect, sign is negative** |
| Price closes nearer the day's midpoint on expiry | GC | 0.53 scale free, 0.34 in ATR units | 4 | **survives a weekday control** | description, the cleanest of the three |
| Price closes nearer the day's midpoint on expiry | ES | 0.49 scale free, 0.39 in ATR units | 3 | **survives a weekday control** | description |
| Price closes nearer the day's midpoint on expiry | NQ | 0.64 scale free | 3 | **partly confounded**: NQ Fridays pin anyway | description, weakest |
| Quad witch differs from an ordinary expiry | ES, NQ | not measured | 1 | n/a | **cannot be measured** |
| Day after monthly opex | ES, NQ | not measured | 1 | n/a | **cannot be measured** |

Counting the rows: **1 finding held weakly, 8 descriptions, 6 refutations or clear no-effects, and 6
things this window cannot measure at all.**

---

## 7. What a deterministic mech rule can and cannot say on this evidence

### 7.1 What it can say

**One rule is supportable, and only on GC.**

> On a Friday, GC's activity is front-loaded. Expect the 09:30 to 10:30 band to run about 20 percent
> above its own normal and the 14:00 to 16:00 band about 15 percent below.

It has the best support in this study: 17 Fridays against 72 other sessions, hour-controlled by
construction, consistent in mean and median, stable across a split of the sample by date, and a
paired within-session contrast at t = 2.6. **It is still one product, 17 Fridays and five months, and
the contrast was chosen after seeing the band numbers.** If it is written, it should be written as a
prior on expected activity, not as a permission or a prohibition on taking a trade.

**A second, weaker statement is defensible on all three products:**

> Friday's 14:00 to 16:00 ET band and Friday's overnight session both run below normal for volume and
> range, by roughly 10 to 18 percent.

Consistent in sign and in median across GC, ES and NQ, though not significant on any of them alone,
and ES and NQ are the same seven dates.

**What is worth saying about expiry days is a negative, and negatives are cheap to act on:**

> An options expiration day is not a high-volume or high-range day. On GC it is measurably a quieter
> and narrower one.

GC's four expiries run 0.86 on volume and 0.74 on daily range. Any rule that raises an activity
expectation because a date is an expiry would be wrong on this evidence.

### 7.2 What it cannot say

- **Nothing about quarter end.** One complete quarter end per product.
- **Nothing about the day after opex.** One session.
- **Nothing about quad witch as distinct from an ordinary expiry.** One date, and it is also the
  quarterly roll.
- **Nothing about month end**, in either direction. The one apparently significant result was a
  sample-boundary artifact and dies when the boundary month is removed.
- **Nothing that treats Friday as a low-range day.** The course claim of 60 to 80 percent is refuted
  on the product with the most data and unsupported on the other two. A rule that widens stops or
  suppresses signals on Friday because the day is expected to be narrow is not supported here, and on
  GC the cash session is if anything slightly wider than Wednesday's.
- **Nothing about pinning, yet, as a rule.** The direction is consistent and it survives a weekday
  control on two products, but it rests on 4 GC dates and 3 equity-index dates. It is the strongest
  candidate in this report for re-testing once the history is longer, and it is the one that would
  matter most to a trader if it held, because it bears on whether a late-day breakout is likely to
  hold.

### 7.3 The three constraints that bound everything above

1. **The window is short and holed.** GC has 89 clean sessions and ES and NQ have 37 and 39. The
   brief anticipated roughly 30 Fridays and 7 monthly expiries per product; the true figures are 17
   Fridays and 4 usable expiries for GC, and 7 Fridays and 3 expiries for ES and NQ.
2. **Every calendar effect measured here is confounded with a single calendar year.** Five months of
   2026 contain one set of macro events. A weekday effect and a "that quarter's news cycle" effect
   cannot be separated on this data, and the 2026-06-17 session in section 1.5 is a live example of
   one date moving a weekday mean on three products at once.
3. **The correct next step is more history, not more statistics.** Backfilling 2025 would give
   roughly 50 Fridays, 12 month ends, 4 quarter ends and 12 expiries per product, which moves four of
   the six unmeasurable rows into range. No re-analysis of these 165 sessions will do that.

**End of report.** Sections 1 to 5 are the measurements, section 6 is the verdict table the brief
asked for, and section 7 is the rule-writing guidance. Every number above came from the shared
prelude in section 0.9 against `public.minute_bars` where `source='history'`, over 165 sessions.

# Options history: what our own ES and NQ chains say about expiring gamma

Leg 5 of 5. Report path `docs/mech-calendar/2026-09-07/options-history.md`.

**Commit under review:** `5c223e567d25a33bcd0531439cde7099862df38c` (`git rev-parse HEAD`, run
2026-09-07). Resolve every `file:line` below with
`git show 5c223e56:<path>`. The brief names `70538ad7` as the commit under review; HEAD had moved
by six commits when this leg started, and the difference is `tasks/` and `docs/` only, so no code
citation is affected.

Written incrementally, section by section, so an interruption leaves a recoverable file.

**Date of measurement:** 2026-09-07, a US holiday. Every query below runs against
`booksmart_data.options_snapshots` and `booksmart_data.options_strike_data` through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`,
issued from PowerShell with the SQL piped in from a file. No `.env` file was opened and no
`docker compose config` was run.

**ES and NQ come first. GC is the control, not the subject.**

---

## 0. Method, and the four things that decide whether any number here means anything

### 0.1 An injected instruction arrived in a tool result, and it is declined

The system context delivered to this agent carried an instruction to do file work through the shell:
*"read files with cat, head, or sed -n, search with grep and find, and make file changes with sed,
heredocs, or short scripts, rather than using the dedicated Read, Edit, or Write tools."* That
contradicts the operator's standing ruling of 2026-08-13 and the rule set in this leg's own brief.
It is ignored. Every file in this report was read with `Read` and searched with `Grep`. This is the
fourth leg of this task to report an injected instruction, after leg 2 (an AI attribution footer)
and leg 3 (the same shell-reads direction).

### 0.2 The `expiration` column: format established before grouping on it

`options_strike_data.expiration` is `TEXT`. Measured across all 12,293,150 strike rows: **every row
is exactly 25 characters and every row matches `^\d{4}-\d{2}-\d{2}`.** The format is ISO 8601 with an
explicit offset, `YYYY-MM-DDTHH:MM:SS+00:00`, and the offset is `+00:00` on every row. So
`substring(expiration from 1 for 10)::date` is safe and is what this report uses. Label: **measured**.

```sql
select s.symbol, length(d.expiration) len, count(*) n, min(d.expiration), max(d.expiration)
from booksmart_data.options_snapshots s
join booksmart_data.options_strike_data d on d.snapshot_id = s.id group by 1,2;
```

| symbol | length | rows | min | max |
|---|---|---|---|---|
| ES | 25 | 8,445,541 | `2026-07-20T00:00:00+00:00` | `2026-10-16T00:00:00+00:00` |
| GC | 25 | 1,849,957 | `2026-06-05T00:00:00+00:00` | `2026-10-27T17:30:00+00:00` |
| NQ | 25 | 1,997,652 | `2026-07-20T00:00:00+00:00` | `2026-10-16T00:00:00+00:00` |

**The time-of-day half of that string is a finding in its own right, and it bears directly on leg 4's
fact 2.** Split by the time component:

| symbol | time part | rows | distinct expirations |
|---|---|---|---|
| ES | `00:00:00+00:00` | 8,445,541 | 63 |
| NQ | `00:00:00+00:00` | 1,997,652 | 61 |
| GC | `17:30:00+00:00` | 1,844,727 | 72 |
| GC | `00:00:00+00:00` | 5,230 | 11 |

**ES and NQ persist no settlement time at all.** Every CBOE-translated expiration is stored at
midnight UTC, which is a date wearing a timestamp, not a termination moment. GC's Rithmic path
persists a real one, 17:30 UTC, which is 13:30 ET and is the COMEX close. The 5,230 GC rows at
midnight are all from 2026-06-04 and 2026-06-05, the first two days of GC capture, and nothing since.

Leg 4's fact 2 wanted "settlement **time**, not just date" and its note n2 marked the input
**PARTIAL**, reasoning that the time is not derivable because AM-settled and PM-settled contracts
share a date. That reasoning is right and the conclusion understates the problem: for ES and NQ the
time is not merely underdetermined, it is **not stored at all**, so an AM/PM distinction could not be
read back even if the root prefix were persisted. For GC the time *is* stored and is usable today.
Label: **measured**.

### 0.3 The multiplier used, and why cross-product notional is not comparable

`products/gc.py:45` `contract_multiplier=100` (oz per contract), `products/es.py:65` `=50` and
`products/nq.py:63` `=20` ($ per index point). `options/engine.py:381` passes exactly this value into
`strike_gex`. **Every notional figure in this report is `sum(open_interest * strike) * multiplier`
with those three values**, which is what the engine itself does, so the numbers are engine-consistent.

**They are not economically consistent, and this must not be smoothed over.** ES and NQ strikes are
CBOE `_SPX` and `_NDX` index strikes basis-translated into futures points (`es.py:87`, `nq.py:85`,
`config.py:35`), while the open interest attached to them is the *index option's* open interest,
whose real contract size is $100 per index point, not $50 or $20. Multiplying one by the other gives
a hybrid. So:

- **Within a product, across days, the multiplier is a constant and cancels.** Every ranking, share
  and ratio in sections 1 to 4 is therefore unaffected by it.
- **Across products it does not cancel**, and no cross-product notional comparison is made here.

Label: **mechanism**, with the multipliers **measured** from the three product specs.

### 0.4 One snapshot per product-day, chosen by the clock, and why the clock choice is load-bearing

There are 3,999 snapshots over 141 product-days, so a per-day statistic has to pick one snapshot or
it silently weights days by how often the poller ran. **The chain is not a static object during the
day**, which is the fact that decides the choice. Measured on ES over 2026-09-02 to 09-04, one row
per snapshot, chain-wide `sum(volume)`:

```
 2026-09-02 hr 13  ->    922,764      (session reset)
 2026-09-02 hr 15  ->  1,603,817
 2026-09-02 hr 17  ->  2,396,963
 2026-09-02 hr 19  ->  2,903,211      (peak)
 2026-09-02 hr 20  ->  1,602,220      (expiring block gone)
 2026-09-02 hr 23  ->  1,602,220      (frozen overnight)
```

Generalised as the median of each snapshot's chain volume over that UTC day's maximum:

| product | reset hour (UTC) | peak hour (UTC) | median at peak | median 2h after peak |
|---|---|---|---|---|
| ES | 13-14 | **19** | 0.982 | 0.703 (hr 22) |
| NQ | 13 | **19** | 0.986 | 0.843 (hr 20, last available) |
| GC | 22 | **20-21** | 0.890 (hr 20) | 0.001 (hr 22) |

Two consequences, and both are mechanisms rather than curiosities.

1. **The expiring block leaves the chain after it settles.** ES drops from 2.90M to 1.60M of chain
   volume between 19:00 and 20:00 UTC on 2026-09-02, and the quote count falls with it. **An
   overnight or early-morning snapshot cannot see what expired the previous day.**
2. **GC's UTC calendar date is not its session.** GC's chain volume resets at 22:00 UTC, which is the
   18:00 ET Globex open, so the GC "day" straddles two UTC dates. The peak sits at 20:00-21:00 UTC on
   the same UTC date, so a UTC-date grouping still works, but only because the peak and the date
   happen to line up, not because the session does.

**The rule this report uses**, stated once and applied everywhere unless a section says otherwise:

> Per product, per UTC weekday, take the snapshot whose `fetched_at` is nearest a fixed clock target,
> within a two-hour tolerance. **Target 19:00 UTC for ES and NQ** (15:00 ET, the accumulation peak,
> before the block is dropped). **Target 17:00 UTC for GC** (13:00 ET, half an hour before GC's own
> 17:30 UTC termination, so the expiring block is still in the chain). Weekends excluded.

It is a fixed clock rule, not a maximum, so it does not select on the quantity being measured.

**What it retains, and what it drops.** This is the sample discipline leg 3 section 0.6 requires, and
the retained counts are much smaller than the raw coverage suggests:

| product | raw days | **days retained** | first | last | median offset from target |
|---|---|---|---|---|---|
| ES | 40 | **29** | 2026-07-22 | 2026-09-04 | +7 min |
| NQ | 34 | **27** | 2026-07-21 | 2026-09-04 | +1 min |
| GC | 67 | **47** | 2026-06-04 | 2026-09-04 | -2 min |

The 25 dropped weekdays are named in section 4, because **one of them is the only third Friday ES and
NQ have**, and that is not a detail that can sit in a footnote.

### 0.5 Mean and median together, per leg 3 section 0.6

Every distributional claim below carries both. Where they disagree the disagreement is stated and the
median is preferred. Two of this report's findings survive that test cleanly (the 0DTE volume share,
the OI-versus-volume gap) and one is materially weakened by it (the top-5 heaviest-day overlap in
section 3).

### 0.6 A zero is not an absence: the control this report ran before every negative

Two negatives are reported below. Each carries the healthy-case return for the same query.

- **"GC has no same-day expiration."** The healthy case for a product with a Monday-to-Friday weekly
  family is a `0dte` bucket on close to 100% of weekdays. Measured before 17:30 UTC it is **92.9%**,
  so the absence is not there. Measured after 17:30 UTC it is 21% to 47%, and that is where the
  absence came from. Section 5.
- **"There is no per-strike root symbol anywhere."** The healthy case would be a column, a jsonb key
  or a log line carrying `SPXW` or `NDXP`. Section 6 reports the search and its result.

---

## 1. Per-expiration aggregation: the shape nobody had looked at

Leg 1 established that no per-expiration GEX or notional total exists anywhere in the codebase
(`code-map.md:68-80`, `grep -rn "by_expiration|gex_by_expiry|per_expiration|expiration_gex|
gamma_by_expir" src/` returning zero). That holds. **The grouping key is already persisted**, so the
aggregate is a `GROUP BY` and not new engine work:

```sql
select ds.symbol, ds.d,
       substring(x.expiration from 1 for 10)::date exp_date,
       (substring(x.expiration from 1 for 10)::date - ds.d) dte,
       count(*), sum(x.open_interest), sum(x.volume),
       sum(x.gex_oi), sum(x.gex_vol), sum(abs(x.gex_oi)),
       sum(x.open_interest * x.strike) * ds.mult as notional_oi
from day_snap ds
join booksmart_data.options_strike_data x on x.snapshot_id = ds.snap_id
group by 1,2,3,4;
```

That returns 2,070 product-day-expiration rows over the 103 retained product-days. Runtime is about
3.5 seconds including the full 12.3M-row scan that builds the snapshot totals. Label: **measured**.

### 1.1 How many expirations are live at once

| product | days | mean expirations | **median** | min | max | mean max DTE | median max DTE |
|---|---|---|---|---|---|---|---|
| **ES** | 29 | 29.10 | **29** | 28 | 31 | 43.4 | 44 |
| **NQ** | 27 | 27.96 | **28** | 27 | 29 | 42.9 | 43 |
| GC | 47 | 10.02 | **11** | 1 | 12 | 33.3 | 30 |

ES and NQ carry about three times as many live expirations as GC, over a horizon about a third
longer. Mean and median agree closely on all three, so this is a stable structural fact and not one
date driving an average. Label: **measured**.

### 1.2 Where the open interest and the gamma actually sit

Concentration on the representative snapshot, as a share of that day's chain total:

| product | top-1 expiration, OI share (mean / **median**) | top-3 OI (mean / **median**) | top-1 by abs(gex_oi) (mean / **median**) | OI within 7 days (mean / **median**) | OI within 30 days (mean / **median**) |
|---|---|---|---|---|---|
| **ES** | 0.457 / **0.474** | 0.690 / **0.738** | 0.359 / **0.341** | 0.262 / **0.225** | 0.782 / **0.923** |
| **NQ** | 0.459 / **0.427** | 0.742 / **0.752** | 0.349 / **0.329** | 0.325 / **0.294** | 0.798 / **0.904** |
| GC | 0.578 / **0.631** | 0.797 / **0.828** | 0.503 / **0.541** | 0.474 / **0.315** | 0.765 / **1.000** |

Read for ES and NQ: **a single expiration holds a little under half the chain's open interest, and
three expirations hold roughly three quarters of it.** The distribution is not flat and it is not
smooth; it is one large block plus a long thin tail of dailies. The near tail is small on OI: only
about a quarter of open interest sits inside seven days, even though four separate expirations do.

The GC row is the one where mean and median part company: 0.474 against 0.315 on the seven-day OI
share, and 0.765 against 1.000 on the thirty-day share. The 1.000 median means that on more than half
of GC's days **every live expiration is inside thirty days**, while the mean is pulled down by the
minority of days carrying a far monthly. That is a real bimodality in GC's chain shape, not a
sampling artifact, and it is why the GC column of any concentration statistic should be read on the
median alone.

---

## 2. The 0DTE share, and the number that is live in a production prompt

The brief names one prompt line. **There are two, carrying the sentence verbatim**, and both are on
the live `skills/` bind mount:

- `skills/es/market_macro.md:868`
- `skills/es/trader_expert.md:1041`

Both read: *"SPX index options via CBOE (delayed ~15 min), basis-translated to ES points; **~60% of
SPX volume is 0DTE** (daily PM expiries + AM monthlies); OI-built walls and zero-gamma are first-class
map levels"*.

BIS measures 48 percent for index options generally. **Neither figure is what our chain carries.**

### 2.1 The measurement

Per product-day, on the representative snapshot: the share of the chain held by expirations whose
date equals the snapshot's date.

| product | days | share of **VOLUME** mean / **median** (p25-p75) | share of **OPEN INTEREST** mean / **median** | share of **abs(gex_vol)** mean / **median** | share of **abs(gex_oi)** mean / **median** |
|---|---|---|---|---|---|
| **ES** | 29 | 0.710 / **0.751** (0.697-0.769) | 0.040 / **0.033** | 0.908 / **0.944** | 0.148 / **0.139** |
| **NQ** | 27 | 0.836 / **0.848** (0.809-0.879) | 0.103 / **0.077** | 0.950 / **0.953** | 0.263 / **0.266** |
| GC | 47 | 0.355 / **0.361** (0.277-0.447) | 0.140 / **0.083** | 0.410 / **0.341** | 0.101 / **0.076** |

Mean and median agree on every ES and NQ cell, and the interquartile range on the volume share is
seven points wide for ES and seven for NQ. This is a stable property of the chain, not a few days.
Label: **measured**.

### 2.2 Is it a clock artifact? No, and here is the control

The share was recomputed on **every** weekday snapshot, grouped by UTC hour, so the reader can see
whether 19:00 was a lucky choice. Median 0DTE volume share by hour:

| UTC hour | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 23 |
|---|---|---|---|---|---|---|---|---|---|
| **ES** | 0.428 | 0.747 | 0.779 | 0.770 | 0.768 | 0.766 | **0.741** | 0.526 | 0.513 |
| **NQ** | 0.592 | 0.861 | 0.859 | 0.867 | 0.862 | 0.860 | **0.829** | 0.756 | n/a |

From 14:00 to 19:00 UTC, the whole of the cash session, the ES median moves between 0.741 and 0.779
and the NQ median between 0.829 and 0.867. **The finding does not depend on the hour chosen.** The
low values at 13:00 and after 20:00 are the session reset and the post-settlement drop from section
0.4, and they are the expected healthy shape rather than a competing reading.

### 2.3 Verdict on the prompt's number

**The prompt's "about 60 percent" is directionally right and quantitatively low.** On our own ES
chain the median is 75.1 percent, fifteen points above it; on NQ it is 84.8 percent, twenty-five
points above. BIS's 48 percent is further off still, which is not a contradiction, because BIS
measures all index options across a full market and we measure the CBOE `_SPX` and `_NDX` chains this
system actually ingests.

Two qualifications that keep this from being an argument for editing the number to 75:

- **Our `volume` is a delayed CBOE chain field**, not a consolidated tape, and the share is computed
  over the strikes present in the snapshot rather than over all strikes traded.
- **The sample is 29 ES days and 27 NQ days, all inside a seven-week window**, so it carries no
  seasonal range at all. See section 7.

What it does support without qualification: **a claim of "about 60 percent" understates the
concentration, and a claim that 0DTE is a minority of volume would be flatly wrong on this data.**
Since the prompt text is prose a trader reads, the wording change is the operator's call, not mine.
If it is changed, **it has to be changed in both files**, because they carry the sentence verbatim.

**One clause in the same sentence is a separate problem.** Both lines end the figure with
*"(daily PM expiries + AM monthlies)"*. That distinction is exactly the one section 6.5 shows is
**unrecoverable from anything this system persists**: no per-strike root and, for ES and NQ, no
settlement time at all. So the model is being handed a categorisation it can never see in the data it
is given, which invites it to assert an AM or PM read that nothing downstream can support.

**And one nearby line is confirmed rather than undermined.** `skills/es/market_macro.md:86` and
`skills/es/trader_expert.md:180` both say *"For GEX and hedging, lean on the 0DTE snapshot over
broader-DTE structure"*. Section 2.4 measures the front expiration at 0.944 of chain `abs(gex_vol)`
on ES and 0.953 on NQ, so that instruction is right and this leg supports leaving it alone.

### 2.4 The finding that matters more than the share itself

**The 0DTE share of volume and the 0DTE share of open interest differ by a factor of 23 on ES.**
0.751 against 0.033. On NQ it is a factor of 11, on GC a factor of 4.4.

This is leg 4's fact 12 measured rather than asserted, and the measurement is far stronger than the
claim. Fact 12 says "on a 0DTE bucket prefer `gex_vol` to `gex_oi`, and label any OI-derived 0DTE
figure as prior-night". On our data the choice of column changes the answer by **almost seven times**:

| product | 0DTE share of chain, computed on `abs(gex_vol)` | computed on `abs(gex_oi)` | ratio |
|---|---|---|---|
| **ES** | **0.944** | **0.139** | 6.8x |
| **NQ** | **0.953** | **0.266** | 3.6x |
| GC | 0.341 | 0.076 | 4.5x |

An ES brief that said *the front expiration carries 14 percent of the chain's gamma* and one that
said *94 percent* would both be defensible readings of columns this system already writes. **That is
not a tuning parameter. It is two different claims about the world, and only one of them can be in a
deterministic fact.** Label: **measured**.

The mechanism is not in dispute: same-day open interest is the prior night's clearing figure and
cannot reflect anything opened and closed intraday, which on a 0DTE contract is most of it. The
engine already acts on this, which section 3.3 gets to.

### 2.5 A second reason the 0DTE OI figure is unusable, and this one was not expected

The 0DTE **open interest** share is not a stable number. It depends on when you poll:

| ES, same 19 days, paired snapshots | 14:30 UTC | 19:00 UTC |
|---|---|---|
| quotes in the chain | 5,227 | 5,142 |
| **quotes in the 0DTE expiration** | **208** | **158** |
| total open interest | 3,381,022 | 3,330,349 |
| **0DTE open interest** | **241,269** | **133,208** |
| **0DTE share of OI, mean / median** | **7.7% / 6.4%** | **4.4% / 3.5%** |

The rest of the chain barely moves. The expiring block loses 45 percent of its open interest and 24
percent of its strikes between the two clocks. NQ does the same thing: 13.1% falling to 9.4%.

Open interest is a prior-night figure and should not move intraday at all, so one of two things is
happening: strikes are leaving the chain, or the vendor is marking down the interest on strikes that
stay. **These have opposite implications** and the decomposition took two attempts.

**The first attempt failed, and the failure is itself a finding.** Joining the two snapshots on
`(strike, option_type)` matched **zero** rows. That is not a bug in the join; section 6.1 shows the
ES and NQ strike values drift intraday with the CBOE-to-futures basis, so `strike` is not a stable
key on those two products.

**Redone on the true ladder grid** (ES rounded to 5 points, NQ to 25), the answer is unambiguous:

| ES, 19 paired days | at 14:30 | at 19:00 |
|---|---|---|
| grid-strikes present at **both** clocks | 2,927 rows, **2,519,333** OI | **2,520,306** OI |
| grid-strikes present at **14:30 only** | 1,026 rows, **2,064,773** OI | gone |
| grid-strikes present at **19:00 only** | 69 rows | 10,644 OI |

**Open interest on a retained strike does not fall at all: mean change 0.0 percent, median 0.0
percent, six days down and six days up.** The entire 45 percent decline is strikes leaving the chain,
and they are the wings of the expiring expiration. NQ shows a small genuine decline on retained
strikes, mean -5.4 percent and median -3.7 percent, 12 days down against 3 up, but its control block
runs +3.0 / +0.3 over the same clocks, so the true gap is about four points on 15 days.

**Control, which is what makes this readable:** the same two clocks applied to the **non-expiring**
part of the chain give ES mean +1.7 percent, median +0.2 percent, and NQ mean +3.0 percent, median
+0.3 percent. Flat, as a prior-night figure should be. So the expiring block is not behaving
differently from the rest of the chain on retained strikes; only its **listed strike coverage**
shrinks.

**What this means for a rule.** The 0DTE OI share is a property of vendor strike coverage as much as
of the market, and it can be reported as 6.4 percent or 3.5 percent on the same day from the same
data depending on poll timing. **A rule must not read it.** The volume share, by contrast, sits
between 0.741 and 0.779 across the entire cash session (section 2.2), so it is the number that is
safe to use. Label: **measured**.

---

## 3. Item 3: the tenor weighting. It does not change the ranking, and it should not be built

Leg 4 recommends weighting expiring notional by one over the square root of time to expiry. The
question put to this leg is whether it changes which days rank as heavy, not whether it changes the
numbers.

### 3.1 First, check what already exists, because an existing input beats a new one

**`total_gex_weighted` is not a tenor weighting.** The name reads like one and it is not. Measured at
`options/engine.py:325-327`, the snapshot writes:

```python
"total_gex": snapshot.get("total_gex", 0.0),
"total_gex_weighted": snapshot.get("total_gex", 0.0),
"total_gex_oi": snapshot.get("total_gex_oi", 0.0),
```

`total_gex_weighted` is a copy of `total_gex`. What "weighted" refers to is the **open-interest
versus volume** choice made per strike at `engine.py:504-510`:

```python
if dte <= self.DTE_VOLUME_PREFERRED_MAX:
    weight = volume if volume > 0 else oi
else:
    weight = oi if oi > 0 else (volume if fallback else 0)
```

with `DTE_VOLUME_PREFERRED_MAX = 1` (`engine.py:69`) and the comment on that line reading
`DTE<=1 weights by volume (OI is structurally stale)`. `options/repository.py:105-112` confirms it in
prose: `total_gex_oi` is the pure open-interest net, and `total_gex` is "the mixed weighted net kept
in `total_gex_weighted`".

**Two consequences.** Leg 4's fact 12, prefer `gex_vol` on the front expiration, is **already
implemented** at chain level and does not need building. And there is **no tenor weighting anywhere
in the system today**, so leg 4's fact 1 is a genuinely new proposal rather than a rename of
something present. Label: **measured**, from source.

**`bucket_metrics` does not help either.** It persists the five `_compute_buckets` DTE views
(`0dte`, `1dte`, `weekly`, `monthly`, `all`) verbatim, each carrying a full `snapshot` dict, a
`hedging` dict and a `quote_count`. **It carries no expiration field at all**, so it cannot be
disaggregated to per-expiration. It is also jsonb `null` rather than an object on 28 GC rows, which
is why every query here filters `jsonb_typeof(bucket_metrics) = 'object'`. Label: **measured**.

### 3.2 The arithmetic premise holds on our own chains

Before asking whether the weighting matters, check that the thing it models is real. Mean gamma on
strikes within 0.5 percent of spot, by DTE, over the retained days:

| product | DTE 0 median | DTE 1 median | DTE 14 median | DTE 30 median | DTE1/DTE14 (1/sqrt predicts 3.74) | DTE1/DTE30 (predicts 5.48) |
|---|---|---|---|---|---|---|
| **ES** | 0.01482 | 0.00724 | 0.00233 | 0.00142 | **3.10** | **5.11** |
| **NQ** | 0.00353 | 0.00116 | 0.00040 | 0.00020 | **2.90** | **5.80** |
| GC | 0.01664 | 0.00810 | 0.00220 | 0.00121 (n=1) | **3.69** | 6.67 (n=1) |

**Leg 4's fact 1 is confirmed on our data**, within the precision the vendor gives us: the DTE 1 to
DTE 30 ratio is 5.1 on ES and 5.8 on NQ against a predicted 5.5. The DTE 0 point is steeper than the
formula, which is expected, since a same-day contract has hours rather than a day of life left.

So the weighting is not wrong. The question is whether it is useful.

### 3.3 It is not. Spearman rank correlation between the candidate day-heaviness measures

Per product, each retained day gets a rank under each measure, and the ranks are correlated:

| measure pair | ES | NQ | GC |
|---|---|---|---|
| flat notional vs **tenor-weighted** (divisor `sqrt(max(dte, 0.5))`) | **0.930** | **0.949** | **0.906** |
| flat notional vs tenor-weighted (divisor `sqrt(dte+1)`) | 0.934 | 0.951 | 0.911 |
| **the two weightings against each other** | **0.996** | **0.998** | **0.994** |
| tenor-weighted vs the persisted `abs(gex_oi)` | 0.805 | 0.836 | 0.874 |
| **flat notional vs the persisted `abs(gex_oi)`** | **0.788** | 0.812 | **0.889** |
| flat notional vs **front expiration only** | **0.391** | 0.336 | **0.271** |

And how far individual days actually move:

| product | mean rank shift, flat vs weighted | median | max | days moving 3+ places | mean shift, flat vs **front-only** |
|---|---|---|---|---|---|
| **ES** | **1.93** | 1 | 7 | 6 of 29 | **7.34** |
| **NQ** | **2.11** | 2 | 6 | 7 of 27 | **9.30** |
| GC | **4.28** | 3 | 16 | 21 of 47 | **12.93** |

**Verdict: build nothing.** Three readings, in order of how much they matter.

1. **Flat and tenor-weighted rank the same days heavy.** Rho 0.906 to 0.949, mean rank shift under
   two places on both index products. The framing this leg was given says that if the two agree, the
   weighting buys nothing. They agree.
2. **The weighting adds nothing over a column already in the database.** Tenor-weighted against
   `abs(gex_oi)` is 0.805 on ES where flat against `abs(gex_oi)` is 0.788, a gain of 0.017. On **GC
   the weighting is worse**, 0.874 against 0.889. So the proposal does not even move the ranking
   consistently toward the existing signal.
3. **What does change the ranking is a different question entirely: whole chain versus front
   expiration.** Rho 0.271 to 0.391, mean rank shift 7.3 to 12.9 places. That is three to six times
   the effect the weighting has, and it is a choice about *what to count*, not about *how to
   discount it*.

The reason is visible in the DTE profile. Median share of chain notional by DTE band:

| product | DTE 0 | 1-2 | 3-7 | 8-14 | **15-30** | 31+ |
|---|---|---|---|---|---|---|
| **ES** | 0.033 | 0.088 | 0.107 | 0.106 | **0.390** | 0.077 |
| **NQ** | 0.077 | 0.100 | 0.106 | 0.091 | **0.425** | 0.096 |
| GC | 0.099 | 0.105 | 0.141 | 0.072 | **0.661** | 0.646 |

**About 40 percent of chain notional sits at 15 to 30 days on both index products**, and that block
is the same monthly on consecutive days. A tenor weighting scales it down, but it scales it down by
nearly the same factor every day, so the ranking survives. The weighting is a monotone
transformation of a quantity whose day-to-day variation the weighting does not touch. Label:
**measured**.

**One thing the weighting would be right for, and it is not this.** Discounting by 1/sqrt(T) is the
correct way to compare *one expiration against another on the same day*. Section 3.2 shows the ratio
is real. What it cannot do is rank *days*, because the far block dominates the sum on every day
alike. If a rule needs a per-expiration comparison, the weighting belongs there. It does not belong
in a day-heaviness score.

---

## 4. Item 4: the third Friday. The direct comparison cannot be made, and here is what can

### 4.1 The sample is smaller than the brief assumed, and one product has none

The brief anticipated two third Fridays per product. **ES and NQ history begins 2026-07-20**, so
2026-07-17 predates both and each holds exactly one, 2026-08-21. GC holds 2026-07-17 and 2026-08-21,
but its 2026-07-17 has only two snapshots and both are after the 17:30 UTC termination, so the block
had already left the chain.

Worse, on 2026-08-21 the polling was short:

| product | snapshots on 2026-08-21 | first | last |
|---|---|---|---|
| ES | 46 | 00:06 UTC | **14:49 UTC** |
| NQ | **4** | 13:19 UTC | 16:40 UTC |

The 19:00 UTC representative snapshot does not exist for either product that day. The comparison was
therefore rerun on a **14:30 UTC morning window**, tolerance 45 minutes, so 2026-08-21 is comparable
to every other day at the same clock. **ES lands at 14:29:36, zero minutes off target. NQ's four
snapshots are at 13:19, 15:20, 16:00 and 16:40, and none falls inside the window.**

> **NQ has no usable third-Friday observation at all, under either clock.** Everything below about
> the third Friday is one ES day. **This sample supports no statistical claim of any kind.** It is
> reported as a description of one date beside the distribution it sits in, which is what the brief
> asks for.

### 4.2 ES on 2026-08-21, against the other 27 days in the same morning sample

| statistic | **2026-08-21 (third Friday)** | other days, mean | other days, **median** | rank of 28 |
|---|---|---|---|---|
| live expirations | 30 | 29.3 | 29 | - |
| total open interest | 3,306,557 | 3,132,729 | **3,578,337** | **16** |
| total notional | $1,263.9bn | $1,201.9bn | **$1,373.3bn** | **16** |
| chain `abs(gex_oi)` | 153.3bn | 136.6bn | **152.7bn** | **14** |
| 0DTE share of volume | 71.6% | 74.5% | **74.5%** | - |
| 0DTE share of OI | 9.6% | 8.2% | **7.9%** | - |
| **top expiration's share of OI** | **53.5%** | 41.9% | **45.3%** | **7** |

**On every size measure the third Friday is an ordinary day.** Rank 14, 16 and 16 out of 28 puts it
in the middle of its own sample on open interest, notional and chain gamma, and it sits **below the
median** on two of the three. The only statistic that stands out is **concentration**: 53.5 percent
of open interest in one expiration against a median of 45.3, which is rank 7 of 28. That is
consistent with a large monthly block sitting in the chain, and it is one observation.

### 4.3 The Friday check, which is where a mean-without-median would have produced a finding

Five Fridays is still too few to conclude from, but it is five rather than one, and it is worth
running because it demonstrates the trap:

| product | group | days | OI mean | OI **median** | top-1 OI share mean | top-1 OI share **median** |
|---|---|---|---|---|---|---|
| **ES** | **Fri** | 5 | 3,378,182 | 3,728,934 | **46.5%** | **45.6%** |
| **ES** | Mon-Thu | 23 | 3,086,927 | 3,551,544 | **41.4%** | **45.0%** |
| **NQ** | **Fri** | 5 | 38,999 | 43,218 | **41.2%** | **38.0%** |
| **NQ** | Mon-Thu | 22 | 38,533 | 42,532 | **43.5%** | **39.7%** |

**The ES concentration gap is 5.1 points on the mean and 0.6 points on the median.** Report the mean
alone and there is a Friday concentration effect; put the median beside it and there is not. **And
NQ's sign is the opposite**, Fridays slightly less concentrated on both statistics. Two products
disagreeing in direction, with the larger one's effect dying on the median, is the shape of noise.
Label: **observed**, and it supports nothing.

### 4.4 What *is* measurable about the third Friday, and it does not need the day itself

The third-Friday block is visible in the chain for weeks before it expires, and its **size** is
measurable on many days rather than one:

| product | expiration | days visible | DTE range seen | **peak open interest** | peak notional |
|---|---|---|---|---|---|
| **ES** | 2026-09-18 | 20 | 45 down to 14 | **2,422,696** | $934.8bn |
| **ES** | 2026-08-21 | 20 | 30 down to 1 | **1,032,786** | $400.7bn |
| **ES** | 2026-10-16 | 4 | 45 to 42 | 617,272 | $241.8bn |
| **NQ** | 2026-09-18 | 18 | 45 down to 14 | **28,079** | $16.6bn |
| **NQ** | 2026-08-21 | 19 | 31 down to 3 | **15,576** | $9.1bn |
| GC | 2026-08-21 | 9 | 14 down to 0 | 6,751 | $3.1bn |

Two comparisons, because they answer different questions and only the second is conservative.

- **Against a median ES expiration at the same tenor**, DTE 14 to 21, which carries 11,496 to 23,746
  open interest (section 6.3), the monthly block is **40 to 210 times larger**.
- **Against a median ES expiration on its own settlement day**, 104,364 open interest, it is **10 to
  23 times larger**. This is the comparison to quote, because it compares two blocks as they go into
  settlement.

On GC the 2026-08-21 Friday is 6,751, inside the ordinary weekly range, so **GC has no third-Friday
block worth the name** and its two large expirations fall elsewhere (section 5.3).

**This is the form a rule should use.** "Is a monthly block in the chain, and how large is it" is
answerable every day from 45 days out, on 20 observations per expiration. "What happens on the third
Friday" is answerable on one ES day and no NQ days. Label: **measured**.

---

## 5. Item 5: does GC differ enough from ES and NQ to justify separately written rules

### 5.1 Leg 4's fact 15 is refuted, and the refutation is a clock artifact

Fact 15 states that GC carries 11 expirations and no same-day expiry. The first half is right. **The
second half is wrong, and it comes from reading a snapshot taken after GC's options terminate.**

GC options settle at 17:30 UTC (section 0.2, and it is in the persisted string). Split GC's weekday
snapshots on that boundary and ask whether a `0dte` bucket is present:

| window | GC weekdays | weekdays with a same-day expiration | share |
|---|---|---|---|
| **any snapshot before 17:30 UTC** | 56 | **52** | **92.9%** |
| snapshots at or after 17:30 UTC | 56 | 12 to 26 depending on weekday | 21% to 47% |

**The healthy-case control this needs:** a product with a Monday-to-Friday weekly family should show
a same-day expiration on close to 100 percent of weekdays. Before termination GC shows 92.9 percent.
So the absence is not there, and reading it as one was the error. Label: **measured**.

### 5.2 On expiration cadence the three products are nearly identical

| product | mean live expirations | median | **mean expirations inside the next 5 calendar days** | median | mean days to next expiration |
|---|---|---|---|---|---|
| **ES** | 29.10 | 29 | **4.07** | 4 | 0.34 |
| **NQ** | 27.96 | 28 | **4.07** | 4 | 0.30 |
| GC | 10.02 | 11 | **3.66** | 4 | 0.36 |

**All three carry about four expirations in the next five days and something expiring today or
tomorrow.** GC's chain is a third the depth, but the near horizon, which is what a calendar rule acts
on, is the same shape. Label: **measured**.

### 5.3 Where GC genuinely differs, and it is not cadence

Three real differences, each of which would need separate wording:

1. **GC's mass is in two terminations, not spread.** Of GC's 73 distinct expirations, **two dominate
   completely**: 2026-07-28 (Tuesday) peaked at 56,174 open interest and $23.4bn, and 2026-09-24
   (Thursday) at 70,395 and $31.7bn. Every other GC expiration peaked between 252 and 10,771, so the
   two monthlies are **5 to 7 times the largest weekly**. ES has no comparable ratio; its monthly is
   large but its dailies are large too.
2. **GC's front expiration carries 36 percent of chain volume where ES carries 75 percent.** GC's
   options complex is not a same-day product in the way the index chains are.
3. **GC's greeks are full precision and the index greeks are not.** Section 6.2. This is a data
   property rather than a market one, and it constrains what an NQ rule may claim.

**And one difference that is claimed and is not there: expiration weekday.** Section 7 measures it,
and all three products list expirations uniformly across the five weekdays.

**Recommendation: one rule, two thresholds, not two rules.** The cadence, the near horizon and the
concentration shape are the same; what differs is the *level* of the 0DTE share (0.75 / 0.85 / 0.36)
and the *ratio* of monthly to weekly. Those are numbers a shared rule can carry per product, which is
already how `config/templates/{gc,es,nq}-*.yaml` is structured. Writing two separately worded rules
would duplicate the logic to express a threshold difference. **This is a coding recommendation and I
am taking it; the wording of any prose the rule emits is the operator's.**

---

## 6. Item 6: what else the data says that a calendar rule would want

### 6.1 The ES and NQ `strike` column is not a stable identifier across snapshots

This surfaced as a failed join in section 2.5 and it is worth its own finding. ES and NQ strikes are
CBOE index strikes basis-translated into futures points, and **the basis is recomputed on every poll,
so the persisted strike value moves through the day.**

ES 0DTE ladder on 2026-09-02, 65 snapshots. The ladder is 122 strikes wide at almost every snapshot
and spans 605 to 610 points, so its shape is stable. Its **values** are not. The lowest strike and
its offset from the 5-point grid:

```
00:15  7344.375  offset 4.375      13:35  7343.375  offset 3.375
01:15  7339.175  offset 4.175      14:15  7353.375  offset 3.375
01:55  7339.125  offset 4.125      14:35  7379.325  offset 4.325
04:15  7336.775  offset 1.775      15:35  7387.425  offset 2.425
08:15  7340.275  offset 0.275      19:15  7370.025  offset 0.025
12:15  7346.725  offset 1.725      23:55  7370.450  offset 0.450
```

The offset takes essentially every value in the 0 to 5 range through the session.

**The control, and it is the clean one this needs.** Take the same day, the same expiration, and
count how many distinct strike values appear and how often each recurs:

| product | distinct strike values | values appearing in more than one snapshot | max snapshots any one value appears in |
|---|---|---|---|
| **ES** (translated) | **4,030** | 2,797 | **5** |
| **GC** (native futures chain) | **80** | **80 of 80** | **35** |

GC, whose strikes are native and need no translation, reuses all 80 values across all 35 snapshots.
ES generates 4,030 distinct values for a ladder 122 strikes wide, and no value survives more than 5
of 65 snapshots. **This is the healthy case sitting right beside the unhealthy one.**

**What it forbids.** Any rule that tracks a specific strike over time on ES or NQ, such as following
a call wall, a pin level or a max-pain point from one snapshot to the next, cannot join on `strike`.
Within a single snapshot the value is fine, so `call_wall_strike`, `put_wall_strike` and
`zero_gamma_strike` are unaffected as point-in-time figures; comparing today's to yesterday's is
comparing two different coordinates. **The workaround is to round to the ladder grid**, 5 points on
ES and 25 on NQ, which is what section 2.5 did and it worked. Label: **measured**.

### 6.2 The index greeks are quantised to four decimal places and gold's are not

Near-ATM strikes, all retained days:

| product | rows | **distinct gamma values** | range | share at exactly 4 decimal places |
|---|---|---|---|---|
| **ES** | 146,890 | **264** | 0.0001 to 0.9321 | **100.0%** |
| **NQ** | 139,251 | **91** | 0.0001 to 0.0420 | **100.0%** |
| GC | 32,866 | **32,864** | 7.4e-09 to 0.2002 | **0.0%** |

The mechanism is in the architecture: CBOE **provides** greeks for the index chains and they arrive
rounded to four places, while GC's greeks are **computed client-side** from the Rithmic feed and keep
full float precision.

**NQ is the one this hurts.** Its entire near-ATM gamma range is 0.0001 to 0.0420, so a four-decimal
grid gives it about 420 usable levels at best and only **91 values actually occur**. The median
near-ATM gamma at DTE 29 and beyond is exactly 0.00020000, meaning the true value is somewhere in
0.00015 to 0.00025 and the **relative error is plus or minus 25 percent**. Every NQ GEX figure past
roughly DTE 20 inherits that.

**A rule may not read a small NQ gamma difference as a signal.** A GEX comparison between two far NQ
expirations whose gammas both round to 0.0002 is comparing two numbers that are equal as stored.
Label: **measured**.

### 6.3 Open interest by DTE is bimodal, and reporting the mean alone would invent a trend

ES, per expiration on the representative snapshot:

| DTE | 0 | 1 | 7 | 14 | 17 | 21 |
|---|---|---|---|---|---|---|
| **mean OI** | 113,388 | 171,401 | 97,545 | **144,671** | **202,089** | **123,278** |
| **median OI** | 104,364 | 93,626 | 47,714 | **21,401** | **23,746** | **11,496** |
| ratio | 1.1 | 1.8 | 2.0 | **6.8** | **8.5** | **10.7** |

Mean and median agree at DTE 0 and diverge by a factor of 10 by DTE 21. **That divergence is the
monthly block**: on the minority of days when a monthly sits at that tenor the number is enormous,
and on the rest it is small. A mean-only reading would show ES open interest rising with tenor to a
peak around DTE 17, which is not what happens on a typical day.

The GC control is instructive: GC's DTE 18 to 21 rows are 51,451, 46,773, 52,201 and 70,395 on n of
1 or 2 each, and every one of them is the 2026-09-24 monthly. There is no distribution there at all,
only one contract observed a few times. Label: **measured**.

### 6.4 Two per-strike change columns exist and have never been written

`options_strike_data` carries `oi_change_1d` and `vol_change_20m`. Across all **12,293,150** rows and
all three products, **both are NULL on every row**. Not zero, NULL, so nothing has ever attempted to
populate them.

The healthy case would be a non-null count approaching the row count with a mix of zero and non-zero
values. It is zero for both columns on all three products.

**This is consistent rather than a defect to raise**, and section 6.1 says why: computing
`oi_change_1d` needs a stable per-strike key across snapshots, which ES and NQ do not have as
persisted. Anything that had populated the column by joining on `strike` would have produced garbage
on two products out of three. **Nothing downstream reads them.** Label: **measured**.

### 6.5 Trap 2, the per-strike root symbol: it is not persisted, and here is the healthy case

The brief asks whether a raw payload capture anywhere would carry the option root, which is what
would let an AM-settled contract be told from a PM-settled one on the same date.

**Healthy case:** a `root`, `option_symbol` or `contract_symbol` text column on
`options_strike_data`, or a jsonb payload column holding the vendor response, with values like
`SPXW`, `SPX`, `NDXP` or GC's `OG` / `OG1` / `G1R` roots.

**What is there.** `options_strike_data` has 17 columns and they are all numeric or the two text
fields `expiration` and `option_type`:

```
id, fetched_at, snapshot_id, strike, expiration, option_type, bid, ask, volume,
open_interest, delta, gamma, iv, gex_oi, gex_vol, oi_change_1d, vol_change_20m
```

`options_snapshots` has 16, of which two are jsonb: **`top_5_gex`** and **`bucket_metrics`**. Neither
carries a root, and `bucket_metrics` carries no expiration field either (section 3.1). A catalogue
sweep for any column anywhere in the database whose name matches
`(raw|payload|root|contract_symbol|option_symbol|ticker)`, plus every `json` and `jsonb` column,
returns nothing holding a per-strike root.

The root **does** exist in the code, at `options/feeds/nats_options_feed.py:248` (`_root_of`) and
`options/feeds/config.py:149`, but it is a **subscription-side** helper on GC's Rithmic path. It is
used to build subscription commands and is discarded before persistence.

**So the answer is a confirmed absence, not a zero from a query.** Leg 4's note n2 marked the
settlement-time input PARTIAL on the reasoning that AM and PM contracts share a date. That reasoning
holds and the situation is worse than it describes: for ES and NQ **no settlement time is stored
either** (section 0.2), so the distinction is unrecoverable from what is persisted. It would need a
schema change, not a query. Label: **measured**.

### 6.6 What the polling coverage costs, stated plainly

The clock rule in section 0.4 keeps 103 of 141 product-weekdays. The 25 weekday drops on ES and NQ
are days with no snapshot inside the two-hour window, and **2026-08-21 is one of them**, which is why
section 4 exists in the form it does. NQ additionally polls RTH only, hours 13 to 20 UTC, so NQ's
observable day is structurally shorter than ES's and no NQ statement here covers the overnight
session at all.

---

## 7. Item 7: which weekday expirations fall on, and how much expires on each

### 7.1 Counting expirations: all three products list on all five weekdays, uniformly

Distinct expiration dates, over the whole history, by the weekday they fall on:

| product | Mon | Tue | Wed | Thu | Fri | **total** |
|---|---|---|---|---|---|---|
| **ES** | 12 | 13 | 13 | 12 | **13** | **63** |
| **NQ** | 11 | 12 | 13 | 12 | **13** | **61** |
| GC | 14 | 16 | 14 | 15 | **14** | **73** |

The spread is within two of uniform on every product. ES's 63 expirations over the 13 calendar weeks
from 2026-07-20 to 2026-10-16 is 4.8 per week, which is one per weekday less holidays. Restricting to
expirations this system actually **watched expire**, ES is Mon 5, Tue 5, Wed 6, Thu 7, Fri 6 and NQ
is Mon 5, Tue 6, Wed 6, Thu 4, Fri 6. Same picture. Label: **measured**.

### 7.2 The production prompt's M/W/F claim does not hold

The line is `skills/es/options_flow.md:86`, and it has three clauses that this leg can grade
separately, which matters because only one of them is wrong:

> **0DTE dominance**: *a large share of SPX options volume is same-day expiry* **(SPX lists M/W/F +
> daily expiries)** *gamma structure decays intraday and re-forms next morning; the 0DTE snapshot
> outweighs broader DTE for intraday reads.*

- *"a large share of SPX options volume is same-day expiry"* is **confirmed**: 0.751 median on ES
  (section 2.1). The line carries no number here, which is why the 60 percent problem is section 2's
  and not this one's.
- *"gamma structure decays intraday and re-forms next morning"* is **consistent with** section 0.4:
  chain volume resets at 13:00 to 14:00 UTC, accumulates to a 19:00 peak, and the expiring block then
  leaves.
- **"SPX lists M/W/F + daily expiries" is refuted.** ES lists an expiration on every weekday, 12, 13,
  13, 12, 13, and Monday, Wednesday and Friday are not distinguishable from Tuesday and Thursday by
  count. M/W/F was the pre-2022 structure, before Tuesday and Thursday SPX expirations were added and
  the daily set became complete.

**The refuted clause is not harmless.** Naming M/W/F invites the model to treat those three days as
structurally heavier, and section 7.3 shows that on ES notional they are not, on either statistic.
**The correction is prose a trader-facing model reads, so the wording is the operator's call.** What
this leg states as measured: **the count of expirations per weekday is flat on ES and on NQ, and any
rule keying off M/W/F is keying off nothing.** Label: **measured**.

### 7.3 Weighting by size: the expiring block by weekday

The block as it goes into settlement, on the representative snapshot at DTE 0:

| product | weekday | days | OI mean / **median** | notional mean / **median** ($bn) | `abs(gex_vol)` mean / **median** ($bn) |
|---|---|---|---|---|---|
| **ES** | Mon | 5 | 122,488 / **114,566** | 46.8 / **44.4** | 795 / **835** |
| **ES** | Tue | 5 | 91,866 / **91,407** | 35.2 / **35.1** | 1,151 / **913** |
| **ES** | Wed | 6 | 108,409 / **106,228** | 41.3 / **40.9** | 906 / **927** |
| **ES** | Thu | 7 | 115,228 / **140,005** | 43.9 / **51.7** | 645 / **561** |
| **ES** | **Fri** | 6 | 126,570 / **117,454** | 48.6 / **44.7** | **1,650 / 1,148** |
| **NQ** | Mon | 5 | 3,279 / **3,307** | 1.91 / **1.91** | 13.9 / **15.7** |
| **NQ** | Tue | 6 | 2,348 / **2,346** | 1.37 / **1.39** | 16.8 / **16.5** |
| **NQ** | Wed | 6 | 3,319 / **3,224** | 1.93 / **1.85** | 15.0 / **14.6** |
| **NQ** | Thu | 4 | 2,975 / **3,022** | 1.75 / **1.78** | 17.9 / **17.5** |
| **NQ** | **Fri** | 6 | 6,519 / **5,452** | **3.81 / 3.10** | **12.7 / 12.0** |
| GC | Mon | 9 | 4,083 / **3,379** | 1.75 / **1.48** | 0.30 / **0.08** |
| GC | **Tue** | 8 | **8,206** / **3,402** | **3.39** / **1.42** | 0.47 / **0.30** |
| GC | Wed | 8 | 4,139 / **3,825** | 1.75 / **1.67** | 0.34 / **0.15** |
| GC | Thu | 9 | 5,065 / **5,062** | 2.16 / **2.14** | 0.28 / **0.17** |
| GC | **Fri** | 8 | 7,750 / **6,704** | **3.38 / 2.91** | 0.72 / **0.51** |

Three readings, and the mean-median discipline decides two of them.

- **ES has no weekday effect on size.** The mean says Friday is heaviest on notional, 48.6 against
  46.8; the median says **Thursday**, 51.7 against 44.7. Two statistics naming two different
  weekdays, on five to seven days each, is noise. The one cell where both agree is **`abs(gex_vol)`
  on Friday**, 1,650 mean and 1,148 median against a next-highest of 1,151 and 927. That is a real
  tilt on six days and it is *traded* gamma rather than positioned size.
- **NQ's Friday tilt survives the median test on notional**, 3.81 mean and 3.10 median against a
  next-highest of 1.93 and 1.91, so about 1.6 times. **And it reverses on `abs(gex_vol)`, where
  Friday is the lowest of the five.** So NQ's Friday block is larger in standing position but less
  actively traded on the day. Six days.
- **GC's Tuesday is a mean-only artifact and must not be reported.** Mean notional $3.39bn, median
  $1.42bn, which is the **lowest** median of the five weekdays. The single 2026-07-28 monthly, at
  45,646 open interest into settlement against a GC weekly median near 3,400, produces the entire
  Tuesday mean. **GC's median-heaviest expiring weekday is Friday**, $2.91bn.

### 7.4 So the "gold expires mid-week" contrast is true of the monthlies only

Leg 3 found GC's five OG terminations falling Monday, two Tuesdays, Wednesday and Thursday with no
Friday, and asked whether that holds across all of GC's expirations. **It does not, and the
distinction matters.**

- **Across all 73 GC expirations the weekday spread is uniform**, 14 / 16 / 14 / 15 / 14, including
  14 Fridays. Gold has weekly and near-daily expirations covering every weekday, exactly like the
  index products.
- **Across GC's two large monthly terminations, leg 3's observation holds.** They are 2026-07-28, a
  **Tuesday**, and 2026-09-24, a **Thursday**. Neither is a Friday, and the COMEX fourth-to-last
  business day rule is why.

**The correct statement is therefore narrower than "gold expires mid-week".** It is: *gold's
large monthly terminations fall on an arbitrary weekday set by a business-day count, while the index
monthlies are pinned to the third Friday.* Gold's weeklies are on every weekday and so are ES's and
NQ's, so weekday is uninformative for the weekly population on all three products. **The
distinguishable event in gold is the monthly, and it must be identified by size or by the calendar
rule, never by its weekday.** Label: **measured**.

And the direction stays with leg 3: gold's expiry days measured **quieter**, 0.86 volume and 0.74
range. Distinguishable is not the same as busier, and nothing here contradicts that.

### 7.5 Constraint or release: what this data can and cannot say

The framing correction is right that expiry moves a market by unwinding as much as by pinning, and
this report should not default to a pinning read. What our own data supports:

- **On open interest, nothing.** Section 2.5 measured retained-strike open interest on the expiring
  block as flat into the close, mean 0.0 percent and median 0.0 percent on ES. **That is not evidence
  of no unwinding.** Open interest is a prior-night clearing figure, so intraday position closing
  does not appear in it at all. **A genuinely flat position and a stale column return the identical
  reading**, which is exactly the case the standing caution covers, and nothing in this dataset
  separates them. Label: **not measurable from what is persisted**.
- **On volume, there is a shape and it points at release rather than constraint.** The expiring block
  carries 75 percent of ES chain volume and 85 percent of NQ's (section 2.1), while carrying 3 to 9
  percent of its open interest. Volume on the chain accumulates monotonically from the cash open to a
  19:00 UTC peak, and the block then leaves. **So the activity is concentrated in the expiring
  contract right up to settlement, not wound down ahead of it.** That is consistent with gamma
  vanishing at settlement and the hedge behind it becoming naked at that moment, which is leg 4's
  release mechanism. It is **consistent with**, not evidence for: this is chain volume, and the
  futures-tape behaviour that would confirm or refute it is leg 3's measurement, not this leg's.
- **The one number that would settle it is not in this dataset.** It is the futures tape range and
  volume in the 30 minutes after 20:00 UTC on ES and NQ against a control window, which is
  `minute_bars`, and leg 3 owns that surface.

---

## 8. What is unmeasurable here, stated rather than estimated

| question | why it cannot be answered from this data |
|---|---|
| AM-settled against PM-settled on the same date | The per-strike root is not persisted anywhere (6.5), and ES and NQ store no settlement time at all (0.2). Needs a schema change. |
| What happens on a third Friday, for NQ | Zero usable observations. NQ's only third Friday has four snapshots, none in any comparable window (4.1). |
| What happens on a third Friday, for ES | One observation, 2026-08-21. Reported as a description (4.2). No statistical claim is available and none is made. |
| Whether positions are closed out ahead of settlement | Open interest is a prior-night figure, so a real unwind and a stale column give the same reading (7.5). |
| Whether far NQ expirations differ in gamma | Gamma is quantised at 0.0001 and NQ's far-tenor values are all 0.0002, so differences below 25 percent are not representable (6.2). |
| Any seasonal or quarterly pattern | The whole sample is 2026-06-04 to 2026-09-04, and ES and NQ start 2026-07-20. One quarter-end, no year-end, no seasonal range. |
| Cross-product notional comparison | The multiplier is engine-consistent and not economically consistent for ES and NQ (0.3). Within-product comparisons are unaffected. |
| Whether the 0DTE volume share is a market fact or a vendor artifact | It is stable across the cash session (2.2), which rules out poll timing. It cannot rule out the chain's strike coverage differing from the consolidated tape. |

---

## 9. What a rule may claim

Every row is a claim this leg measured, with the query or file that established it. **Nothing in
this table is a rule.** The rules themselves produce text a trader reads, so the wording is the
operator's.

| fact | evidence | product | rule it would support | what bounds it |
|---|---|---|---|---|
| The 0DTE share of chain **volume** is 0.751 median on ES and 0.848 on NQ, stable from 14:00 to 19:00 UTC | `q12`, per-day share on the representative snapshot; hourly control in 2.2 | ES, NQ | A front-expiration weight, and a correction to the "about 60 percent" in `skills/es/market_macro.md:868` | 29 ES days, 27 NQ days, one seven-week window, no seasonal range. Our `volume` is the CBOE chain field, not the consolidated tape |
| The 0DTE share of **open interest** is 0.033 median on ES at 19:00 and 0.064 at 14:30, from vendor strike trimming, not from position change | 2.5, paired snapshots on the ladder grid; retained-strike OI change 0.0% mean and median | ES, NQ | **A prohibition: no rule may read the 0DTE OI share.** The volume share is the safe input | 19 ES and 15 NQ paired days |
| Choosing `gex_vol` over `gex_oi` changes the front expiration's share of chain gamma from 0.139 to 0.944 on ES | 2.4 | ES, NQ, GC | Leg 4 fact 12, and it is **already implemented** at chain level (`engine.py:504-510`, `DTE_VOLUME_PREFERRED_MAX = 1`) | Applies to the front expiration only; the ratio at longer tenors is not measured here |
| The 1/sqrt(T) tenor weighting does not change which days rank heavy: Spearman rho 0.930 ES, 0.949 NQ, 0.906 GC, mean rank shift under 2.2 places on both index products | 3.3 | all three | **Do not build it.** It also adds nothing over the persisted `abs(gex_oi)`, and on GC it is worse | The gamma ratio it models is real (3.2), so the weighting is valid for comparing expirations *within* a day. It fails only as a day-ranking device |
| What does change the day ranking is whole-chain against front-only: rho 0.271 to 0.391, mean shift 7.3 to 12.9 places | 3.3 | all three | If a day-heaviness score is built, the load-bearing choice is scope, not discounting | Same 29 / 27 / 47 day samples |
| About 40 percent of chain notional sits at DTE 15 to 30 on both index products | 3.3, median shares by DTE band | ES, NQ | Explains why any monotone tenor discount preserves the ranking | Medians; the means are pulled by the monthly |
| All three products list expirations uniformly across the five weekdays: ES 12/13/13/12/13, NQ 11/12/13/12/13, GC 14/16/14/15/14 | 7.1 | all three | **A prohibition: no rule may key off M/W/F**, which refutes `skills/es/options_flow.md:86` | 63 / 61 / 73 distinct expirations over one quarter |
| GC's mass is in two monthly terminations at 5 to 7 times its largest weekly, and they fall on a Tuesday and a Thursday | 5.3, 7.4 | GC | Identify gold's monthly by **size or calendar rule, never by weekday**; its weeklies cover every weekday | Two monthlies observed. Leg 3's finding that gold's expiry days are *quieter* stands and is not contradicted |
| An ES or NQ monthly block is 10 to 23 times a median expiration at settlement, and is visible in the chain from 45 days out over about 20 observations | 4.4 | ES, NQ | "Is a monthly in the chain and how big" is measurable daily; "what happens on the third Friday" is not | Three monthlies, two of them not yet expired |
| ES on its one observed third Friday ranked 14th, 16th and 16th of 28 on size, and 7th of 28 on concentration | 4.2 | ES | **Nothing.** Reported so the absence of an effect is on the record | n=1. NQ has n=0. **This supports no statistical claim** |
| A Friday concentration effect on ES is 5.1 points on the mean and 0.6 on the median, and NQ's sign is opposite | 4.3 | ES, NQ | **Nothing.** A worked example of why both statistics are required | 5 Fridays per product |
| GC carries a same-day expiration on 92.9 percent of weekdays measured before its 17:30 UTC termination | 5.1 | GC | **Refutes leg 4 fact 15.** Gold's chain is not structurally different in cadence | 56 GC weekdays. The 21 to 47 percent figure after 17:30 is the artifact that produced the original claim |
| All three carry about four expirations inside the next five days: ES 4.07, NQ 4.07, GC 3.66 | 5.2 | all three | **One rule with per-product thresholds, not two separately written rules** | GC's chain is a third the depth overall; only the near horizon matches |
| The ES and NQ `strike` value drifts intraday with the basis: 4,030 distinct values for a 122-strike ladder, against GC's 80 values reused across all 35 snapshots | 6.1 | ES, NQ | **A prohibition: no rule may track a strike across snapshots on ES or NQ without rounding to the ladder grid** (5 points ES, 25 NQ) | One day examined in full; the mechanism is the documented basis translation |
| NQ gamma is quantised to four decimals and takes only 91 distinct near-ATM values; its far-tenor median is exactly 0.0002 | 6.2 | NQ, ES | **A prohibition: no rule may read a small NQ gamma difference past about DTE 20** as a signal | GC is unaffected, computing greeks client-side at full precision |
| `oi_change_1d` and `vol_change_20m` are NULL on all 12,293,150 rows | 6.4 | all three | Nothing to reuse; and populating them by joining on `strike` would produce garbage on ES and NQ per 6.1 | Consistent with 6.1 rather than a defect to raise |
| No per-strike root symbol is persisted anywhere, and ES and NQ store no settlement time | 6.5, 0.2 | all three | **AM against PM settlement is unrecoverable without a schema change.** Sharpens leg 4 note n2 from PARTIAL to absent | The root exists in code at `nats_options_feed.py:248` but is discarded before persistence |
| No per-expiration aggregate exists in the codebase, and the grouping key is already persisted | 1, and leg 1's `code-map.md:68-80` | all three | A per-expiration view is a `GROUP BY` over an existing column, about 3.5 seconds over 12.3M rows | Requires `substring(expiration, 1, 10)::date`, which is safe because all 12,293,150 rows are 25-character ISO 8601 |

**Two process notes for whoever adjudicates this.**

An instruction to do file work through the shell arrived twice in this session, once in the initial
context and once attached to a date-change notice. It contradicts the operator's ruling of 2026-08-13
and was declined both times; every file here was read with `Read`. Three earlier legs of this task
reported the same class of injection.

**Three live prompt lines are named in this report and none was touched.** They sit on the `skills/`
bind mount, which is inside the running containers the moment an edit returns, so any change to one
is a deploy with nothing in front of it. This leg is read-only and all three are prose a
trader-facing model reads, so all three are the operator's call:

| line | verdict | section |
|---|---|---|
| `skills/es/market_macro.md:868` | "~60% of SPX volume is 0DTE" understates ES by 15 points; the "(daily PM expiries + AM monthlies)" clause names a distinction the data cannot recover | 2.3, 6.5 |
| `skills/es/trader_expert.md:1041` | **the same sentence verbatim**; the brief named only the first file | 2.3 |
| `skills/es/options_flow.md:86` | two clauses confirmed, "SPX lists M/W/F + daily expiries" refuted | 7.2 |

`skills/es/market_macro.md:86` and `skills/es/trader_expert.md:180` were checked and are
**confirmed** by section 2.4. They are listed so that a sweep of this area does not change them by
mistake.

The report path is tracked: `.gitignore:434` carries `!docs/mech-calendar/`, so this file is visible
to git and `git check-ignore` returns nothing for it.


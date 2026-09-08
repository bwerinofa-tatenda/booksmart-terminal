# Trade journal: import verification and first performance review

**Date:** 2026-09-08. **Account:** 2854019, ACGMarkets-Main, USD 25,000 evaluation.
**Sample:** 18 closed positions, 2026-08-13 to 2026-09-08, all GC (broker `XAUUSD.pro`).

Two parts, in the order the operator asked for them: does the import work, and what does the record
say. Evidence labels follow the manual convention: *measured*, *mechanism*, *observed*,
*not measured and it matters*.

---

## Part 1. The import works, and it caught a real fault on its first live run

`scripts/ingest_journal.py` was run against the live export twice. Final run, on the unmodified file
the EA wrote at 15:12:28Z:

```
account          2854019 on ACGMarkets-Main
broker clock     +3.00h from GMT at export
deals parsed     37
deals written    37
positions        18
```

37 deals become 18 positions (17 closed round trips plus the one that closed at 12:12Z today). The
symbol join resolved `XAUUSD.pro` to `GC` on every row. A re-run over the same tickets is idempotent.

### The first run was REFUSED, and it was right to refuse

The 14:20:20Z export carried `gmt_offset_seconds=2405`, which is +0.67 hours and is not a timezone.
`check_timezone` rejected it with exit 4 rather than filing 18 trades into the wrong session.

**Root cause, and it was predicted before it happened.** `tasks/todo.md:2610` already carried it as an
unfixed council finding at max effort:

> The EA reads the clock with `TimeCurrent()`, the last quote time, not `TimeTradeServer()`. Between
> 300s and 14h of staleness the operator is told to check their timezone configuration when the real
> fix is to re-export during market hours.

That is exactly what occurred. *observed.* MetaTrader was **not running** when the file was written;
its last received tick was stamped 12:00:25Z, 24 seconds after the last trade of the session, and the
export ran 8,395 seconds later. The arithmetic closes exactly:

```
10800 (true offset)  -  8395 (quote staleness)  =  2405 (what the export reported)
```

### The true offset, established three ways

*measured.* The broker runs **GMT+3**, and this was settled before the confirming export arrived, so
it did not rest on the broker's own word.

| method | result |
|---|---|
| Basis fit against our own `GCZ6` tape, 3 separate days | +3h gives basis sd **0.91 / 0.90 / 1.25** points; every other candidate offset scatters 3.7 to 37.6 |
| Host clock control (`w32tm`) | NTP-synced 27 min prior, offset **+0.052s**, so `TimeGMT()` was sound and the fault was on the broker side |
| Fresh export at 15:12:28Z, terminal reconnected | `gmt_offset_seconds=10800` |

The basis fit is the strong one because it is independent of both clocks: it aligns the XAUUSD fill
prices against exchange-stamped COMEX minute bars and asks which offset holds the spot-to-futures
basis constant. Mean basis at +3h is 43.6 to 47.1 points, which is also the right magnitude for a
December contract at current carry.

### Decision: `JOURNAL_SERVER_TIMEZONE=Europe/Athens`

*mechanism.* MT5 brokers describing their server as EET run EEST (+3) in summer and EET (+2) in
winter on the European calendar. Europe/Athens is the canonical IANA zone and is the example in
`scripts/ingest_journal.py`'s own docstring.

**Removal trigger, and it has a date.** A server on the *US* DST calendar is also +3 today and
differs by one hour between **2026-10-25 and 2026-11-01**. The sample contains no DST transition, so
nothing here can separate the two. Confirm the calendar with ACG before 2026-10-25. If it is wrong,
`ingest_journal.py --rebuild` re-applies a corrected zone to the stored deals with no data loss and
no re-export, so this is correctable rather than load-bearing.

### Two items that are the operator's, not mine

1. **`JOURNAL_SERVER_TIMEZONE` is not persisted.** Both runs passed it with `docker exec -e`. Writing
   `.env.prod` is a STOP condition in `AGENTS.md`, so the one line is handed over rather than applied.
   Note it is a *staged* change: `env_file` is read at container **create**, so it lies inert until
   the next recreate.
2. **The EA's `TimeCurrent()` defect stands.** The fix is `TimeTradeServer()`, which is computed from
   the local clock plus the known server offset and does not depend on a tick. It changes the binary
   Alpha Capital approved for this account, so it is a disclosure decision, not a code decision.
   **Until it is changed, the workaround is free: export while the terminal is running and connected.**
   The gate refuses rather than guesses, so the failure mode is a blocked import, never a wrong one.

---

## Part 2. The record

### Headline

| | |
|---|---|
| Trades | 18 |
| Net | **-889.11 USD** (-3.56% of 25,000) |
| Net in points | **-105.75** |
| Win rate | **4 / 18** (22.2%) |
| Profit factor | **0.432** |
| Average win | +11.88 points |
| Average loss | -10.95 points |
| Payoff ratio | **1.08** |
| Peak balance | 25,562.12 (2026-08-31) |
| Current balance | 24,110.89 |
| **Drawdown from peak** | **1,451.23** |

*measured.* All exact arithmetic over `booksmart_data.journal_positions`.

**One trade is the entire win column.** 08-27 short, +600.00. Remove it and the book is -1,489.11
over 17 trades with three winners totalling 75.28.

**The payoff ratio is the arithmetic trap.** At 1.08 you need a **48.1%** hit rate to break even. You
are at 22.2%.

### ⛔ The urgent number: drawdown headroom

Peak equity was 25,562.12 on 08-31. You are 1,451.23 below it.

| if the 6% max drawdown is | floor | room left |
|---|---|---|
| **static** from the 25,000 start | 23,500.00 | **610.89** |
| **trailing** from the high-water mark | 24,062.12 | **48.77** |

*not measured and it matters.* Which rule Alpha Capital applies to this evaluation is not in any data
we hold, and the two answers differ by 12x. **Check it on the dashboard before the next trade.** On a
trailing rule, one more trade sized like 09-01 ends the evaluation.

### Finding 1. No exit rule rescues these entries

*measured.* Every one of the 18 entries was replayed minute by minute against `GCZ6`, with a fixed
stop and target, an 8-hour timeout, and a bar that touches both resolved pessimistically as the stop.
Twenty stop/target pairs were tested from 8 to 20 points of stop and 12 to 30 of target.

**All twenty lose money.** Best is stop 20 / target 12 at -0.39 points per trade; worst is -10.09.

This kills the comfortable explanation. It is not the stops, not the targets, not the discipline of
holding. Fix every exit perfectly and the book is still negative, because there is nothing in the
entries to harvest.

### Finding 2. The entries carry no edge, and the point estimate is negative

*measured.* Maximum favourable and maximum adverse excursion, per trade, from the tape:

- average MFE **12.09** points
- average MAE **12.32** points
- mean of (MFE - MAE) = **-0.23 points**, t = -0.08 on n=18

Price travelled as far against you as for you. That is the signature of an entry with no directional
information, and it is precisely what you described as "taking trades a little too randomly".

**The control goes further.** Flipping the direction of every trade and re-running the same
simulation:

| rule | as traded | flipped |
|---|---|---|
| stop 12 / target 12 | -48.0 pts (7 wins) | **+48.0 pts** (11 wins) |
| stop 12 / target 24 | -108.0 pts | **+48.0 pts** |
| stop 20 / target 12 | -24.0 pts (8 wins) | **+88.0 pts** (14 wins) |
| stop 20 / target 24 | -84.0 pts | **+92.0 pts** |

⚠️ **Do not over-read this, and I am stating the refuting test rather than leaving it implied.** At
the symmetric 12/12 rule the as-traded book wins 7 of 18 where a coin flip expects 9. Under a fair
coin, P(X <= 7) = **0.24**. That is not significant. Eighteen trades cannot establish a systematic
wrong-way bias, and four of the twenty rule pairs are not four independent tests.

**What the sample DOES support:** there is no evidence of positive edge, and the point estimate is
negative. The practical instruction is the same under either reading, which is why it is safe to act
on: **do not increase size.**

### Finding 3. The direction bias is where the money went

*measured.*

| | trades | winners | net points | net USD |
|---|---|---|---|---|
| long | 12 | 2 | **-99.58** | **-1,137.91** |
| short | 6 | 2 | -6.17 | +248.80 |

Two thirds of the book was long, and essentially all of the loss is in it. GC fell from about 4,638
on 08-25 to about 4,320 by 09-02, and four of the six trades in that window were longs. This is the
measurable form of the bias you named: a standing conviction that gold goes up, executed regardless
of what price was doing.

### Finding 4. Sizing moved 20x while the evidence did not move at all

*measured.* Risk taken per trade, using the realised loss on stopped trades:

- smallest loss **7.60**, largest loss **513.40**. A **68x** spread with no visible rule.
- First six trades at 0.01 lots (08-13 to 08-21): net **-33.88 USD**.
- Twelve trades from 08-25 at 0.02 to 0.20 lots: net **-855.23 USD**.

The 0.01 phase was correct behaviour. You were buying information at about 1 USD per point. On 08-25
size went up twentyfold. **The entries did not get better; only the tuition bill did.**

Against the sizing rule already recorded for this account type, R = min(headroom/30, equity/500) =
0.200%, which on 25,000 is **50 USD per trade**, seven of the fourteen losses were over budget and
09-01 was **10.3x** it.

### Finding 5. Exits, and the one thing that has worked

*measured.* Points per trade by how the trade ended:

| exit | trades | points per trade |
|---|---|---|
| take profit | 2 | **+20.35** |
| closed by hand | 6 | -3.36 |
| stop loss | 10 | -12.63 |

Both trades with a target hit it, and they are two of your four winners. Every trade closed by hand
averaged a small loss, including the two largest missed moves in the book: 08-20 ran **36.80** points
in favour and was closed for +3.78; 08-31 ran **19.10** and was closed for +3.04.

**A target set in advance is the only part of this process with a positive expectancy attached.**
That is not a large sample, but it is the only positive number here.

### Finding 6. Holding time has collapsed, and it maps exactly onto the losses

*measured.*

- **Four trades were held under 25 minutes. All four lost.**
- All four winners were held 25 minutes or more; three of the four were held over four hours.
- Median hold, first six trades: about 131 minutes. Last five trades: **18 minutes**.

This is the "two-minute checks" pattern with a number on it. The horizon has shortened from hours to
minutes, and nothing in the shorter horizon has ever paid.

### Finding 7. The platform said WAIT, 67 times, and was not consulted

*measured.* **13 of the 18 entries had no GC signal at all in the four hours before them.**

Today is the clearest case. GC was evaluated every ten minutes from 04:00Z to 15:00Z, **67 times, and
returned `MECH_WAIT` on every single one**. Inside that continuous WAIT you took three long trades at
09:48Z, 09:52Z and 12:00Z, all three stopped out, -238.97 for the day.

The 09-08 sequence is worth reading on its own, because it is the confirmation-bias loop in a form you
can check on a chart:

```
09:48:34  long 0.10 @ 4401.83
09:52:28  long 0.02 @ 4405.62     second long, 4 min later, 3.79 HIGHER
10:10:10  both stopped                       -61.60 and -20.20
12:00:01  long 0.13 @ 4406.65     third long, ABOVE both stopped entries
12:12:41  stopped                            -157.17
```

The same shape appears on 09-02, faster: a long closed by hand at 08:59:55 for -164.80, and a short
opened at **08:59:56**, one second later, then added to at 09:01:53. Both stopped. Day: -461.05.

⚠️ **Two caveats, so this is not read as more than it is.** The five trades that *did* have a prior
signal averaged -8.76 points against -4.77 for the thirteen that did not, so this is not evidence that
following signals would have made money; n=5 separates nothing. And GC emitted 10 signals on 09-04
and 2 on 09-03, so an all-WAIT day is not by itself a fault. What is established is only the process
fact: **the instrument built for this decision was not in the loop.**

### Side finding, unrelated to the trades

*measured.* **2026-09-05 has zero signal attempts for all three products**, against 124/126/125 on
09-04 and 69/69/69 today. Market was open. No trades were taken that day so it does not touch this
review, but it is a real gap and it is not a GC-specific one. Filed for separate diagnosis.

---

## What the evidence supports doing

Ordered by how much of the loss each one addresses. The first two are the only ones that matter
before the next trade.

1. **Settle the drawdown rule today.** 48.77 or 610.89 of room is a 12x difference and it decides
   whether the account survives one more 09-01.
2. **Return to 0.01 lots until an edge is measured.** The record now shows 18 trades with no
   measurable edge. Size is not a reward for conviction; it is a bet on evidence that does not exist
   yet. At 0.01 the same 18 trades would have cost about 106 USD instead of 889.
3. **No entry without a written pre-trade line: direction, entry, stop, target, and the reason.**
   The target is the operative half. It is the only thing in this record with a positive number
   attached, and it is what removes the two-minute check, because a target and a stop leave nothing
   to check.
4. **One trade per direction per session.** This alone removes the 09-02 flip-and-add and the 09-08
   third long, which are -461.05 and -157.17. Those two rules cost 618 USD of the 889.
5. **A stop of 12 points is not the problem, but it is not free either.** GC's median adverse
   excursion over 60 minutes for entries in the hours you trade is 6.3 points, p75 10.1 (see ledger
   8.55). A 12-point stop sits near the 80th percentile of pure noise, so it is defensible. The
   issue is that a 12-point stop with a 13-point target is a coin flip with costs.
6. **Consider that you are trading the wrong session.** 15 of 18 entries are between 01:00Z and
   12:00Z, mostly London morning. COMEX GC's cash session is 12:20Z to 17:30Z and that is where the
   order flow the platform reads actually is.

**What this review does not say.** It does not say your read of gold is wrong; 18 trades cannot
establish that. It says the record contains no evidence that it is right, and that you have been
sizing as though it were.

---

## Reproducing this

```powershell
# import (JOURNAL_SERVER_TIMEZONE is not yet persisted, see Part 1)
docker cp $csv booksmart-booksmart-1:/tmp/j.csv
docker exec -e JOURNAL_SERVER_TIMEZONE=Europe/Athens booksmart-booksmart-1 `
  python /app/scripts/ingest_journal.py --file /tmp/j.csv
```

The simulation, excursion and alignment queries are SQL over `booksmart_data.journal_positions`,
`booksmart_data.signal_attempts` and `public.minute_bars`, anchoring the spot-to-futures basis per
trade from the `GCZ6` close at the entry minute. Tape coverage was complete on all 18 trades: the bar
count equals the holding minutes plus one on every row.

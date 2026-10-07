# Large trades specialist: why it reads two-sided, and a windowed study to replace it (2026-10-07)

STATUS: diagnosis complete and measured; a design is proposed and waits on four operator decisions.
No plan written, no product code touched.
LAST UPDATED: 2026-10-07T11:25:36Z (pasted from `(Get-Date).ToUniversalTime().ToString("o")`)
DONE: this note. Revision read: `44c145c5` (`git rev-parse HEAD`); every `file:line` is against it.
NEXT: on the operator's answers to OPEN, dispatch `opus-planner-xhigh` (five surfaces: the tracker's
store, the classifier, the contract and directive, the Intel card, and the measurement, so four or
more phases) with this file as its input. Product code waits for a go in words after the plan.
DECIDED: nothing yet. The design below is my proposal (D298), not a ruling.
OPEN: O1 to O4 at the end. All four are the operator's.

## The request

<!-- vale off -->
> for the large trades specialist: why is it always 2 sided, and why is the measure for one sided
> leaning follow through. This can be more effective and simpler, you can simply take the a study of
> the large trades that were fired over a certain period of time: such as the net, the size of the
> large trades, the frequency etc for example the large trade specialist can tell us that the only
> large trade recently was a buy or it can also tell us that the net of the large trades that fired
> over the last x time period is x meaning y, or that the large buys are more freaquent than large
> sells etc. to be clear we need a better analysis capability from this specialist. im sure you can
> extend it from the examples i gave above
<!-- vale on -->

## What produces the read

The read on the Intel page's LARGE-PRINTS card is not the LLM prompt in
`skills/specialists/large_trades.md`. All 742 reads of the last 14 days carry provider `mech`, model
`mech-dimensions-v1` (query Q1). The producer is `classify_large_trades` in
`src/booksmart/ai/mech_dimensions.py:848`. Its input is `LargeTradeTracker.get_state`
(`src/booksmart/indicators/large_trades/tracker.py:145`), and its rule, in order:

1. No print in `recent_alerts`: NEUTRAL.
2. The newest print drove into an opposing level that BROKE, and a follow-through fired for that
   print: CONTINUATION, voting the print's side.
3. That level HELD: ABSORBED, voting against the print.
4. Both BUY and SELL among `recent_alerts`, and no follow-through joined to any of them: TWO_SIDED.
5. Anything else: a degraded NEUTRAL with a `failure_class`.

## Answer 1: why it is always two-sided

Measured, 2026-09-23 to 2026-10-07, one read per hour per product (Q1):

| State | ES | NQ | GC |
|---|---|---|---|
| TWO_SIDED | 198 | 190 | 106 |
| NEUTRAL, degraded (an input was missing) | 28 | 38 | 100 |
| NEUTRAL, no prints | 18 | 19 | 42 |
| ABSORBED | 3 | 0 | 0 |
| CONTINUATION | 0 | 0 | 0 |
| Reads | 247 | 247 | 248 |

The dimension cast a directional vote in 3 of 742 reads. Three causes, in the order they bind:

1. **The window is the last 10 prints, with no time limit.** `recent_alerts` is
   `deque(maxlen=recent_alert_limit)` (`tracker.py:53`), and `recent_alert_limit` is 10 in all three
   templates. At the read times, the oldest of the 10 had a median age of 96 minutes on ES, 114 on
   NQ and 622 on GC, and a 90th percentile of 3,257 minutes on GC (Q2-A). Ten prints hold both sides
   in 97.2%, 98.8% and 100% of reads. So step 4's first condition is true almost always.
2. **The only exit from TWO_SIDED is a follow-through, and follow-through is rare by calibration.**
   Its thresholds sit near the 99th percentile of net volume after a print (D130; the comments in
   `config/templates/*.yaml` under `large_trades:`). Of all prints in the 14 days, 220 of 6,306 on
   ES, 103 of 2,107 on NQ and 30 of 305 on GC ever got one (Q2-B): 3.5%, 4.9% and 9.8%. A window is
   also keyed by side (`tracker.py:215`), so a second same-side print inside an open window opens
   none and can never own a follow-through.
3. **A direction needs a third input as well.** CONTINUATION and ABSORBED both need an
   `absorption_at_levels` verdict at an opposing level at the print's price. GC is the control: a
   follow-through is joined to one of its last 10 prints in 59.3% of reads (Q2-A), and those reads
   land in the degraded NEUTRAL (100 reads), not in a direction.

Q2-A rebuilds the last 10 from `public.large_trade_alerts`. The live list is also emptied by
`reset_session`, which the rebuild ignores, so its shares are approximate; they predict TWO_SIDED at
about 84% (ES) and 81% (NQ) against the 80% and 77% observed.

Ruled out:

- **Trades lost before the tracker** (the queue eviction of `tasks/large-trade-eviction-signal-path-2026-10-04.md`).
  That report found the same states on ES 2026-09-30, a session with no lost print.
- **The LLM specialist.** No read in the window came from it.

## Answer 2: why follow-through is the measure for a lean

It is inherited doctrine, not a measurement. The specialist's prompt says a lone large print is a
footprint: "you only EARN a directional vote when a FOLLOW-THROUGH has fired"
(`skills/specialists/large_trades.md:34`). The mechanical classifier copied that
(`docs/mech-dimension-feasibility.md` section 6: "The spec makes the fired follow-through
mandatory"). Two things make it a poor lean measure:

- It isn't a statement about large trades. A follow-through window sums **every** trade on the
  print's side, net of the other side, for 60 or 300 seconds (`tracker.py:229-243`). It says nothing
  about the other large prints, and nothing about price.
- A threshold set at the 99th percentile is an alarm for an unusual minute. It can't serve as the
  routine answer to "which side are the large trades on".

## What a time-windowed read returns at the same read times

Large prints in the 60 minutes before each of the same 742 reads (Q2-C):

| Reading | ES | NQ | GC |
|---|---|---|---|
| No print | 49 | 39 | 123 |
| One side only | 54 | 40 | 82 |
| Both sides, net at least 33% of the volume one way | 62 | 74 | 21 |
| Both sides, net under 33% | 82 | 94 | 22 |
| Median prints in the window | 5 | 5 | 1 |

The 33% cut is an illustration, not a proposed threshold. The read varies, which the current state
does not. **Whether the lean predicts anything is not measured.** The diagnosis of 2026-09-20
(`docs/signal-review/2026-09-20/diagnosis.md`, not re-run here) scored liquidity, delta, options and
svi at 44% to 52% on the side at 60 minutes, so a new vote shouldn't be assumed to carry edge. GC
prints about once an hour, so a 60-minute window is often empty there.

## Proposed design (mine, for the operator's decision)

**Input.** Every qualifying print inside a time window, in place of the last 10. The tracker keeps
prints for the longest window and reseeds by time from `public.large_trade_alerts` on a restart.

**Windows.** Three, named in the read: recent (30 minutes), background (4 hours), session (since the
18:00 New York open). They match the Intel bias frames.

**Measures, per window and per side:**

| # | Measure | What it says |
|---|---|---|
| 1 | Count and rate | Buys against sells; prints per hour |
| 2 | Volume | Buy contracts, sell contracts, net, and net as a share of the total |
| 3 | Size | The largest print, its side and age; the mean size per side; each as a multiple of the floor |
| 4 | Recency | The newest print; the time since the last print on each side; "the only print" case |
| 5 | Sequence | The current same-side run, and when the side last flipped |
| 6 | Change | Net now against the window before it: building, fading, or flipped |
| 7 | Position | The average price of the large buys and of the large sells against the last price: which side is in profit |
| 8 | Bursts | Same-side prints seconds apart, counted as one order (the tracker already clusters these) |
| 9 | Baseline (later) | Today's rate and size against the same half-hour slot of past sessions; needs stored history |

Measure 7 does the job follow-through and the absorption join were meant to do (was the aggression
paid), from data the dimension already has on every read.

**States.** Four, with the side carried by the bias: QUIET (no print), ONE_SIDED (every print on one
side), LEANING (both sides, net past a threshold), BALANCED (both sides, net inside it).

**Sentence.** Built from the measures. Examples: "Only large print in the last 30 minutes: a 42-lot
buy, 6 minutes ago." "Last 4 hours: 9 large buys (310 contracts) against 3 sells (75), net 235 to
buyers." "Large buys outnumber sells 7 to 2 this session; the largest was a 120-lot buy at 09:41."
"Even over 4 hours (6 buys, 5 sells, net 10 to sellers); no lean."

**Vote.** ONE_SIDED and LEANING vote their side; BALANCED and QUIET don't vote. A floor on the
evidence keeps one print at the threshold from voting.

**What it replaces.** Follow-through as the gate, the last-10 list as the classifier's input, and
the CLIMAX state, which was never computable. The follow-through alerts themselves (the bus event,
`public.large_trade_followthroughs`, the history lines) are a separate product and stay.

**Surfaces the plan must cover** (found by grep at `44c145c5`): `STATE_ENUMS` and `DEFER_STATE` in
`ai/specialists/contract.py:103,129`; the evidence sentences, the reversal counter, rule R7, and the
squeeze watch in `ai/mech_directive.py:103-118,496,664,1046`; the Intel card
(`frontend/src/features/intel/`); the tracker's seeding (`backfill/seeder.py`). Two more readers of
the last-10 list have the same weakness: `_eval_large_trade` (`signals/bias_tracker.py:692`) is true
when any of the 10 has the wanted side, which by cause 1 is nearly always true for both sides, and
`_check_large_trades` (`signals/trigger.py:206`) takes the newest of the 10 at any age.

## Open decisions for the operator

| # | Decision | My recommendation |
|---|---|---|
| O1 | Does a net lean vote without follow-through? It raises the dimension's votes from 3 of 742 reads to between 4 and 5 in 10 (the 60-minute window at the 33% cut), which makes the fusion and the bias more active | Yes, with the thresholds set by a read-only measurement on stored prints against forward price, reported by time of day (ruling 2026-09-24), before the vote goes live |
| O2 | Windows: 30 minutes, 4 hours and session for all three products, or scaled per product | The same three for all; GC's lean then comes mostly from the longer two |
| O3 | ABSORBED (a print into a level that held votes against the print): keep it on top, replace it with measure 7, or drop it | Replace it with measure 7. The absorption input was missing in 150 of 742 reads |
| O4 | The state names on the card: QUIET, ONE_SIDED, LEANING, BALANCED | As listed |

## Queries

All three run through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`.

Q1, the states:

```sql
select instrument, state, bias, degraded, coalesce(failure_class,'-'), provider, model, count(*)
from booksmart_data.staging_specialist_findings
where specialist_key = 'large_trades' and generated_at >= now() - interval '14 days'
group by 1,2,3,4,5,6,7 order by 1, 8 desc;
```

Q2-A, the last 10 prints at each read time (`f` is the read times with `c` the bare contract):

```sql
select count(*) n, count(*) filter (where s.side='BUY') nb, count(*) filter (where s.side='SELL') ns,
       extract(epoch from (f.t - min(s.ts)))/60 oldest_min,
       count(*) filter (where exists (select 1 from public.large_trade_followthroughs ft
         where ft.instrument = f.c and ft.originating_trade_id = s.trade_id)) n_ft
from (select a.ts, a.side, a.trade_id from public.large_trade_alerts a
      where a.instrument = f.c and a.ts <= f.t and a.ts > f.t - interval '4 days'
      order by a.ts desc limit 10) s
```

Q2-B, the share of prints with a follow-through row: the same `exists` over every alert of the 14
days, grouped by instrument.

Q2-C, the windowed read:

```sql
select f.c, f.t, m.mins,
       count(a.ts) filter (where a.side='BUY') nb, count(a.ts) filter (where a.side='SELL') ns,
       coalesce(sum(a.trade_volume) filter (where a.side='BUY'),0) vb,
       coalesce(sum(a.trade_volume) filter (where a.side='SELL'),0) vs
from f cross join (values (15),(30),(60)) m(mins)
left join public.large_trade_alerts a
  on a.instrument = f.c and a.ts <= f.t and a.ts > f.t - make_interval(mins => m.mins)
group by 1,2,3;
```

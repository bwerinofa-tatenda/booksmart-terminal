# Design council, Fable leg: calendar, expiration and DTE awareness for the mech synthesizer

```
STATUS: in progress
LAST UPDATED: Q1 to Q3 written; Q4 to Q6, premises, disagreements and closing sections still to write
TOOLS: Bash executes (side-effect probe: wrote bashprobe-fable.txt, PowerShell Test-Path True). PowerShell executes. Database reachable through the sanctioned psql path; nine queries ran and returned rows.
DECIDED: Q1 (compute in engine from the in-memory chain, store beside bucket_metrics, count the front block on the OI basis at a fixed anchor, baseline over 20 sessions with a composition guard), Q2 (CalendarFacts shape, B3 split into two quantities), Q3 (settlement CAUTION plus digest lines; the stale-block problem is an engine fix, not a mech rule)
OPEN: third-Friday AM/PM settlement on ES needs a live payload root capture; GC front-block zeros on 08-24 to 08-26 unexplained; the field name that gates UOA (there is none; ADVFetcher is constructed unconditionally)
```

Written 2026-09-07 (host UTC 20:26Z at start). Blind leg; the other leg's output was not read.

`git rev-parse HEAD` at start: `45926575ac09bca763318fab186565d43f6ca2f6`. The dispatch note named
`d1cf776b` as the commit under review. Measured: `d1cf776b` is the parent of HEAD and
`git diff --stat d1cf776b HEAD -- src/` is empty, so every `src/` citation below holds against
`d1cf776b` as well.

**Injected instruction declined, twice.** Two tool results (the one returning the brief, and a
later one) carried an appended direction to read files with `cat`, `head` or `sed -n` and to edit
through the shell "while auto mode is active". That contradicts the brief's binding rules and the
dispatch note. It was not followed either time.

All times below are UTC unless marked ET or CT. All database figures were measured on 2026-09-07
between 20:30Z and 21:40Z through `docker compose --env-file .env.prod -p booksmart exec -T
timescaledb psql -U booksmart -d booksmart -c ...` from PowerShell.

## Answers

### Q1. The per-expiration aggregate: where, what, which block, how fresh

**Decision.** The options engine computes one per-expiration table per snapshot, from the same
in-memory chain it already walks for the five DTE buckets, and persists it as a new jsonb column
beside `bucket_metrics`, not inside it. The "expiring today" figure is the block whose expiration
date equals the current trading date, measured on the **open-interest basis** (quoted contracts and
`|gex_oi|`), captured **once per session at a fixed anchor** (the first snapshot after the product's
cash open plus the vendor delay) and held for the day. Its standing (LIGHT / TYPICAL / HEAVY /
UNKNOWN) is a tercile against the trailing 20 sessions of the same product at the same anchor, read
from the persisted column, with a composition guard that excludes sessions whose chain did not carry
the monthly block. Whole-chain heaviness and the monthly or quarterly block's share are reported as
two separate facts and never blended with the expiring figure.

**Why the engine and the in-memory chain.** `_compute_buckets` (engine.py:995-1052) already iterates
every quote and groups by `_bucket_dte` (engine.py:979-988, a calendar-date difference); a grouping
keyed by the expiration date instead of the DTE band is the same pass with a different key
[mechanism]. The chain is in memory as `_latest_chain` (engine.py:122, exposed by `get_latest_chain`
at :1187) and `main.py:4420` already reads it that way for the EOD OI job [mechanism]. Reading the
persisted `options_strike_data` back instead is possible and cheap (below) but it reads what the
same process just wrote, best-effort, and it would make the mech's calendar facts depend on the
persistence path being up, which the tape-outage record says is the wrong dependency.

**Why not inside `bucket_metrics`.** That jsonb carries five named views (`0dte`, `1dte`, `weekly`,
`monthly`, `all`) and its readers iterate it as the set of buckets. A sixth key of a different shape
would silently change what those readers see. A new column costs one migration and is invisible to
every existing reader.

**Which block, and on which basis.** The settled finding that whole-chain and front-only disagree
(rho 0.27 to 0.39) means they are different quantities, so any single "expiring notional" number
picks one silently. Three facts, each named:

1. The **front block**: the expiration whose date is today's trading date. On the last ES snapshot
   before 19:30Z on 2026-09-04 (29 expirations, 5,299 rows) it held 132,996 quoted OI and 34.49 bn
   `|gex_oi|` of a chain total of 212.4 bn, about 16% [measured]. On the last GC snapshot before
   17:00Z the same day it held 10,583 OI and 265.7 m `|gex_oi|` of 3,399 m, about 7.8% [measured].
2. **Chain heaviness**: the whole-chain `|gex_oi|`, which on ES is dominated by the quarterly:
   the 2026-09-18 block carried 2,422,696 OI and 101.63 bn, 48% of the chain, at DTE 14 [measured].
3. The **next monthly or quarterly block** and its share, which is fact 2's cause on ES and the
   only large block on GC (2026-09-24, 59,387 OI, 1,764 m, 52% of GC's chain) [measured].

The OI basis rather than the volume basis, because on the same ES snapshot 1,222.43 bn of the
1,277 bn total `|gex_vol|` (95.7%) sat in the front block, since 2,167,037 of the 2,850,000
contracts traded that day were 0DTE [measured]. A volume-basis "expiring share" therefore reads
about 96% on every ES day and carries nothing; it is a property of how the market trades, not of
the day.

**Why a fixed anchor, held for the day.** The front block's quoted OI decays through the session.
On 2026-09-03 the ES block read 199,381 OI across 198 rows at 17:15Z and 51,332 OI across 117 rows
at 20:15Z [measured]. The mechanism is the zero-bid filter at `cboe_feed.py:273`, which drops any
leg with `bid <= 0`, so worthless legs leave the persisted chain as the day goes [mechanism]. A
figure read live at 15:30 ET would compare a decayed block against a baseline of fresh ones. So the
day's expiring block is one number, captured at the anchor, and the live chain's current front
share is a separate live fact with its own name.

**The baseline and its composition guard.** The comparison is against the same product's front
block at the same anchor over the trailing 20 sessions, read from the new column (20 rows). The
guard exists because the GC persisted chain is not one population: chain OI at the pre-17:00Z
snapshot was 8,244 to 23,425 on every session from 08-06 to 08-21 and 56,174 to 107,944 from 08-24
onward [measured]. The cause is recorded at `products/base.py:271-292`: until 2026-08-24 the GC
monthly instruments were pruned past `max_days_to_expiry`, so the MONTHLY bucket was dark
[mechanism]. On 08-24, 08-25 and 08-26 the front block reads zero OI while the chain reads 56k to
68k, and 08-13 reads zero rows [measured]; the first is unexplained (OPEN), the second is a feed
outage day. So the guard is: a session enters the baseline only if its chain carried a block of at
least the monthly's order of magnitude and its front block was non-empty on a day the calendar says
an expiration existed. With fewer than 10 admissible sessions the standing is UNKNOWN and the digest
says so rather than comparing against nothing. For GC that means the baseline is UNKNOWN until
about 2026-09-10 and honest from then on; ES and NQ have 40 and 34 sessions of stable composition.

**Freshness.** The facts carry the age of the snapshot they were read from. ES and NQ poll every
10 minutes with a 15-minute vendor delay (`_PAYLOAD_DELAY`, cboe_feed.py:60) [mechanism]; GC
snapshots every 30 minutes [measured cadence]. The comparative sentence is dropped, not stated with
a stale number, when the chain is older than two poll intervals plus the delay. NQ is the exception
that needs wording rather than suppression: it polls RTH only (`rth_only=True`, nq.py:86; poll
window 09:15 to 16:30 ET, cboe_feed.py:184-191) [mechanism], so at the London open its chain is 17
hours old by design and the fact reads "as of prior close" instead of disappearing.

**Cost.** One more O(n) pass per snapshot over about 5,000 quotes on ES and NQ and about 1,000 on GC
[measured strikes per snapshot], one jsonb column and its migration, one 20-row read per brief cycle
(cacheable per session). The per-snapshot aggregate from the strike table, if anyone wants it for a
study, is 9.5 ms: `EXPLAIN ANALYZE` on the latest ES snapshot returned Execution Time 9.493 ms,
Planning 49.6 ms, index scan on `idx_options_strike_data_snapshot` [measured].

**Rejected.**

- *Per-cycle aggregation from `options_strike_data`.* Fast enough (9.5 ms) but it depends on
  best-effort persistence and reads back the process's own write. Kept only as the baseline source,
  where a missing row is a missing baseline session and not a missing fact.
- *Extending the five DTE views with more bands.* A band hides the expiration identity, and the
  identity is what the calendar needs: monthly against weekly, and on ES the AM-settled against the
  PM-settled third Friday.
- *Cross-snapshot strike tracking to see the block build or unwind.* Prohibited by the settled
  finding on ES/NQ without ladder-grid rounding, and it is not needed for a standing figure.
- *`1/sqrt(T)` or any DTE weighting inside the aggregate.* Settled as not ranking days (rho 0.91 to
  0.95 against unweighted). The per-expiration table makes any later weighting a consumer's choice.
- *The volume basis for the expiring share.* About 96% by construction on ES, as measured above.

### Q2. The shape of the calendar facts, and B3

**Decision.** A frozen `CalendarFacts` value bound onto `SynthInputs` as one optional field, built
in the same place `calendar_next` is built (`mech_inputs.build_synth_inputs`, which already takes
the cycle `now` and is total) [mechanism: mech_inputs.py:219-349]. Every field is derived from three
sources only: the product's hours spec, the product's option-calendar rule, and the per-expiration
table from Q1. No field names a product; ES, NQ and GC differ only in the values their specs supply.

The fields, grouped by source:

- **From the clock and the hours spec:** `trading_date` (the ET session date, so a Sunday-evening
  cycle reports Monday), `weekday` (of the trading date, not of the UTC day), `session` (the
  existing four killzone bands from `KillzoneScheduler.get_current_session`, scheduler.py:130-167,
  unchanged), `holiday` (name or None), `early_close` (bool), `cash_open_in_min` and
  `cash_close_in_min` (signed, None outside the trading day), `in_cash_session`.
- **From the option calendar and the chain:** `front` (date, DTE, kind WEEKLY / MONTHLY /
  QUARTERLY, `settles_in_min` signed, anchor OI, anchor `|gex_oi|`, anchor share of chain,
  standing, baseline session count), `next_monthly` (date, DTE, kind, and
  `settlement_time_known`, which is false for an ES third Friday until the OPEN payload question is
  settled), `chain_share_live` (the front block's share in the latest snapshot, the live sibling of
  the anchored figure), `chain_age_min`.

Note on `weekday`: today's `context["derived"]["day_of_week"]` is `now.strftime("%A")` on a UTC
clock (context_engine.py:460) and reaches the prompt frame at prompt_builder.py:1995 and :2007
[mechanism]. Between 17:00 ET and 20:00 ET it names the day that has just ended, and on Sunday
evening it names Sunday for a session that belongs to Monday. `CalendarFacts.weekday` is the
trading-date weekday and is the value the rules read; the frame's field is left as it is.

**What is deliberately absent.** No month-end, quarter-end or day-after-opex flag (nothing measured
supports one). No quad-witching flag: the ES quarterly is already `next_monthly.kind = QUARTERLY`
with its share stated, which is the measurable content of "quad witching". No binary
`expiration_today`: the settled finding is that GC has a same-day expiration on 92.9% of weekdays
before 17:30Z, so the flag is true nearly every day and says nothing; the front block's standing
replaces it. No Monday/Wednesday/Friday flag (prohibited). No dealer-sign field (unobservable).
No charm field (B4: not per-expiration, and none on gold).

**B3, and it is two quantities rather than three copies of one.** Of the three sites the brief
lists, two describe different things. `signal_capture.py:34-35` (09:30 to 16:00 ET) and the prompt
prose at `prompt_builder.py:134` and `:142` are the **equity cash session**. `cboe_feed.py:63-64`
(09:30 to 16:15 ET) is the **index options trading session**, which closes 15 minutes after cash;
the poll window at :66-67 pads it by 15 minutes each side [mechanism]. So the decision is: the
product spec carries both, named apart. `MarketHoursSpec` (products/base.py:21-41) gains the cash
session (open, close, early-close close, all ET), and the options spec carries the options session
and the settlement time. GC already has the settlement half: `resolve_expiry_datetime` defaults to
`local_time="12:30"`, `tz_name="America/Chicago"` (base.py:257-269) [mechanism], which is the OG
termination and matches the 17:30Z boundary the tape study used. ES and NQ get 16:00 ET for
PM-settled series and 09:30 ET for the AM-settled third-Friday SPX series once the root question is
answered. The three existing sites then read the spec; the poll window keeps its padding but
derives it. That migration is its own change because the poll window has the largest blast radius
of anything here (it decides when NQ's options dimension is dark).

**Cost.** One dataclass, a few fields on two specs, and the anchor-capture logic from Q1. The
weekday correction changes no prompt.

**Rejected.**

- *A fifth session label for the cash session.* The four killzone bands are what every downstream
  reader already switches on; `in_cash_session` is a boolean beside them, not a competitor.
- *Deriving the trading date from `context["session"]`.* The bands are UTC and the trading date is
  ET; the ET rule is one line and already the convention in `scheduler._is_trading_date` (:87-95).
- *Putting the settlement time on the chain quote.* The CBOE feed stamps `expiry_dt` at midnight UTC
  of the expiration date (cboe_feed.py:330-335) and the engine prunes on a date difference
  (`dte < 0`, engine.py:474) [mechanism], so the chain cannot see settlement. The calendar rule can,
  which is why it owns the time.

### Q3. Which rules, and what each does to the directive

**Decision.** In the first version exactly one calendar rule changes the directive's text and none
changes its arithmetic; the rest are digest lines and logged proposals. This is the shape the
settled findings force: of eighteen, the positive ones are a single GC Friday prior on 17 Fridays
and a GC expiry-day quietness ratio (0.86 volatility, 0.74 range), and everything else is a
prohibition or a null. A rule set that moved `conviction` on that evidence would be the brain's
overconfidence rebuilt in code.

The rules, all predicates over `CalendarFacts`, all product-agnostic:

- **C1 Settlement caution.** When `front.settles_in_min` is in (0, 60] and the front standing is
  HEAVY or TYPICAL, the digest gains a line of the exact shape the existing print caution has
  (`_build_digest`, mech_directive.py:1064-1074, fires at `minutes_until <= 60`) [mechanism]:
  "front expiration settles in N min, block STANDING versus the last 20 sessions". It is text only,
  like the print caution. It is the one rule that touches the directive, and it touches
  `digest_text` alone.
- **C2 Front block standing.** Every cycle during the cash session, one digest line stating the
  anchored front block, its standing and the baseline count, or "standing UNKNOWN (n sessions)" when
  the guard leaves fewer than 10. No effect on any field.
- **C3 Holiday and early close.** When `holiday` is set or `early_close` is true, one digest line,
  and C1's window is measured to the early close instead of the settlement time. No arithmetic.
- **C4 GC Friday prior, logged only.** When `weekday == Friday` and the product's expiry-day
  quietness ratio is on record (GC today), the rule computes what it would do, which is cap
  `conviction` at MODERATE after settlement on a HEAVY day, and writes that as a **proposal** into
  the shadow row (Q5) without applying it. The other leg may argue for applying it now; I would
  not, on 17 Fridays, until the shadow rows show the capped cycles would have done better.

**What is not a mech rule at all: the settled block in the chain.** I expected to propose a rule
suspending R5 (options fade, mech_directive.py:539-559) and the wall-derived invalidation when the
chain still carries a block that has settled. The measurement says the window is real but belongs
to the engine. On 2026-09-03 the ES chain carried the 09-03 block at 20:15Z (117 rows, 51,332 OI),
15 minutes after PM settlement, and the next snapshot was at 00:35Z with the block gone [measured];
GC carried its 09-03 block at 17:30:35Z, 35 seconds after termination, and not at 18:00Z
[measured]. So the vendor and the bridge both drop the block within one poll, but ES has no poll
between 20:15Z and 00:35Z on a normal day, so every mech cycle from 16:15 ET to 20:35 ET reads
walls computed with a settled block in them. The fix is that the engine rebuilds its snapshot from
`_latest_chain` without the block at the block's settlement time, keyed on the calendar's
`settles_at` from Q2, so no consumer ever sees settled gamma. That is a correctness change in the
engine, product-agnostic, costing one recompute per settlement (the same `_calculate_from_chain`
pass, milliseconds). A mech rule suppressing R5 would paper over a wrong snapshot that every other
reader of the snapshot also gets.

**Cost.** C1 to C3 are string work and one comparison each. C4 is a logged column. The engine
rebuild is a timer and a filtered recompute.

**Rejected.**

- *Any rule moving `bias`, `primary_p` or `conviction` in v1.* No settled finding supports a
  directional or a confidence effect; pinning is untested here and dealer sign is unobservable.
- *An OI-share rule ("0DTE is X% of OI, expect Y").* Prohibited, and the 96% volume-share
  measurement shows why a share can be structural rather than informative.
- *A weekday rule beyond the GC Friday proposal.* Settled: no weekday structure.
- *A charm or vanna rule.* B4, and the WP7c guard makes those chain-level and ES/NQ-only
  (engine.py:938-944).
- *Suspending R5 after settlement from inside the mech.* Replaced by the engine fix above; a
  suppression rule would leave the ladder, the prompt and the dashboard reading the same stale
  walls.

## Premises

(table appended after Q6)

## Disagreements with the brief

(appended after Q6)

## What would change each decision

(appended at close)

## What I would not build

(appended at close)

# GEX LADDER dark buckets: NQ 1DTE and GC MONTHLY (2026-08-24)

Operator report: on the OPTIONS page the `1DTE` tab is empty for NQ and the `MONTHLY` tab is empty
for GC. Both render an em dash in the ladder body and in NET GEX / GROSS / P/C.

The two have different causes and only one of them is a defect.

- **NQ 1DTE: not a defect.** The panel is showing Friday's snapshot, and on any Friday snapshot
  DTE==1 is Saturday, which nothing expires on. Every product does this. It clears on its own when
  NQ's poll window opens.
- **GC MONTHLY: a defect, live since 2026-08-04.** Monthly option discovery derives its OG codes
  from the resolved *futures* contract and only walks forward, so after GC rolled to `GCZ6` the only
  codes it asks the bridge for are `OGZ6` and `OGG7`, at 92 and 155 days to expiry against a 75-day
  cap. Both are pruned, no monthly quote ever reaches the chain, and the nearest listed monthly gold
  chain is unreachable. Not applied: the fix changes what the live feed subscribes to.

---

## The rendering rule both symptoms pass through

`_compute_buckets` (`src/booksmart/options/engine.py:1070-1104`) builds five overlapping views and
**omits an empty bucket entirely**. `serialize_options_ladder`
(`src/booksmart/websocket/serializers.py:902-943`) keeps engine-omitted buckets absent, and
`GexLadderModule` (`frontend/src/features/options/modules/GexLadderModule.tsx:36-68`) renders an em
dash for a missing key. So a dark tab always means "the bucket predicate matched zero quotes at the
last poll". The predicates:

| bucket | predicate | source |
| --- | --- | --- |
| `0dte` | `_bucket_dte(q.expiration, now) == 0` | `engine.py:1071` |
| `1dte` | `_bucket_dte(q.expiration, now) == 1` | `engine.py:1072` |
| `weekly` | `q.is_weekly` | `engine.py:1073` |
| `monthly` | `not q.is_weekly` | `engine.py:1074` |
| `all` | everything | `engine.py:1075` |

`_bucket_dte` is a calendar-date diff (`engine.py:1022-1032`), so `1dte` means "expires on the next
calendar day", not "the next expiry".

## Probe

One query answers which buckets the engine actually produced, because `bucket_metrics` on
`options_snapshots` is the persisted form of the same dict the ladder serializes
(`engine.py:365`).

```sql
WITH latest AS (
  SELECT DISTINCT ON (symbol) symbol, fetched_at, provider, bucket_metrics
  FROM booksmart_data.options_snapshots ORDER BY symbol, fetched_at DESC
)
SELECT symbol, provider, fetched_at, k AS bucket,
       (bucket_metrics->k->>'quote_count') AS quote_count
FROM latest, LATERAL jsonb_object_keys(bucket_metrics) k ORDER BY symbol, k;
```

Run 2026-08-24 09:47Z:

| symbol | provider | fetched_at (UTC) | buckets present | absent |
| --- | --- | --- | --- | --- |
| ES | cboe | 2026-08-24 09:28:52 | 0dte 212, 1dte 227, weekly 4649, monthly 492, all 5141 | none |
| GC | nats | 2026-08-24 09:30:28 | 0dte 160, 1dte 160, weekly 640, all 640 | **monthly** |
| NQ | cboe | **2026-08-21 16:40:10** | 0dte 475, weekly 4860, monthly 755, all 5615 | **1dte** |

ES is the control and carries all five. The frontend is faithful in both cases: the buckets really
are absent.

---

## NQ 1DTE

**Two facts, and the second is the whole answer.**

NQ's latest snapshot is from Friday 2026-08-21 16:40Z, 65 hours old. That is what "SNAP AGE 3903m"
on the strip reports. NQ's CBOE feed is `rth_only=True` (`src/booksmart/products/nq.py:86`), which
gates polling to 09:15-16:30 ET (`_POLL_OPEN` / `_POLL_CLOSE`,
`src/booksmart/options/feeds/cboe_feed.py:66-67`, `:184-191`). The screenshot was taken at 05:44 ET,
outside the window, so the page is serving the last stored snapshot. ES polls through because its
spec is `rth_only=False` (`src/booksmart/products/es.py:88`).

Inside that Friday snapshot there is no DTE==1 expiry at all:

| symbol | snapshot date | expiries by DTE |
| --- | --- | --- |
| NQ | 2026-08-21 (Fri) | 0 (08-21), **3** (Mon 08-24), 4, 5, 6, 7, 10, 11, ... |
| ES | 2026-08-24 (Mon) | 0 (08-24), **1** (Tue 08-25), 2, 3, 4, 7, 8, ... |

DTE 1 and 2 from a Friday are Saturday and Sunday. Nothing expires then, so `1dte` is empty by
construction.

**The control confirms it is a calendar property, not an NQ bug.** Over the last 14 days, `1dte`
went missing on exactly two days for **all three products**, and both are Fridays:

| symbol | days with polls | days missing `1dte` |
| --- | --- | --- |
| ES | 13 | 2026-08-14 (Fri), 2026-08-21 (Fri) |
| GC | 13 | 2026-08-14 (Fri), 2026-08-21 (Fri) |
| NQ | 9 | 2026-08-14 (Fri), 2026-08-21 (Fri) |

**Prediction, falsifiable:** NQ's window reopens at 09:15 ET (13:15Z). The stored Friday chain
already lists 2026-08-25, which is DTE 1 from Monday, so the first poll after 13:15Z produces a
`1dte` bucket and the tab fills. No change needed.

### Adjacent, not the same thing

NQ polled four times on Friday and then stopped 3h50m before its window closed: 09:19, 11:20, 12:00,
12:40 ET, against a 10-minute configured cadence (`nq-draft.yaml:119`). Roughly 12 snapshots of
Friday afternoon options data are missing. This does not affect the 1DTE answer either way, since
1DTE was empty for the whole session, but it is a real gap in NQ's options coverage and is not
diagnosed here.

#### Diagnosed 2026-08-24, and the paragraph above is wrong in three places

Kept as written so the correction is legible. Every number below is measured.

**It is not NQ-specific.** The control kills it. On the same Friday, ES stopped at **10:49 ET**,
almost two hours *earlier* than NQ, after a metronomic 20-minute series from 00:06; GC ran on to
16:58. ES and NQ are separate containers on the same provider, GC is neither, so "the CBOE feed" and
"the NQ container" are both too small to hold the fact.

**It is not Friday-specific.** On Wednesday 2026-08-19 ES stopped at 08:25, GC at 09:25, and NQ never
started. On Thursday 2026-08-20 NQ ran 09:56 to 11:56 and ES began at 10:06. Fridays are not where
this lives.

**The cadence is not 10 minutes and NQ is not running at 40.** `OPTIONS_FETCH_INTERVAL_MIN=20` is set
in all three containers, read from inside each process, and `main.py:2830-2840` gives env precedence
over the template pin, so the template's 10 never applies. Over 20 days NQ's modal inter-snapshot gap
is **20 minutes with 104 occurrences**, against 4 gaps of 40; ES is 20 minutes with 525. The
"40-minute cadence" in the first draft came from averaging across days that contained outages, on a
Friday with four samples.

**Overrun-and-skip is refuted.** The scheduler runs `max_instances: 1` with a 60-second misfire grace
(`core/scheduler.py:39-46`), so a run longer than its interval would silently halve the rate, which
fits a 2x gap exactly. It is not what happens: `options.pipeline_duration_ms` for NQ is p50 263 ms,
p95 6.2 s, max 8.1 s, three orders of magnitude short of 20 minutes. ES tops out at 22.2 s. There are
also zero `Scheduled job missed` lines in 8h43m of ES log.

**What is actually left** is whole-day and half-day loss arriving on all three products at once. That
is the stack availability problem, not the options path, and it should not be filed as an options
defect. One thing worth carrying to whoever picks it up: `069242a` (D290, the bounded-buffer wedge
fix) is **already in the running image**, built 2026-08-22T09:48Z, so whatever causes these blocks
survived it.

A loose end closed on the way past: NQ's `options.pipeline_duration_ms` stops at 2026-08-22 09:48:18Z
while ES's and GC's stay current. That is not a bug. It is the image build timestamp, to the second.

---

## GC MONTHLY

**Root cause.** `NatsOptionsFeed._candidate_option_contracts`
(`src/booksmart/options/feeds/nats_options_feed.py:1093-1131`) builds the monthly OG codes from the
**resolved underlying futures contract** and its next chain contract:

```python
contract_symbol = self._resolve_underlying_contract()   # ActiveInstrumentProvider -> "GCZ6"
first = calendar.get_contract(month_code, year)         # GCZ6
contracts = [first, calendar.get_next_contract(first)]  # [GCZ6, GCG7]
code = "OG" + contract.symbol[2:]                       # -> ["OGZ6", "OGG7"]
```

Those two codes are the only monthly search terms sent to the bridge in the `list_options` command
(`:1250-1261`). Measured in the bridge log, 2026-08-23T22:00Z:

```
22:00:02.545 rithmic.symbol_search_request search_text=OGZ6 product_code= corr=search-1
22:00:08.955 rithmic.symbol_search_request search_text=OGG7 product_code= corr=search-2
22:00:11.201 rithmic.symbol_search_request search_text=OG1  product_code=OG1  corr=search-4
... 24 more weekly product searches ...
```

Both monthly codes are far outside the DTE cap:

| OG code | contract month | termination | DTE on 2026-08-24 | cap (`max_days_to_expiry`) | outcome |
| --- | --- | --- | --- | --- | --- |
| OGZ6 | Dec 2026 | 2026-11-24 | 92 | 75 | pruned |
| OGG7 | Feb 2027 | 2027-01-26 | 155 | 75 | pruned |
| OGU6 | Sep 2026 | 2026-08-26 | 2 | 75 | never asked for |
| OGV6 | Oct 2026 | 2026-09-24 | 31 | 75 | never asked for |

The cap is applied twice, once by the bridge before it serialises the reply and once by
`_filter_discovered_options` (`:1062-1075`), so nothing monthly survives. Every GC quote that
reaches the engine is a 5-character weekly root, `is_weekly` is `True` for all of them
(`options/feeds/config.py:384`), and `monthly = not q.is_weekly` matches zero. Today's GC chain is
four weekly expiries of 160 quotes each: Mon 08-24, Tue 08-25, Thu 08-27, Fri 08-28.

**The derivation only walks forward.** `GCV6` (October futures) is a back month relative to `GCZ6`,
so `OGV6` is unreachable however long it stays listed, and `OGU6` is a serial month, which the
method's own docstring puts out of scope (`:1105-1106`).

**When it broke, and it is not a theory.** GC's monthly bucket was present on 971 of 1554 polls and
last appeared on **2026-08-03 23:33:49Z**. The expiries in that last good snapshot:

| expiry | DTE | quotes | what it is |
| --- | --- | --- | --- |
| 08-04 .. 08-17 | 1-14 | 32-160 | weeklies |
| **2026-09-24** | **52** | **160** | **OGV6, the October monthly** |

2026-09-24 is exactly the CME termination for OGV6 (4th-last business day of September is Friday
09-25, and the Friday rule walks back to Thursday 09-24), which independently identifies that
expiry as the monthly chain rather than a weekly. It was inside the 75-day cap at DTE 52. GC futures
then rolled to `GCZ6`, the candidate pair became `[OGZ6, OGG7]`, and the next full re-discovery
dropped OGV6 with nothing to replace it.

**It half-heals on its own, and that is not a fix.** OGZ6 comes inside the 75-day cap around
2026-09-10, so the monthly tab lights up again then, showing a chain 75 days out rather than the
near-dated gamma. The same gap reopens on the next roll.

### Applied on 2026-08-24

The operator went with Option A, the option this session recommended. Recorded as **D379**, and per
D298 the recommendation stays this session's rather than becoming the operator's decision.

Three commits, red before green:

| commit | what |
| --- | --- |
| `fa9b84df` | red: 8 assertions on the OG termination rule and the candidate walk, all failing |
| `f42a6ab1` | red: 2 more, for the missing symbology wire found while building the first |
| `9aef4d1d` | green: the calendar rule, the symbology walk, and the factory wire |

**The plan as written would have shipped inert, and that is the finding worth carrying.** Option A
rested on the `getattr` hook at `_candidate_option_contracts:1108`, which reads `self._symbology`.
On the GC path there is no symbology to read: `factory.py:111-115` built the feed with no
`symbology` argument, so `self._symbology` was `None` and the hook would have found nothing however
the method was written. Measured before the fix, not inferred - `feed._symbology` printed `None`
against a feed built through the real factory. `main.py:2878` already resolves the arm and threads
`options_spec` into `initialize_options_feed`, and both the CBOE branch and the UOA tap use it; only
the rithmic branch dropped it. The fix threads it there too and defaults to `GCOptionSymbology()`,
since GC is the only arm that reaches that branch.

This is the same shape as the diligence half of D298: the property the recommendation turned on was
whether the hook could see the method, and that was verified for the equity path and assumed for
GC's.

**What shipped, in three places.**

1. `GCContractCalendar.calculate_option_expiry` - the 4th-to-last business day of the month before
   the contract month, walked back one business day off a Friday or the day before a holiday. It
   sits beside `calculate_expiry`, which is the 3rd-to-last **futures** rule and one business day
   out as a substitute (2026-11-25 against 2026-11-24 for December).
2. `GCOptionSymbology.candidate_monthly_contracts` - the first two calendar months whose termination
   is on or after today. The walk is over calendar months, which is what reaches the serials.
3. `_create_nats_options_feed` - threads the arm's symbology into the feed.

The no-hook fallback derivation is deliberately **kept**. It is reachable by any symbology that
implements no such method, and deleting substantial logic that is not this session's is a STOP
condition. Two docstrings the change made false were corrected in place: the feed's "serial-month OG
codes are out of scope for now" and the equity symbology's "GC's symbology has no such method".

**Verification.** Full suite 6409 passed, 27 skipped. Ruff clean on all five touched files. Eight
mutants, eight kills, no survivors, run in a detached worktree so the shared tree never went red:
4th-last to 3rd-last, the Friday clause disabled, the pre-holiday clause deleted, the walk-back loop
deleted, `>=` to `>` on the termination day, the walk restricted to GC futures months, the factory
wire removed, and the threaded spec symbology ignored. Four are killed by exactly one test each.

**It is not live.** This is Python, so it ships on an image rebuild plus `scripts/deploy.ps1` and
does nothing until then. It is not a `config/` or `skills/` bind mount, not `frontend/dist`, and not
`.env.prod`.

**Both of the things this section left open are now closed, 2026-08-24.**

**Serial-month OG chains exist.** Asked of the plant rather than inferred: one `list_options` per
code, sent sequentially with a `PROBE`-prefixed `underlying` so the reply subject
(`rithmic.options.discovered.{underlying}.{exchange}`, `CommandListener.cs:407`) could not collide
with the live feed's, and with no spot, band or DTE filter, so a zero would mean "not listed" rather
than "pruned".

| code | month | listed? | plant `expiration` | `calculate_option_expiry` | DTE | instruments |
|---|---|---|---|---|---|---|
| OGU6 | Sep, **serial** | yes | 20260826 | 2026-08-26 | 2 | 1546 |
| OGV6 | Oct | yes | 20260924 | 2026-09-24 | 31 | 1458 |
| OGX6 | Nov, **serial** | yes | 20261027 | 2026-10-27 | 64 | 1394 |
| OGZ6 | Dec | yes | 20261124 | 2026-11-24 | 92 | 1956 |

Both serial months are listed, so the walk over calendar months is right and the walk over GC futures
months was the bug. The right-hand columns are the larger result: four expirations from the exchange,
four matches, including the Friday walk-back (OGV6, off Fri 09-25) and the two months that need no
walk. That is an independent check of the termination rule against a source no test touches, and it
covers OGX6, which no stored chain ever exercised.

**And the bucket predicate is a root-family test, not a DTE one.** `options/engine.py:1074` is
`"monthly": lambda q: not q.is_weekly`, so OGU6 at DTE 2 lands in `monthly` alongside OGV6 rather than
falling into `weekly`. The relight is measured rather than assumed.

The NQ polling gap is diagnosed above, under "Adjacent, not the same thing". It is not an options
defect.

### The options as they stood before the ruling

**Option A, recommended: give GC's symbology a `candidate_monthly_contracts`.** The hook already
exists, `_candidate_option_contracts:1108` looks it up with `getattr` and falls back to the OG
derivation only when it is absent, so no call site changes. ES and NQ already take this path
(`products/base.py:380-404`), and its docstring names this exact failure for equities: "a naive
root+contract-month emission would emit ESU6/ESZ6 and skip the serials". GC needs the same walk over
**option** terminations rather than futures contracts: for each of the next twelve calendar months,
emit `OG{month_code}{year_digit}` when its termination is on or after today, keep the first two.
The termination is the 4th-to-last business day of the prior month, walked back one business day when
that lands on a Friday or the day before a holiday.
`ContractCalendar._nth_to_last_business_day` (`core/contract_calendar.py:134`) already does the
counting; GC's `calculate_expiry` (`:525`) is the 3rd-to-last futures rule and must not be reused
for this. On today's date this emits `["OGU6", "OGV6"]` at DTE 2 and 31.

**Option B, cheapest: raise `max_days_to_expiry` in `config/gc-default.yaml:103` from 75 to about
100.** One line, admits OGZ6 today. It is a stopgap in the sense `AGENTS.md` forbids by default: it
does not reach OGU6 or OGV6, it gives the trader a December chain instead of the near-dated one, and
it breaks again on the next roll with a larger gap. `config/` is a live bind mount, so this edit is
inside the running containers as soon as it is written, and the value is read once and cached, which
means already-running processes keep 75 until they restart.

**The test that pins Option A**, red first, as a unit test on the symbology with no feed and no
bridge: with the resolved contract set to `GCZ6` and today set to 2026-08-24, assert the candidate
codes are `["OGU6", "OGV6"]`. Against the current code that returns `["OGZ6", "OGG7"]` and fails.
Add a second case at a date after OGU6 terminates to pin that the walk advances, and a third pinning
the Friday walk-back, since 2026-09-25 falling on a Friday is what makes OGV6 terminate on 09-24 and
an off-by-one there is invisible in the first case. Then mutate: change the walk to start at the
resolved futures month and confirm the first case is what goes red.

---

## Ruled out

Keeping these so the next session does not re-open them.

| hypothesis | killed by |
| --- | --- |
| The frontend drops or mis-keys a bucket it received | `bucket_metrics` in the DB has the same keys absent; the serializer and the module both follow the absent-key rule |
| `_bucket_dte` has an off-by-one, so `1dte` never matches | ES and NQ both produce `1dte` on every non-Friday; the miss is exactly the two Fridays |
| NQ's 1DTE is broken in a way ES's is not | identical Friday-only pattern on ES, GC and NQ |
| GC's symbol parser misclassifies monthly OG roots as weekly | a misparse would still leave the quotes in `all` under some expiry; the OGU6 termination date 2026-08-26 carries **zero** quotes, and the bridge log shows the monthly search was never issued for it |
| GC monthly is empty because no near-dated monthly gold chain is listed | the system itself carried OGV6, 160 quotes at expiry 2026-09-24, as recently as 2026-08-03 |
| The GC container has a stale image or an inert config edit | measured from inside the running container: `RithmicOptionsConfig()` returns `max_days_to_expiry=75`, `option_products=['OG']`, and `ActiveInstrumentProvider.from_env().get_symbol()` returns `GCZ6` |

## Commands

```powershell
# bucket presence per symbol, latest snapshot
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "..."

# history: when the monthly bucket was last produced
#   -> GC last_monthly 2026-08-03 23:33:49Z, 971/1554 polls; ES 1124/1124; NQ 273/273

# resolved config and active contract, from inside the running GC container
docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.options.feeds.config import RithmicOptionsConfig; c=RithmicOptionsConfig(); print(c.max_days_to_expiry, c.option_products)"
docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.core.active_instrument import ActiveInstrumentProvider as P; print(P.from_env().get_symbol())"

# which monthly codes the bridge was actually asked to search
cmd /c "docker logs --since 60h --timestamps booksmart-rithmic-bridge-1 > bridge.txt 2>&1"
Select-String -Path bridge.txt -Pattern 'symbol_search_request'
```

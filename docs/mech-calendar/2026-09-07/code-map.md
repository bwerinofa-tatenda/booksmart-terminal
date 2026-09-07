# Code map: mech calendar, expiration and DTE awareness

Commit under review: `eb467ec0cf6ce7e1ad10911893e88be2d7acb2e2`. All `file:line` citations below
resolve against this sha with `git show eb467ec0cf6ce7e1ad10911893e88be2d7acb2e2:<path>`. Line
numbers are anchored on identifiers found by `Grep`; any that have drifted from the brief's own
numbers are corrected in place with the drift noted.

Written incrementally, section by section, so an interruption leaves a recoverable file.

Status: COMPLETE. All 8 mapping items plus Design constraints written. Verified against current
HEAD `81c10ccc10345d0925201f35717fae11e71909d4`: two commits landed on this working tree after the
sha above was recorded, both touching only `tasks/` and `docs/signal-review/`, so every `file:line`
citation below is unaffected.

## 1. Options engine expirations

**`is_weekly`, per feed.**

- GC (Rithmic wire), `src/booksmart/options/feeds/config.py:365` (brief said `~360-370`, holds):
  `parse_option_symbol` sets `is_weekly = len(root_token) == 5` for the spaced live form (a
  5-character first token, e.g. `G1RM6`, is a weekly root; the 4-char `OGQ6` form is monthly). This
  is a property of the wire symbol's root length, not a calendar computation. The dataclass field is
  `OptionQuote.is_weekly` (`src/booksmart/options/types.py:43`, doc at `:26`), populated at
  `src/booksmart/options/feeds/nats_options_feed.py:1628` and `:1710` from `parsed["is_weekly"]`
  (measured).
- ES/NQ (CBOE-translated), `src/booksmart/options/feeds/cboe_feed.py:372-374`: `_is_weekly` is
  `expiry_date != get_third_friday(expiry_date.year, expiry_date.month)`, computed directly from the
  leg's own real expiry date (measured). Set on the quote at `cboe_feed.py:291`.
- ES/NQ (RTH futures-options symbol parser, unused by the live CBOE path but present),
  `src/booksmart/products/base.py:378-395`: `is_weekly = product in self._weekly` from the root set
  passed to the parser's constructor; this is the CME futures-options symbol form (`EW`, `E1A`, `QN3`
  style), separate from the CBOE index-chain path (observed; not confirmed as dead-or-live wiring,
  out of scope for this leg).

**GC weekly root labels on the wire**, `src/booksmart/options/feeds/config.py:29-55`
(`DEFAULT_GC_WEEKLY_OPTION_PRODUCTS`): `OG1`-`OG5` (Friday family) plus `G{1-5}{M,T,W,R}` (25 codes
total: Monday/Tuesday/Wednesday/Thursday families for weeks 1-5). The brief's `G1W`, `G1T`, `G5M` are
all present in this list; `G1R` (Thursday) too. Weekday mapping at `config.py:140`:
`_WEEKLY_WEEKDAY = {"M": 0, "T": 1, "W": 2, "R": 3}` (Mon/Tue/Wed/Thu), and `OG{w}` (no day letter)
always expires Friday (`config.py:143-153`, `_weekly_expiry_weekday`, returns 4 for any `OG`-prefixed
product). Overridable via `RITHMIC_WEEKLY_OPTION_PRODUCTS` (comment at `config.py:28`).

**Do expiration dates arrive on the wire, or are they computed?** Both, with the wire preferred
(measured). `nats_options_feed.py:1550-1566` (`_resolve_expiry`): checks `self._expiry_by_root` first
(a dict seeded from real Rithmic discovery data), and only falls back to
`resolve_option_expiry_datetime` (a pure calendar computation) when the specific contract-month root
was never discovered. `_populate_expiry_map` (`nats_options_feed.py:1307-1324`) fills
`_expiry_by_root[root] = expiry_datetime_utc(exp_date, ...)` from `instr.get("expiration")`, an 8-digit
`YYYYMMDD` string returned by the bridge's `list_options` command (`nats_options_feed.py:1253-1264`,
`action: "list_options"`) - a real Rithmic-reported termination date, not a derived one. The computed
fallback (`options/feeds/config.py:128-181`) is exact rather than a heuristic: monthly uses
`get_third_friday`, weekly uses `weekly_expiry_date` (the nth-week occurrence of the family's weekday,
docstring explicitly disclaims "never the blanket third-Friday heuristic that mis-dated every weekly
family" - `nats_options_feed.py:1554-1556`). For CBOE (ES/NQ), the expiry date is a field on each
leg from the vendor chain itself (`cboe_feed.py:291`, `leg["expiry_date"]`), i.e. arrives on the wire
directly, no computation.

**`_compute_buckets`**, `src/booksmart/options/engine.py:995-1052` (brief's line range holds
exactly). Builds five OVERLAPPING views (not a partition) keyed by predicate: `0dte` (calendar DTE
== 0), `1dte` (DTE == 1), `weekly` (`q.is_weekly`), `monthly` (`not q.is_weekly`), `all` (every
quote). An empty bucket is omitted from the dict entirely - the absent `0dte` key IS the
no-0DTE-expiration-today signal every downstream consumer relies on (docstring, `:1006-1007`). Each
present bucket carries `{"snapshot": ..., "hedging": self._compute_hedging_pressure(snapshot),
"quote_count": len(subset)}` (`:1047-1051`). `_bucket_dte` (`:978-988`) is a calendar-date diff
(`expiration.date() - ref.date()).days`), not a timedelta-floor, so a 0DTE contract stays DTE==0 all
day regardless of intraday time.

**Any per-expiration GEX total (by expiration date, not by the five buckets)?** No such thing exists
anywhere in the codebase (measured): `grep -rn "by_expiration\|gex_by_expiry\|per_expiration\|
expiration_gex\|gamma_by_expir" src/` returns zero hits repo-wide. The accumulation in
`_calculate_from_chain` (`engine.py:437-448`, matches the brief's `:461-510` region closely - actual
strike-accumulation dicts start at `:440`) is explicitly **by strike, summed across expirations**:
`call_gex_by_strike: dict[float, float]` and `put_gex_by_strike: dict[float, float]`
(`engine.py:440-441`), with the comment "GC lists overlapping weekly + monthly strikes, so the wall
is the strike whose GEX SUMS largest" (`:437-439`). There is no dict keyed on expiration date anywhere
in the GEX pipeline. A per-expiration GEX total (needed for "how much gamma is expiring when") would
be new code; the five DTE/weekly/monthly buckets are the closest existing shape and each bucket
already computes a `total_gex` inside its own `snapshot` (so a per-expiration total is the same
`_calculate_from_chain` call, re-keyed by a specific expiration date instead of a DTE-range predicate
or the `is_weekly` boolean - the calculation primitive already exists, only the grouping key does not).

**The `hedging` dict** (`_compute_hedging_pressure`, `engine.py:798-946`, matches brief exactly):
keys are `score`, `direction` (`STRONG_BULLISH`/`BULLISH`/`NEUTRAL`/`BEARISH`/`STRONG_BEARISH`),
`regime` (`MEAN_REVERSION`/`MOMENTUM`, sign of net GEX), `regime_intensity`, `gex_regime_score`,
`wall_gravity`, `zero_gamma_score`, `pc_trend_score`, `oi_shift_score`, `oi_coverage`, `gex_basis`
(`"oi"` or `"volume_fallback"`), `call_wall_strike`, `put_wall_strike`, `narrative` (a prose string),
plus `zero_delta`/`net_vanna`/`net_charm` when the snapshot carries WP7c dealer-flow keys
(`:941-944`, ES/NQ CBOE snapshots only per the comment at `:938-940`). Direction is a composite of
four weighted components (wall gravity 35%, zero-gamma distance 25%, P/C trend 25%, OI-shift 15%);
the GEX sign/regime is emitted but NOT weighted into direction (`:801-811`).

**The `0dte` view and `options_0dte` context key.** The engine's `buckets["0dte"]` entry (from
`_compute_buckets`) is carried inside the hedging-pressure payload. `context_engine.py:487-514`
(`_build_options_0dte`, brief cited none, matches by grep) extracts it into a flat dict on
`context["options_0dte"]` (set at `context_engine.py:236-238`): `spot_price`, `call_wall_strike`,
`put_wall_strike`, `zero_gamma`, `zero_gamma_status`, `total_gex`, `hedging_score`,
`hedging_direction`, `regime`, `timestamp`. **No expiration date field** is present on
`options_0dte` (observed) - a consumer knows there IS a 0DTE expiration today (the key's mere
presence, since `_build_options_0dte` returns `None` when the bucket is absent) but not which
calendar date it is, because the bucket's own snapshot carries no expiration field either (buckets
are filtered subsets of quotes, not a distinguished expiration record). `options_0dte` is consumed
by the options specialist's payload allowlist (`ai/specialists/registry.py:281`) and rendered as a
sub-block in the prompt (`prompt_builder.py:1802-1804`, `_format_options_0dte_subblock` at `:2063`).

## 2. The persisted chain, measured

Docker is up (all eight containers, `booksmart-timescaledb-1` healthy). SQL run from PowerShell
via `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d
booksmart`, never Bash.

**Tables** (measured):

```sql
select table_schema, table_name from information_schema.tables where table_name ilike '%option%';
```

Returns three non-system tables: `public.options_trades` (raw prints, `symbol`, `underlying`,
`exchange`, `price`, `volume`, `aggressor`, `trade_id`), `booksmart_data.options_snapshots` (one row
per computed snapshot: `symbol`, `provider`, `fetched_at`, `spot_price`, `total_gex_oi`,
`total_gex_vol`, `zero_gamma_strike`, `call_wall_strike`/`call_wall_gex`,
`put_wall_strike`/`put_wall_gex`, `pc_ratio`, `top_5_gex` jsonb, `bucket_metrics` jsonb,
`total_gex_weighted`, `gross_gex`, `gex_basis`, `oi_coverage`, `spot_source`), and
`booksmart_data.options_strike_data` (per-strike rows FK'd to a snapshot: `strike`, `expiration`
(text), `option_type`, `bid`, `ask`, `volume`, `open_interest`, `delta`, `gamma`, `iv`, `gex_oi`,
`gex_vol`, `oi_change_1d`, `vol_change_20m`). **`options_strike_data.expiration` is the field that
matters here**: it is the per-quote expiration text carried straight from `OptionQuote.expiration`,
persisted per strike, so an expiration-keyed GEX total is a `GROUP BY expiration` over already-stored
rows, needing no new engine code (measured; corroborates the item-1 finding that the live engine
computes no such total but the persistence layer already carries the grouping key).

`bucket_metrics` (jsonb on `options_snapshots`) is the persisted form of `_compute_buckets`'s output
verbatim: keys observed on GC's latest row were exactly `all`, `monthly`, `weekly` (no `0dte`/`1dte`
present, because that snapshot's nearest expiration was 4 days out) - this confirms in the database
what the code says about the absent-key-means-no-0DTE-today contract (`engine.py:1006-1007`).

**Latest snapshot per product** (measured, `select symbol, max(id), max(fetched_at) from
booksmart_data.options_snapshots group by symbol`):

| symbol | provider | latest snapshot id | latest fetched_at (UTC) |
|---|---|---|---|
| ES | cboe | 4381 | 2026-09-04 19:08:51 |
| GC | nats | 4385 | 2026-09-04 20:49:53 |
| NQ | cboe | 4376 | 2026-09-04 17:26:48 |

All three are three days stale against today (2026-09-07, a US holiday per the task premise, so a
thin or absent Sunday-into-Monday-holiday tape is expected, not a fault - Sept 4 was the last full
trading session before the long weekend).

**GC (snapshot 4385), per-expiration** (measured,
`select expiration, count(*), sum(open_interest), sum(gex_oi), sum(gex_vol), sum(gamma) from
booksmart_data.options_strike_data where snapshot_id = 4385 group by expiration order by
expiration`):

| expiration (UTC) | weekday | quotes | total OI | sum gex_oi | sum gex_vol |
|---|---|---|---|---|---|
| 2026-09-08 17:30 | Tue | 160 | 4,427 | 106,012,577 | 88,784,916 |
| 2026-09-09 17:30 | Wed | 160 | 2,121 | 62,983,356 | 24,572,312 |
| 2026-09-10 17:30 | Thu | 160 | 2,288 | 27,451,256 | -181,204 |
| 2026-09-11 17:30 | Fri | 32 | 4,711 | -4,516,564 | 42,337,510 |
| 2026-09-14 17:30 | Mon | 32 | 2,337 | 36,245,499 | 7,367,454 |
| 2026-09-15 17:30 | Tue | 32 | 1,279 | 20,631,130 | 9,565,863 |
| 2026-09-16 17:30 | Wed | 32 | 2,698 | 11,648,326 | 9,674,377 |
| 2026-09-17 17:30 | Thu | 32 | 1,934 | -8,495,271 | 730,385 |
| 2026-09-18 17:30 | Fri | 32 | 7,177 | 196,206,087 | 23,315,962 |
| 2026-09-24 17:30 | Thu | 160 | 57,162 | 498,605,639 | 78,745,019 |
| 2026-10-27 17:30 | Tue | 160 | 0 | 0 | 0 |

11 distinct expirations, both weekly and monthly overlapping exactly as `engine.py:437-439`
documents (measured). Cross-referenced against `public.options_trades` root prefixes traded on GC in
the last 10 days (`select distinct left(symbol,5), count(*) ... group by 1 order by 2 desc`): the
active weekly roots are `OG1U6`/`OG2U6`/`OG3U6`/`OG4U6` and `G{1-3}{M,R,T,W}U6` (`U6` = September
2026 contract month, matching the 09-08 through 09-18 dates), and `OGV6` (17,566 trades, by far the
most active root) is the **monthly** root for the October 2026 contract (`V` = October). `OGV6`'s
expiration is not in the strike-level table for snapshot 4385 by name, but the two 160-quote,
non-weekly-week-pattern dates (2026-09-24 and 2026-10-27) are consistent with the monthly cadence:
**GC options expire roughly one month before their contract month**, so 2026-09-24 is very likely
`OGV6` (October contract) and 2026-10-27 the following month's monthly (`OGX6`, November contract).
This is an inference from the trade-root cross-reference, not a direct join (`options_strike_data`
carries no symbol column), so label it observed rather than measured.

⚠️ **Contradicts a premise-adjacent assumption in the code, not in the task file: GC's real monthly
expiration is NOT the third Friday, and the codebase's own fallback computation says it is.**
`options/feeds/config.py:128-135` (`resolve_option_expiration`) resolves the monthly OG expiry as
`get_third_friday(year, month)`, and this fallback is live-reachable (`config.py:204`, inside
`resolve_option_expiry_datetime`'s no-discovery branch, and directly in
`options/uoa/adv_fetcher.py:458`). Measured: the third Friday of September 2026 is 2026-09-18 and of
October 2026 is 2026-10-16 (computed by the same rule in SQL as a cross-check). Neither matches the
observed monthly dates above (2026-09-24, 2026-10-27). **A calendar module must not derive the GC
monthly expiry from a third-Friday rule; it must read the discovered date off the chain
(`_expiry_by_root`), which is already what the live path prefers.** The third-Friday fallback only
fires when Rithmic discovery has not yet populated a root, so this is a real but narrow-window risk
in the existing code, not something the calendar module should inherit.

**ES and NQ: which weekdays carried a same-day (DTE 0) expiration, last 30 days** (measured,
joining `options_snapshots` to `options_strike_data` on `expiration::date = fetched_at::date`):

| symbol | weekday | days with a 0DTE expiration | days with any snapshot (denominator) |
|---|---|---|---|
| ES | Mon | 4 | 4 |
| ES | Tue | 4 | 4 |
| ES | Wed | 4 | 4 |
| ES | Thu | 4 | 4 |
| ES | Fri | 4 | 4 |
| NQ | Mon | 4 | 4 |
| NQ | Tue | 4 | 4 |
| NQ | Wed | 3 | 3 |
| NQ | Fri | 4 | 4 |
| NQ | Thu | 4 | 4 |

Every weekday that carried a snapshot at all also carried a same-day expiration, for both products
(the NQ Wednesday count of 3-of-3 is a missing snapshot day, not a missing 0DTE on a day that had
data). **This answers the task file's OPEN item directly: yes, both the CBOE-translated SPX and NDX
chains carry a 0DTE bucket on every weekday, measured over the last 30 days, so a "days to next
weekly/0DTE" calendar fact can assume Mon-Fri 0DTE availability for ES and NQ without a
per-weekday exception table.** ES's latest snapshot (id 4381) independently confirms this forward
too: distinct expirations run daily from 2026-09-04 through 2026-10-16 with no weekday gap (29
distinct dates, every one a weekday). NQ's latest snapshot (id 4376) shows the same daily coverage
through 2026-10-16, with one exception: after 2026-10-09 the next available date jumps to
2026-10-14 (Wed) then 2026-10-16 (Fri), skipping 2026-10-12/10-13 - an artifact of the forward chain
horizon shrinking with distance, not a same-week gap in the 30-day historical measurement above.

**GC: the expiration dates present** are exactly the 11 rows in the table above. This answers the
task file's other OPEN item: **yes, the OG monthly termination date can be read directly off the
persisted chain** (both 2026-09-24 and 2026-10-27 are present, not needing to be computed), but see
the warning above: the code's own computed fallback for the same date is wrong for GC, so "read off
the chain" must mean the discovered date, never the third-Friday formula.

## 3. Where time enters the context

**`context['frame']` does not exist as a stored dict key** (contradicts the brief's own phrasing,
observed). `<frame>` is a rendered prompt SECTION built at render time by
`prompt_builder.py:1974-2011` (`_format_frame`), which reads several separate context keys rather
than one `frame` key: `context["instrument"]`, `context["session"]`, `context["timestamp"]`,
`context["derived"]["day_of_week"]`, `context["previous_session"]`. Output shape:
`instrument (descriptor)`, a product-specific tick line, `session_now: {session}, {timestamp} UTC,
day={day}`, an optional previous-session recap line, and a fixed audience line.

**`session_now` / `context["session"]`** comes from `KillzoneScheduler.get_current_session`
(`killzones/scheduler.py:130-167`, brief's `:130` holds), a four-band UTC-clock lookup with no
weekday or holiday awareness: `SYDNEY` 21:00-00:00 UTC, `ASIA` 00:00-07:00, `LONDON` 07:00-13:00,
`NEW_YORK` 13:00-21:00 (`:124`, `:138-141`). Set onto context at `context_engine.py:250-251`, only
when a scheduler is injected.

**`context["calendar"]`** is `EconomicCalendar.get_upcoming(hours=4)` (`news/calendar.py:672-683`),
set at `context_engine.py:243-244`. Forex Factory XML feed, high-impact only, `COUNTRIES = {"USD",
"EUR", "GBP", "JPY"}` (`news/calendar.py:36-37,40`, matches the task premise). Each returned event
dict carries a computed `minutes_until` field; no options/expiration event type exists in this feed
(it is macro-economic releases only, not exchange-calendar days).

**Whether any date, weekday or RTH-clock field exists in `ctx`: yes, one does, and this contradicts
a task-file premise.** `context["derived"]["day_of_week"]` is set unconditionally at
`context_engine.py:254` (`context["derived"] = self._compute_derived(context)`, step 9 of the
context build, no guard), and `_compute_derived` (`:454-462`) is a two-line method whose only output
is `derived["day_of_week"] = now.strftime("%A")` (`now = datetime.now(timezone.utc)`, UTC clock, not
exchange-local). This field IS rendered into the prompt, via `_format_frame`'s `day={day}` line
(`prompt_builder.py:1995,2007`). ⚠️ **The task file's premise row "The LLM prompt renders no date and
no weekday" (`tasks/mech-calendar-opex-2026-09-07.md:101`) is measured false by this leg.** Its own
evidence was `grep -n "strftime\|weekday\|day_name" prompt_builder.py`, and that pattern is a false
negative for this exact fact: `_format_frame` does not call `strftime` itself (it reads
`derived.get("day_of_week")`, already computed elsewhere), and the source field's name is
`day_of_week`, which contains neither `weekday` nor `day_name`. The premise's grep pattern missed
its own target string. `derived` has exactly one field today (`day_of_week`); no date field, no
minutes-to-close, no session-boundary countdown exists anywhere in `ctx`. Separately, note the
premise is about `mech_*.py`, not `prompt_builder.py`, and that half is confirmed true (see item 4):
mech itself never reads `derived` or `day_of_week`, even though the prompt around it does.

**`MarketHoursSpec`**, `products/base.py:21-41` (brief's `:21` holds exactly): fields `tz`
(`ZoneInfo`), `open`/`close` (`time`), `daily_break` (a `(start, end)` tuple), `holidays`
(`Sequence[date]`, the `CME_HOLIDAYS_2026` table shared by all three products), `holiday_names`
(`Mapping[date, str]`), `extra_breaks` (`tuple[tuple[time, time], ...]`). `is_open()` at `:50-70+`
folds weekday, holiday-date membership, Friday-close, Sunday-pre-open and the daily maintenance break
into one boolean.

⚠️ **`MarketHoursSpec.open`/`close` are the near-24-hour GLOBEX/COMEX futures-session bounds, NOT
the narrower 09:30-16:00/16:15 ET cash-equity RTH that opex and pin-risk timing need.** Measured:
all three products (`products/gc.py:56-63`, `products/es.py:73-80`, `products/nq.py:71-78`) set
`open=time(18,0)`, `close=time(17,0)` (18:00 ET open to 17:00 ET close next day, `daily_break=
(17:00, 18:00)`), the same near-24x5 session for GC, ES and NQ alike. The narrow equity RTH window
that ES/NQ options and opex-day dynamics actually key off (09:30-16:00 or 09:30-16:15 ET) is **not a
field on `MarketHoursSpec` anywhere** and is instead hardcoded independently in at least two other
places: `options/feeds/cboe_feed.py:63-64` (`_RTH_OPEN = time(9,30)`, `_RTH_CLOSE = time(16,15)`,
used by `is_poll_window_open` at `:184`) and `research/signal_capture.py:34-35` (`CASH_OPEN =
time(9,30)`, `CASH_CLOSE = time(16,0)`), a third informal copy in `prompt_builder.py:134,142`
(`_ES_SVI_SESSION_NOTE`/`_NQ_SVI_SESSION_NOTE`, prose only). **A "minutes to RTH close" calendar fact
cannot be read off `MarketHoursSpec`** for ES/NQ; it would need a new field or a lookup against one
of these existing constants, and duplicating a fourth copy is exactly what "lean on what exists"
warns against. Holidays and the daily maintenance break, by contrast, ARE already centralized and
reusable as-is.

**`scripts/tape_coverage.py`'s read of the exchange calendar** (`:44-60`, `expected_open_minutes`):
a brute-force per-minute walk, `while cursor < end: if hours.is_open(cursor): minutes += 1;
cursor += timedelta(minutes=1)`. Not vectorized, not a schedule query - `MarketHoursSpec` exposes
only a point-in-time `is_open(instant)` predicate, no "next open"/"next close"/"minutes until close"
method. A calendar module wanting "minutes to RTH open/close" would need to add that method (or
walk minute-by-minute itself, which is what the one existing caller does).

## 4. The mech binding

**The KEYMAP binding table**, `mech_inputs.py:68-104` (brief cited `:38-100`; drifted by 30 lines,
corrected here). A flat `dict[str, str]` documenting, for every `SynthInputs` field, the exact
live-context key path it is bound from - e.g. `"svi_pressure_price_divergence":
"ctx['svi']['pressure_price_divergence']"`, `"calendar_next": "min(ctx['calendar'][*] by
minutes_until): event_name / minutes_until / impact"`. It is documentation, not executable code; the
actual binding logic is `build_synth_inputs` below. **The KEYMAP is the precedent a new
`calendar_facts` concept must follow**: add one entry naming the exact source path(s), even if the
source is a newly-computed value rather than an existing `ctx` key (the entry can say "computed by
the calendar module" the way `value_reject_active` says "CONST False (orchestrator-owned flag)").

**`build_synth_inputs`**, `mech_inputs.py:219-349` (brief's `:288-345` was the tail of this function;
the def itself starts earlier - corrected). The concrete pattern any new calendar concept follows,
using `calendar_next`/`CalendarNext` as the closest existing precedent (`:299-320`): pull the raw
list from `ctx` via a small local helper (`_events(ctx, "calendar")`), filter/select
deterministically (nearest by `minutes_until`, not feed order - the comment at `:300-301` explicitly
warns against binding index `[0]`), wrap the result in a small frozen dataclass
(`CalendarNext(name=..., minutes_until=..., impact=...)`, defined in `mech_directive.py:277`
alongside `SynthInputs`), and pass it as one field into the `SynthInputs(...)` constructor call at
the function's end (`:326-349`). A `calendar_facts` concept (weekday, session, minutes-to-close,
days-to-expiry, opex flags) would be one more such dataclass, built by one more such block, added as
one more field on `SynthInputs`, following exactly this shape - no new mechanism needed.
`build_synth_inputs` is TOTAL by contract (docstring `:17-23` in the module header): missing/malformed
input degrades to `None`, never raises, and a calendar concept should hold that contract too (a
calendar module that cannot compute a fact yields `None` for that fact, not an exception).

**The rule list**, `mech_directive.py:605-649` (`fired.append` calls; brief said "grep
`fired.append`", matches exactly). Eight named rules, R1 through R8, each a plain `if` guard over
already-classified dimension states (`_fstate`) and a handful of booleans computed earlier in
`synthesize_directive` (starts at `:372`). Two of the eight (R2, R4) are conditionally suspended
when `archetype_d` is true (`:403-407`: `carry.direction == flow_direction and options_regime ==
"MOMENTUM"` - the only named archetype gate in the file, matching the brief's "archetype D"; no
archetype A/B/C exist). **None of R1-R8 reads any time, date, weekday or calendar-expiry fact
today** (confirmed by the same `mech_*.py` grep the task premises row already ran); a new calendar
rule (an opex-afternoon pin-risk caution, a post-opex un-pinning note) would be a ninth `if` block in
this same list, gated on a new `SynthInputs` field the way R5 is gated on `options_regime`.

**The calendar CAUTION**, `mech_directive.py:1064-1074` (brief's `:1062-1072`, off by two lines -
corrected): the ONLY existing time-conditioned text in the whole synthesizer. Fires only when
`calendar_next` is complete (name, impact and `minutes_until <= 60` all present - "totality contract:
emit the CAUTION line only on a complete, imminent read", `:1061-1063`), and it is appended to the
`## ACTION WINDOW` section, not its own section. **This is the one place a calendar concept already
enters mech's rendered output**, and it is the natural shape for a new calendar-derived line: a
conditional append inside (or beside) `_build_digest`, gated on a new `SynthInputs.calendar_facts`
field the same way this line is gated on `calendar_next`.

**`_build_digest`**, `mech_directive.py:977-1076` (brief's `:761` was the CALL site inside
`synthesize_directive`, not the definition - both cited here for clarity: call at `:761-781`, def at
`:977`). Five templated sections, joined by blank lines, and the docstring's own claim ("no prose
beyond these constants") is enforced by construction - every string is a module-level constant
dict lookup (`_PRIMARY_SENTENCE`, `_CONFIDENCE_LABEL`, `_TREND_CLAUSE`, `_EVIDENCE_LABEL`) or a
formatted number:
1. `## PRIMARY HYPOTHESIS` - regime sentence, confidence label, probability (WAIT omits probability).
2. `## ALTERNATIVE HYPOTHESES` - two bias/probability/activation lines.
3. `## KEY EVIDENCE` - up to 5 dimension findings plus every fired rule as a `[CONFLICT Rn]` line.
4. `## KEY LEVELS & TRIGGERS` - dimension levels, VAH/POC/VAL, call/put walls.
5. `## ACTION WINDOW` - a fixed "next read in ~60 min" line, plus the optional calendar CAUTION.

A calendar-facts section would most naturally be a sixth templated section built the same way (a
new local variable, string-joined into the final `"\n\n".join([...])` at `:1076`), or additional
lines folded into `## ACTION WINDOW` beside the existing CAUTION - the planner's call, but both
reuse the same all-constants-and-formatted-numbers discipline the docstring commits to.

**`render_directive_block`**, `mech_directive.py:1079-1100` (brief's `:1079` holds exactly). This is
a SEPARATE renderer from `_build_digest`: it emits the machine-parseable `<brief_directive>` block
(`regime`, `bias`, `conviction`, `primary_p`, `dimensions_aligned`, `invalidation`, `squeeze_watch`,
two alternative lines), consumed by a parser elsewhere (item 5 below), not human prose. `digest_text`
(prose) and `directive_block` (structured) are both fields on the same `MechDirective` dataclass, set
together at the end of `synthesize_directive` (`:761-802`). A narrative-only LLM mode would read
`digest_text` as its fixed input (per the task file's own design) and would not touch
`directive_block`, which is the machine contract nothing narrative should perturb.

## 5. Brief-mode dispatch

**`brief_mode` is a plain string constructor arg**, `orchestrator.py:426`, default `"shadow"`, with
four live values: `llm`, `shadow`, `mech_shadow`, `mech` (confirmed by exhaustive grep, no fifth
value branches anywhere in the file).

**`mech_override`**, the parameter on `generate_brief_result` (`:2156`, brief cited it correctly).
When not `None` (`:2172-2205`), the method skips context build, UOA summary, prompt build and the
LLM call entirely and returns a `BriefGenerationResult` built directly from
`mech_override.digest_text + "\n\n" + mech_override.directive_block` (`:2176-2178`), parsed through
the SAME `bias_tracker.parse_brief_directive` the LLM path uses (`:2181`, so a malformed mech render
degrades identically to a malformed LLM one), with `provider="mech"`, `model="mech-directive-v1"`,
zero token counts (`:2196-2205`). This is the one call this brief calls the "mech_override return";
line numbers land at `:2156` and `:2172-2205` rather than the brief's `:2186-2195` (drift of roughly
14 lines, corrected here).

**`build_brief_prompt`** is called once, at `:2251` (brief's `:2241`, drift of 10 lines), only on the
non-override (LLM) path, so a narrative-only mode that always supplies `mech_override`-shaped input
never reaches this call at all: the entire prompt-build and brain-LLM machinery is bypassed by
construction, not by a new flag.

**`_build_mech_directive_safely`** (`:2312-...`) builds the directive once per cycle, before
`generate_brief_result` runs (docstring `:2321-2322`: "Built BEFORE `generate_brief_result` so
§D.1 can pass the directive as `mech_override`"), and returns `(None, None)` outright when
`self._brief_mode == "llm"` (`:2331-2332`), so mech synthesis work is skipped entirely in llm mode
rather than merely unused.

**The three-way `brief_mode` split at the point of use**, mirrored at two call sites
(`:2623-2639` and `:2955-2969`, one per specialist-cycle caller, both structurally identical):
`mech_override_kwargs` is populated only `if mech_directive is not None and self._brief_mode in
{"mech", "mech_shadow"}` (`:2626-2631`); `llm` and a failed-build `shadow`/`mech`/`mech_shadow` all
fall through to the ordinary brain call with no override kwarg.

**What `mech_shadow` additionally does** (`:2702-2726`, mirrored `:3034-...`): after the (possibly
mech-produced) `brief_result` is obtained, `mech_shadow` alone fires a SECOND, reference brain LLM
call (`generate_brief_result(..., cache=False)` with no `mech_override`, `:2712-2718`) purely to
populate `brain_parsed_for_row`/`brain_text_for_row` for the diff row; `mech` mode leaves both
`None` (`:2707-2708`); plain `shadow` (no mech) uses the shadow brief's own parse as
`brain_parsed_for_row` by default (`:2705`). So `mech_shadow` is the only mode that pays for two LLM
calls (when the mech build succeeds), one of which is thrown away except for logging.

**Provenance at the point of delivery.** `brief_producer` is read off the ARTEFACT, never off the
mode (`:2740-2747`, comment is explicit on this): `"mech"` only when `brief_result.provider ==
"mech"` and the directive was not repaired by `validate_directive`; any repair demotes it to
`"llm"`, because repaired text is LLM prose re-parsed. `_persist_mech_directive_row` (`:2727-2736`,
mirrored near `:3055-3065`) is what writes the mech-vs-brain diff row, taking `brief_mode` as an
explicit field (`brief_mode=self._brief_mode`, matching the task file's own premise that this is
the "EFFECTIVE mode this row is written under", docstring `:2378`).

**Where a narrative-only call slots.** The `mech_override` seam (`:2156`, `:2172-2205`) is exactly
the shape a narrative mode needs, but in reverse: today `mech_override` SKIPS the LLM and uses the
directive verbatim; a narrative-only mode would need a FOURTH branch that still calls the LLM, but
with the mech directive (and calendar facts) as a fixed, already-computed input rather than as the
digest to bypass with. The two natural insertion points are (a) a new `brief_mode` value (e.g.
`"narrative"`) branching in `_build_mech_directive_safely`'s style at the two call sites
(`:2623-2639`, `:2955-2969`) to build a DIFFERENT prompt (mech directive plus calendar facts
in, prose out) instead of setting `mech_override_kwargs`, or (b) a new `generate_brief_result`
parameter alongside `mech_override` (e.g. `narrative_from: MechDirective | None`) that, when set,
builds a constrained prompt and still calls `_generate_brief_text_with_fallback` rather than
returning early. Both reuse the existing `build_brief_prompt`/`_generate_brief_text_with_fallback`/
`parse_brief_directive` chain; neither requires a new delivery path, since delivery already branches
on `brief_result.provider` and `directive_ok`, not on `brief_mode` directly.

**The reference LLM call itself.** Provider and model are orchestrator constructor defaults,
`brief_provider: str = "deepseek"` and `brief_model: str = "deepseek-v4-pro"` (`:401-402`), stored as
`self._brief_provider`/`self._brief_model` (`:447-448`); `brief_reasoning_effort` defaults to
`"high"` (`:408`). `_generate_brief_text_with_fallback` (`:883-911`) fixes `temperature=0.35`,
`max_tokens=8192`, `top_p=0.9`, `frequency_penalty=0.3`, and delegates to
`_generate_text_with_fallback` with `primary_provider`/`primary_model` set from those same fields
and `fallback_models=self._brief_fallback_models`. Timeouts are not a fixed per-call number: a
shared slot deadline (`_LLM_SLOT_DEADLINE`, a contextvar, `:742`) is read once per call chain, and
each attempt's `asyncio.timeout` is derived from the remaining slot budget, floored at
`_CHAIN_MIN_ATTEMPT_SECONDS = 15.0` (`:70`) and capped per attempt at
`_CHAIN_ATTEMPT_CAP_SECONDS = 150.0` (`:85`); a caller outside a budgeted slot gets unbounded
attempts (`:741-742`, `:798-802`). The parser is `bias_tracker.parse_brief_directive`
(`src/booksmart/signals/bias_tracker.py:291`, brief pointed at the orchestrator file for this but
the function itself lives in `signals/`), which reads the `<brief_directive>` tag Contract 1 defines
and returns a `ParsedBrief` or `None` on a malformed block.

## 6. The prompt render of options and time

**The `<options>` block**, `prompt_builder.py:1777-1810` (brief's `:1799-1850` covers this block
plus the next two; corrected to the actual span). Renders `context["options"]` (total/gross GEX,
call/put wall strike and GEX, zero gamma, P/C ratio, spot, OI coverage, GEX basis) as a flat list of
`- Label: value` lines inside an `<options freshness=... data_age_seconds=... source="options_engine"
dimension="options">` tag. No date, expiration or DTE field appears in this block; it is a pure
snapshot of the "all" master bucket (per the note at `:1847-1848`: "the top-level block above is the
'all' master view, never sum these" against the per-bucket lines).

**The 0DTE sub-block**, appended inline (`:1799-1804`) then rendered by
`_format_options_0dte_subblock` (`:2063-2089`, brief's `:2063-2088` is exact). Three fixed lines
(spot/walls/zero-gamma, total GEX/hedging/regime, a constant "lean 0DTE ~60/40" weighting
sentence), reusing the `options_0dte` bucket's fields verbatim, gated on `options_0dte` being
present and the block not being stale (`:1802-1804`). Like the parent block, it carries no explicit
date or expiration string, only the DTE-bucket label "0DTE" itself.

**The expiry-filter buckets**, `:1847-1868` (brief's `:1847` is the comment line right before this
span, so effectively exact). Nested under the `hedging_pressure` section (`hp.get("buckets")`,
`:1849`), not under `<options>`, one line per bucket name (`0dte`, `1dte`, `weekly`, `monthly`,
`all`, whichever the engine populated) with that bucket's own score/direction/GEX/walls/quote
count, inside `<hedging_pressure_buckets note="overlapping views, not a partition...">`. This is the
one place in the whole prompt where the five-bucket structure from item 1 becomes visible to the
model, and it is keyed by BUCKET NAME, never by an expiration date, consistent with item 1's finding
that no per-expiration total exists anywhere upstream.

**The `<calendar>` block**, `:1870-1889+` (not named by the brief, found adjacent to the options
material during this read). Renders up to 5 upcoming events from `context["calendar"]` (the same
`get_upcoming(hours=4)` list traced in item 3) as `- event_name (country) impact:N (forecast X, prev
Y, actual Z)` lines. This is a second, independent existing calendar surface in the prompt beyond the
mech CAUTION line found in item 4, already carrying country/impact/forecast/actual, which a DTE or
opex-specific calendar module could extend rather than replace.

**`<frame>`**, already read in item 3 (`:1974-2011`): built from separate `ctx` keys
(`session_now`, `context["derived"]["day_of_week"]`, killzone name, and others), not from a single
`context['frame']` dict. Confirms item 3's finding that `day_of_week` IS rendered here, contradicting
the task file's premise that no weekday reaches the prompt.

**The Task line**, `:550-557` (brief's `:551` lands inside this span, essentially exact). Fixes the
required output shape: the `<brief_directive>` Contract 1 header FIRST, then the "EXACT five-section
schema" `PRIMARY HYPOTHESIS - ALTERNATIVE HYPOTHESES - KEY EVIDENCE - KEY LEVELS & TRIGGERS - ACTION
WINDOW` (`:551-552`), word-count target 200-300 (`:556`), "Output ONLY the `<brief_directive>` block
and those five sections. No preamble. No sign-off. No meta-commentary. No separate digest." (`:554`).
**This is the same five-section schema `_build_digest` renders in mech mode** (item 4), which is
exactly why `mech_override` can substitute `digest_text` for the LLM's free-text output byte-for-byte
downstream: both paths are built to satisfy the identical five-heading contract.

**What a narrative mode can reuse verbatim.** The `<frame>`, `<calendar>`, `<options>`,
`<hedging_pressure>` and `<hedging_pressure_buckets>` blocks are all context-driven renderers with no
dependency on `brief_mode`; a narrative-only prompt could include some or all of them unchanged
alongside a new block carrying the mech directive's `digest_text` as a fixed, quoted input and an
instruction not to invent numbers. The Task line's five-section schema and the `<brief_directive>`
Contract-1 header are the two pieces a narrative mode most needs to either reuse or deliberately
replace with a "prose only, no directive" instruction, since emitting a second `<brief_directive>`
from a narrative call would collide with the mech directive's own block downstream in
`generate_brief_result`.

## 7. Tests that pin what would change

**`tests/ai/test_mech_directive.py`** is the seam test the brief asked about, and it IS a seam test,
not a change detector. Its docstring (`:1-8`) states the design: "round-trips every synthesized
block through the REAL production parser `parse_brief_directive`", i.e. it asserts on the OUTPUT of
`synthesize_directive` (`digest_text`/`directive_block`, item 4's seam) re-parsed by the same
function production uses, not on `mech_directive.py`'s internals. Roughly 30 `test_*` functions
(`:385-988` span checked), each named for the rule or property it pins (`test_r1_fires_and_does_not
_in_clean_continuation`, `test_all_six_regimes_reachable`, `test_never_raises_on_all_none`,
`test_grid_round_trip_and_consistency` parametrized over a fixed input grid). A new calendar-driven
rule (R9, or a calendar-facts CAUTION line) belongs here, as one more named test asserting on the
parsed directive or the digest text, following exactly this shape: build a `SynthInputs` with the
new field set, call `synthesize_directive`, assert on the re-parsed result.

**`tests/ai/test_mech_directive_wiring.py`** and **`test_mech_directive_flow_seam.py`** are the only
two test files in the whole tree importing `mech_inputs.build_synth_inputs` (confirmed by grep, no
`test_mech_inputs.py` file exists). This is the file to extend for a `calendar_facts` binding test:
whatever asserts today that a `ctx` key becomes a `SynthInputs` field is the pattern a new binding
test follows.

**`tests/ai/test_wp4_prompt_byte_identity.py`** (`:1-20` docstring read) is explicitly a
byte-identity gate on GC's rendered prompt: golden SHA-256 hashes of the nine code-side persona
strings, the rendered `<frame>` lines, the six token-substituted specialist files, and the brief
titles. **This is the test a new prompt block (a calendar-facts section, or any change to
`<frame>` or the Task line) will break by design**, and the fix is a deliberate re-pin (new hash),
documented at `docs/prompt-hash-provenance.md` per the file's own comment (`:38`). The planner should
expect this gate to fail the moment `<frame>` or the options/hedging blocks gain a new line, and
budget a re-pin commit for it.

**`tests/ai/test_skill_dimension_ledger.py`** (`:1-18` docstring read) guards a different property:
that the specialist-dimension legend rendered in three separate places (fusion's collinearity
legend, `prompt_builder._dimensions_legend()`, and the three product skill files under `skills/`)
all agree, deriving its expectations FROM the shipped legend rather than hardcoding them ("the test
fails whichever side moves", `:17`). Not directly relevant to a calendar concept unless a calendar
fact is promoted to a full specialist dimension, which the task file's scope does not call for.

**The golden config fixture**, `tests/fixtures/golden_config_gc.json` (exists, confirmed by glob;
content not read here as it is pinned data rather than logic, per amendment 3's targeted-read
instruction). AGENTS.md documents it as pinning the GC template's dataclass-field defaults
(gold values that used to live in a deleted `for_gold()` classmethod); a new calendar-related config
field on the GC template, if any, would need this fixture updated in the same commit.

**`tests/conftest.py` sizes and the hygiene gate.** `SIZES = ("small", "medium", "large")` (`:9`),
`DIRECTORY_SIZE = {"integration": "medium", "e2e": "large"}` (`:13`, everything else defaults small),
`TIMEOUT_SECONDS = {"small": 30, "medium": 300, "large": 900}` (`:15`), applied in
`pytest_collection_modifyitems` (`:38`). A new calendar/DTE test under `tests/ai/` is unmarked and
therefore small by directory default, with a hard 30-second collection-enforced timeout: since the
task's calendar facts are pure computation (weekday, DTE, minutes-to-close) over already-fetched
data, a small-sized unit test is the correct default and no explicit marker should be needed. The
pre-commit hygiene gate (`scripts/test_hygiene.py`, described in AGENTS.md, not re-read here since
its rule is already fully stated there) refuses a nonzero-literal `sleep()` or an assert on another
object's `_private` attribute in newly added test lines; a calendar test asserting through
`SynthInputs`/`MechDirective`/`ParsedBrief` public fields (the pattern every existing mech test
already uses) satisfies this by construction.

## 8. The provenance rule

**`_validate_mech_combination`**, `config.py:345-379` (brief's `:345-375` is close, actual body runs
four lines longer). A Pydantic `model_validator(mode="after")` that refuses two specific env-flag
combinations at CONSTRUCTION (container start), not at runtime: `AI_MECH_CANDIDATE_ENABLED` requires
`AI_BRIEF_MODE` in `{mech, mech_shadow}` (`:362-370`), and requires `AI_MECH_DIMENSIONS_ENABLED`
(`:371-378`). The docstring (`:347-354`) states plainly why: "The three mech switches are set
independently by env, no use site can see the others, and a bad combination fails SILENTLY: signals
labelled `provider='mech'` that an LLM actually decided." **This is a boot-time guard against exactly
the confusion a narrative-only mode must not reintroduce**: a fifth `brief_mode` value (e.g.
`"narrative"`) would need a parallel entry in this same validator if it can ever combine with
`mech_candidate_enabled`, since nothing else in the codebase cross-checks these flags against each
other before a signal is stamped.

**Where `provider="mech"` is actually stamped**, two sites, both already surfaced in items 1 and 5:
`orchestrator.py:1397` (inside `_build_mech_candidate`'s caller, `:1388-1399`, gated on
`mech_produced = self._mech_candidate_enabled and brief_producer == "mech"`, `:1379`) and
`orchestrator.py:2198` (inside `generate_brief_result`'s `mech_override` branch, item 5's
`:2172-2205`). **Both stamps key off `brief_producer`, an ARTIFACT-level fact set once at
`:2743-2747` (item 5), never off `brief_mode` or any flag directly** - the comment at `:2740-2742`
("Provenance is read off the ARTEFACT, never off the mode") is the whole rule stated in one place.

**`_build_mech_candidate`**, `orchestrator.py:3478-...` (brief's `provider=` / `_build_mech_candidate`
grep target, found exactly). Docstring (`:3486-3499`) is explicit that it is "the mechanical
counterpart of `_parse_signal_response`, returning the SAME dict shape so nothing downstream can
tell the producers apart" by structure alone; it is only reachable when `mech_produced` is true
(`:1379-1391`), which already requires `brief_producer == "mech"`. **So a narrative-only mode is
automatically excluded from ever being mistaken for a directive author, PROVIDED it does not itself
set `brief_result.provider = "mech"`.** A narrative call that (per item 5's design) still invokes the
LLM must return through the ordinary LLM path (`provider` left as whatever
`_generate_text_with_fallback` sets, i.e. the real provider name like `"deepseek"`), never through
the `mech_override` branch; doing otherwise would make `brief_producer` read `"mech"` for LLM-written
narrative prose, defeating this exact guard. This is the single sharpest design constraint the
provenance rule imposes on the narrative mode: it must be a new code path that returns `provider !=
"mech"`, not a variant of the existing mech_override short-circuit.

## Design constraints

**What a calendar module must produce.** Following the `CalendarNext`/`build_synth_inputs` precedent
(item 4), a calendar module should be a small, pure function or dataclass factory that (a) reads
already-existing context (`ctx["calendar"]`, `ctx["derived"]["day_of_week"]`, `session_now` from
`killzones/scheduler.py`, and the options engine's per-product expiration dates) and (b) returns a
frozen dataclass of calendar facts (weekday, session name, minutes-to-close, DTE-to-nearest-expiry,
an opex-day flag) that `build_synth_inputs` binds onto a new `SynthInputs.calendar_facts` field,
exactly as `calendar_next` is bound today. It must be total (never raises; absent input yields
`None` fields) per `mech_inputs.py`'s own documented contract (item 4).

**What already exists that it must call rather than copy.** `context["derived"]["day_of_week"]`
(item 3) for the weekday, so a calendar module does not recompute it from a raw timestamp a second
time; `killzones/scheduler.py`'s `get_current_session` (item 3) for session/killzone rather than a
new UTC-band table; `context["calendar"]`'s `get_upcoming(hours=4)` (item 3) for macro events, which
already carries country/impact/forecast/actual and is independently rendered in the prompt (item 6);
and, for GC specifically, the PERSISTED options chain's own expiration dates (item 2) rather than
`options/feeds/config.py`'s `resolve_option_expiration` third-Friday fallback, which item 2 measured
to be WRONG for GC's real monthly convention (observed monthly expiries 2026-09-24 and 2026-10-27
against a computed fallback of 2026-09-18 and 2026-10-16). A DTE-to-monthly-expiry fact for GC must
either read the wire-discovered expiration (`nats_options_feed.py`'s `_expiry_by_root`, item 1) or a
corrected calendar rule, never the existing third-Friday fallback.

**The one place a calendar concept enters mech today.** The calendar CAUTION in `_build_digest`
(`mech_directive.py:1064-1074`, item 4), gated on `calendar_next` being complete and imminent
(`minutes_until <= 60`). This is the seam a new calendar-facts line or a ninth rule (R9) extends: a
new `SynthInputs.calendar_facts` field, tested for in a new `if` guard inside (or beside)
`_build_digest`, following the same all-constants formatting discipline the existing five sections
use.

**The one place a narrative call slots.** Not the existing `mech_override` short-circuit
(`generate_brief_result:2156, :2172-2205`), which SKIPS the LLM entirely and must keep doing so for
`mech`/`mech_shadow` mode. A narrative-only mode needs a new, parallel branch, either a new
`brief_mode` value checked at the two specialist-cycle call sites (`:2623-2639`, `:2955-2969`, item
5) or a new `generate_brief_result` parameter, that builds a constrained prompt (mech `digest_text`
plus calendar facts as fixed, quoted input; an instruction to write prose only and emit no
`<brief_directive>`) and still calls `_generate_brief_text_with_fallback` (item 5) so the result's
`provider` is a real LLM provider name, never `"mech"` (item 8). It can reuse the `<frame>`,
`<calendar>`, `<options>` and `<hedging_pressure>` prompt blocks verbatim (item 6) and must be added
to `_validate_mech_combination` (item 8) if it can ever combine with `mech_candidate_enabled`.

**What contradicts the task file's premises.** Three findings, all evidenced above:
1. The premise "The LLM prompt renders no date and no weekday" (item 3) is FALSE:
   `context["derived"]["day_of_week"]` exists and is rendered inside `<frame>`
   (`prompt_builder.py:1974-2011`); its own grep (`strftime|weekday|day_name`) missed the actual
   field name.
2. `MarketHoursSpec` (item 3), the brief's framing of "the one place to look" for exchange hours,
   does not carry narrow cash-equity RTH hours; that window is hardcoded independently in three
   places (`cboe_feed.py:63-64`, `research/signal_capture.py:34-35`, `prompt_builder.py:134,142`), a
   duplication a calendar module should not silently repeat a fourth time.
3. GC's real monthly options expiration (item 2, observed 2026-09-24 and 2026-10-27) does not match
   the third-Friday convention `options/feeds/config.py:128-135`'s `resolve_option_expiration`
   fallback assumes (computed 2026-09-18 and 2026-10-16); that fallback is reachable in production
   (`config.py:204`, `options/uoa/adv_fetcher.py:458`) whenever Rithmic discovery has not yet
   populated a root, so a calendar module computing GC DTE from that fallback would be wrong by
   roughly a week on the monthly chain.


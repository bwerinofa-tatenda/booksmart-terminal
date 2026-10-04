# News marks missing, store side (2026-10-04)

```
STATUS: COMPLETE (Q1 to Q6 answered). No diagnosis needed; no "needs opus-diagnoser" item.
LAST UPDATED: 2026-10-04T15:41:43Z (pasted)
REVISION: e64694ff9fa14ab23c8a1f5dc5addd12f6266673 (every file:line below is against this sha; `git show e64694ff:<path>` resolves it)
TOOLS: Read, Grep, PowerShell (docker logs to file, psql read-only, one HTTP GET). Bash returned empty on `git rev-parse HEAD`; PowerShell printed the sha. Edit was unavailable, so this file was rewritten whole.
DONE: Q1, Q2, Q3, Q4, Q5, Q6
NEXT: dispatching session files this report and re-checks its load-bearing claims
OPEN: see the OPEN section at the end
```

## Short answer

| Question | Answer |
|---|---|
| Why are other releases absent? | By the filter, plus the D575 time shift, plus the overlay default. The store keeps only impact High, countries USD/EUR/GBP/JPY (`calendar.py:327`). No fetch failed: zero `Calendar refresh failed` lines in the logs, and the store's row count equals the logged post-filter count in every week with logs (1=1, 5=5, 2=2, 10=10). |
| Is the filter configurable outside the code? | No. `calendar.py:36` and `:327` only. |
| This week's feed against the store | 79 events, 4 High, 2 of them in kept countries (BOJ Gov Ueda Speaks, FOMC Meeting Minutes). Both are stored, both +4h late. Nothing kept is missing from the store. |
| What fetched Friday's NFP actuals? | The GC 12:15Z release-day sweep (`main.py:4528`), whose 20-minute poll window happened to span the true 12:30Z release. Not the per-event check, and not a clock tied to the stored time. |
| Would fixing the stored time move when actuals arrive? | Mechanism: not materially for 12:30Z releases. One measured failure mode exists independent of D575: on 2026-09-30 Core PCE and Final GDP actuals were recorded 5h45m late (18:15Z instead of about 12:31Z). |

## Q1. Filters between the feed and the store

**Source** (mechanism): the XML feed `https://nfs.faireconomy.media/ff_calendar_thisweek.xml` (`src/booksmart/news/calendar.py:37`), parsed by `_fetch_ff_xml` (`:719-779`).

| # | Filter | file:line | What it drops |
|---|---|---|---|
| F1 | Unparseable date | `calendar.py:761-763` (`_ff_to_utc` returns None unless `<date>` splits as `MM-DD-YYYY`, `:788-792`) | An event whose date fails. A bad or missing time does NOT drop: `All Day`, `Tentative`, blank and non-matching times become midnight ET (`:796-799`, `:803-805`). |
| F2 | Impact | `calendar.py:327` (`ev.get("impact", 0) >= 3`), map at `:40` (`High`=3, `Medium`=2, `Low`=1, `Holiday`=0; an unknown string maps to 0 at `:758`) | Medium, Low, Holiday, and any unrecognised impact string. Only `High` survives. |
| F3 | Country | `calendar.py:327` (`ev.get("country") in self.COUNTRIES`), `COUNTRIES = {"USD","EUR","GBP","JPY"}` at `:36`, scope note `:33-35` (S41) | CNY, CAD, AUD, NZD, CHF and the feed's `All`. |
| F4 | Natural key present | `calendar.py:401-403`; `store.py:57-62` returns None when date, name or country is empty | An event with an empty title. Unreachable for country after F3. |
| F5 | In-memory cap | `calendar.py:200` (`deque(maxlen=200)`) | Oldest in-memory events past 200. Not reachable (1 to 12 rows a week), and the store is written from the full list. |

There is no keyword or title list, no date window and no dedupe in the econ path before the store. Dedupe is by `natural_key` (`date|time|COUNTRY|name`, `store.py:63`), insert-wins by `ON CONFLICT (natural_key) DO NOTHING` (`store.py:226-230`); a later fetch revises forecast, previous, actual, impact, event_time and fetched_at (`_apply_revision`, `store.py:130-164`). The long term lists at `calendar.py:52-151` (`_NEWS_*_TERMS`) belong to the headline scraper `fetch_breaking_news` (`:1314`), which writes `kind='headline'`.

The filter sits in `daily_refresh` (`calendar.py:319-338`), called by `main.refresh_calendar_daily` (`main.py:4551`). `_persist_events` runs at `:336` and at `:632` (an actual).

| Kind of release (feed fields) | Kept? | Why |
|---|---|---|
| High, USD/EUR/GBP/JPY, valid date, any time string | Kept | passes F1 to F3 |
| High, `All Day` / `Tentative` / unparseable time | Kept, stored at midnight ET (04:00Z or 05:00Z) | `calendar.py:796-805` |
| Medium or Low, any country | Dropped | F2 |
| Holiday rows (impact 0) | Dropped | F2 |
| High, CNY/CAD/AUD/NZD/CHF/All | Dropped | F3 |
| High-rated speeches and minutes in kept countries (BOJ Gov Ueda Speaks, FOMC Meeting Minutes, BOE Gov Bailey Speaks) | Kept | they carry impact High in the feed |

**Configured outside the code?** No (measured by grep). `COUNTRIES`, `FF_XML_URL` and `_IMPACT_MAP` appear only in `calendar.py` and tests. `config/templates/` has no `news` or `calendar` match. `config/profiles/*.yaml` carry only `features.news` (mode, Q2) and `delivery.threads.news` (a topic id). `src/booksmart/config.py` has no calendar or news-filter setting (its one `calendar` hit, `:330`, is about mech mode).

## Q2. Thin weeks: filter, or failed fetches

### Who fetches (measured, `grep news config/profiles`)

| Profile | `features.news` | What it does |
|---|---|---|
| `config/profiles/gc.yaml:21` | `broadcast` | fetches, persists, schedules actual checks, posts to Telegram |
| `config/profiles/es-draft.yaml:21` | `fetch` | fetches and persists; `_schedule_upcoming_checks` returns early (`calendar.py:513-518`), so it never scrapes an actual |
| `config/profiles/nq-draft.yaml:21` | `fetch` | same as ES |

`off` (the store reader, `main.py:3255-3262`) is used by no current profile.

### Cadence (mechanism)

- Daily cron at 00:00 plus `5 + 8*slot` minutes: GC 00:05, ES 00:13, NQ 00:21 UTC (`main.py:52-65`, slots at `:44`, registered at `:125-130`).
- A boot refresh at process start, delayed 0 s, 120 s, 240 s per product (`main.py:80-91`, `:6410-6424`).
- GC only: weekly post Monday 00:10 (`main.py:134-140`) and release-day sweeps at 00:15, 06:15, 12:15, 18:15 UTC (`main.py:4518-4542`).
- Each fetch retries only on 429 or 5xx: wait 60 s, wait 300 s, then a last try (`calendar.py:730-743`); another status goes to `raise_for_status`.

### How far back the logs reach (measured)

| Source | Reach | Measured by |
|---|---|---|
| `docker logs` of the three product services | 2026-10-04T11:36Z only (615, 632, 524 lines) | All three containers were created 2026-10-04T11:36:26Z (`docker inspect --format '{{.Created}}'`). A recreate discards the old docker log. Newest stamp 15:31:47Z against a clock of about 15:32Z. |
| App log files under `D:\booksmart-data\logs\booksmart.log*` (GC), `...\es\logs\`, `...\nq\logs\` | GC starts at 2026-09-10T12:16Z, NQ at 2026-09-19T05:13Z, ES at 2026-09-22T00:13Z; all three run to now | `Select-String` over every rotated file, reading each line's own `"timestamp"` (UTC). |
| `D:\booksmart-data\log-archive\2026-09-18\*.log` | docker captures of 2026-09-18 | not read; the app files cover the same ground |

Weeks before 2026-09-10 have no log, only the store.

### Fetch outcomes in the app log files (measured)

328 matching lines parsed into the scratchpad (`calendar_events.csv`). Pattern: `Calendar refreshed|Calendar refresh failed|Calendar fetch got|Event page refused|Actual check timed|Calendar actual recorded|news_items persist failed|upsert_news_item failed|Breaking news fetch`.

| Line | Count | Meaning |
|---|---|---|
| `Calendar refreshed: N high-impact events` | 96 (unique product and stamp) | success; N is the count AFTER F2 and F3 (`calendar.py:327-330`) |
| `Calendar refresh failed` (`calendar.py:338`) | **0** | the line a failed fetch would log |
| `Calendar fetch got HTTP 429 ... retrying` (`:737-741`) | 16 | 8 pairs (60 s then 300 s), each from a boot refresh and each followed by a `Calendar refreshed` from the same product |
| `Event page refused` (`:877`) | **0** | the actuals scrape never met a non-200 |
| `news_items persist failed` / `upsert_news_item failed` | **0** | no store write error |
| `Actual check timed out ... no actual published yet` | 95, all GC | Q4 |

The 429s by the line's own UTC day and product:

| Day | GC | ES | NQ |
|---|---|---|---|
| 2026-09-22 | 2 (11:42, 11:43) | 2 (11:44, 11:45) | 2 (11:46, 11:47) |
| 2026-09-23 | 0 | 0 | 2 (08:28, 08:29) |
| 2026-09-25 | 0 | 0 | 2 (16:39, 16:40) |
| 2026-09-28 | 2 (07:08, 07:09) | 0 | 2 (07:09, 07:10) |
| 2026-09-30 | 0 | 0 | 2 (07:53, 07:54) |

All fall in the minutes of a container restart (boot refresh). None fall on the 00:05, 00:13 or 00:21 crons. The most recent is NQ 2026-09-30T07:54:59Z. None in the docker logs since 11:36Z today.

**Healthy-case check.** A failed fetch and a quiet week both leave the store with no new rows. What separates them is that a success logs `Calendar refreshed` and a failure logs `Calendar refresh failed`. Here the success line appears at every cron slot in the span 2026-09-11 to 2026-10-02, and the failure line exists nowhere. One gap is noted below.

**The count the success line carries, by feed week:**

| Feed week (Sunday start) | `Calendar refreshed: N` | Refreshes | Stored rows (by event week) |
|---|---|---|---|
| 09-06 to 09-12 | 10 | 5 (GC log starts 09-10) | 10 |
| 09-13 to 09-19 | 12 | 12 | 15 (3 re-keyed JPY twins, 06:30 and 06:54 and 09:30 and 10:30 BOJ rows) |
| 09-20 to 09-26 | **1** | 35 (GC 13, ES 10, NQ 12), 09-20T23:30 to 09-26T19:39 | **1** |
| 09-27 to 10-03 | **5** | 35 (GC 12, ES 12, NQ 11), 09-27T05:26 to 10-02T00:21 | **5** |
| 10-04 to 10-10 | 2 | 9, 10-04T05:29 to 11:40 | 2 |

**Measured:** the thin weeks were fetched successfully 35 times each and returned 1 and 5 post-filter events, equal to the stored rows. The thin weeks are not failed fetches. **Not answerable from here:** whether the feed listed more High USD/EUR/GBP/JPY events that something dropped for the week of 09-21. The success line logs only the post-filter count, and `ff_calendar_lastweek.xml` and `nextweek.xml` returned 404 on 2026-08-31 (`tasks/news-mark-plan.md:837`), so a past week can't be re-fetched. What the code can drop is F1 to F3 only, and F1 would log nothing. For the current week Q3 shows the feed has 4 High events, so a thin kept set is what this feed produces.

**One gap, side observation.** No `Calendar refreshed` line exists for any product at 2026-10-03 00:05, 00:13 or 00:21, nor at any time after 2026-10-02T00:21 and before 2026-10-04T05:29. GC's file holds 229 lines for 2026-10-03, and `heatmap sampler re-anchoring, the grid was 7124.3s from the wall clock` at 2026-10-03T00:55:03Z (`booksmart.log` line 22547) says the process lost about two hours of wall clock. It reads as a skipped cron, not a refused fetch; not pursued.

### Stored econ rows by week and country since 2026-08-31 (measured)

`select date_trunc('week', event_time)::date wk, country, count(*) ... from booksmart_data.news_items where kind='econ_event' and event_time >= '2026-08-24' group by 1,2` (read-only, `set timezone='UTC'`).

| Week (Monday) | USD | EUR | GBP | JPY | Total |
|---|---|---|---|---|---|
| 2026-08-31 | 4 | 0 | 1 | 0 | 5 |
| 2026-09-07 | 6 | 3 | 1 | 0 | 10 |
| 2026-09-14 | 4 | 0 | 5 | 6 | 15 |
| 2026-09-21 | **0** | 0 | 1 | 0 | 1 |
| 2026-09-28 | 5 | 0 | 0 | 0 | 5 |
| 2026-10-05 (so far) | 1 | 0 | 0 | 1 | 2 |

Every row has impact 3 and `source = forexfactory_xml`. The week of 2026-09-21 holds one row (BOE Gov Bailey Speaks, GBP, 2026-09-25 13:15Z, first seen by ES).

**USD rows since 2026-08-31, `event_time` as stored (20):**

| Stored event_time | Title | Actual |
|---|---|---|
| 2026-09-01 18:00 | ISM Manufacturing PMI | 54.6 |
| 2026-09-04 16:30 | Average Hourly Earnings m/m | 0.3% |
| 2026-09-04 16:30 | Non-Farm Employment Change | 162K |
| 2026-09-04 16:30 | Unemployment Rate | 4.1% |
| 2026-09-10 16:30 | Core PPI m/m | 0.2% |
| 2026-09-10 16:30 | PPI m/m | 0.4% |
| 2026-09-11 16:30 | Core CPI m/m | 0.3% |
| 2026-09-11 16:30 | Core CPI y/y | 2.4% |
| 2026-09-11 16:30 | CPI m/m | 0.4% |
| 2026-09-11 16:30 | CPI y/y | 3.4% |
| 2026-09-16 22:00 | Federal Funds Rate | 4.00% |
| 2026-09-16 22:00 | FOMC Statement | none |
| 2026-09-16 22:00 | FOMC Economic Projections | none |
| 2026-09-16 22:30 | FOMC Press Conference | none |
| 2026-09-30 16:30 | Core PCE Price Index m/m | 0.2% |
| 2026-09-30 16:30 | Final GDP q/q | 2.2% |
| 2026-10-02 16:30 | Non-Farm Employment Change | 29K |
| 2026-10-02 16:30 | Average Hourly Earnings m/m | 0.1% |
| 2026-10-02 16:30 | Unemployment Rate | 4.2% |
| 2026-10-07 22:00 | FOMC Meeting Minutes | none |

The week of 2026-09-21 has no USD row. Every stored time carries the D575 shift (16:30 for 12:30Z, 22:00 for 18:00Z).

**Observed, not explained.** `ISM Manufacturing PMI` is stored as impact 3 for 2026-09-01, and no ISM Manufacturing row exists for the 2026-10-01 release in the week of 09-28. This week's feed rates `ISM Services PMI` Medium (Q3). Whether FF rated the October ISM Manufacturing release Medium, or something else dropped it, can't be told from the store, and last week's feed can't be re-fetched.

## Q3. This week's feed beside this week's store

**The GET.** One request, 2026-10-04T15:34:38Z, `https://nfs.faireconomy.media/ff_calendar_thisweek.json` (the JSON twin of `calendar.py:37`; `calendar.py` itself only references the XML), Chrome/139 User-Agent. Status 200, 10,658 bytes. Body saved to the scratchpad (`ff_thisweek.json`), not the repo. Taken after Q2 showed no refusal line in the docker logs read at about 15:31Z and none since 09-30. No retry made. Fields: `title, country, date, impact, forecast, previous`; every date carries offset `-04:00`.

**79 events, by impact and country:**

| Impact | USD | EUR | GBP | JPY | CAD | AUD | NZD | CHF | CNY | All | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| High | 1 | 0 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 4 |
| Medium | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 6 |
| Low | 15 | 19 | 10 | 9 | 1 | 4 | 3 | 4 | 0 | 0 | 65 |
| Holiday | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 3 | 0 | 4 |

All High and Medium rows. `Feed date` is the string the JSON carries (explicit `-04:00`); `True UTC` is that instant converted to UTC (`[DateTimeOffset]::Parse(date).UtcDateTime`, measured on the saved body); `Stored` is `event_time` in `booksmart_data.news_items` where the row exists.

| Impact | Country | Feed date | True UTC | Title | Forecast | Previous | Stored |
|---|---|---|---|---|---|---|---|
| Medium | All | 10-04T05:15-04:00 | 10-04 09:15 | OPEC-JMMC Meetings | | | none (F2) |
| Medium | USD | 10-05T10:00-04:00 | 10-05 14:00 | ISM Services PMI | 55.1 | 55.4 | none (F2) |
| High | JPY | 10-06T02:35-04:00 | 10-06 06:35 | BOJ Gov Ueda Speaks | | | 10-06 10:35 (+4h) |
| Medium | CAD | 10-06T10:00-04:00 | 10-06 14:00 | Ivey PMI | 65.2 | 64.3 | none (F2, F3) |
| High | USD | 10-07T14:00-04:00 | 10-07 18:00 | FOMC Meeting Minutes | | | 10-07 22:00 (+4h) |
| Medium | USD | 10-08T08:30-04:00 | 10-08 12:30 | Unemployment Claims | 200K | 197K | none (F2) |
| High | CAD | 10-09T08:30-04:00 | 10-09 12:30 | Employment Change | 9.0K | -41.7K | none (F3) |
| High | CAD | 10-09T08:30-04:00 | 10-09 12:30 | Unemployment Rate | 6.5% | 6.4% | none (F3) |
| Medium | USD | 10-09T10:00-04:00 | 10-09 14:00 | Prelim UoM Consumer Sentiment | 47.6 | 47.8 | none (F2) |
| Medium | USD | 10-09T10:00-04:00 | 10-09 14:00 | Prelim UoM Inflation Expectations | | 4.6% | none (F2) |

Stored rows read at 2026-10-04T15:41:43Z: `BOJ Gov Ueda Speaks` 2026-10-06 10:35:00+00 and `FOMC Meeting Minutes` 2026-10-07 22:00:00+00, both `fetched_at` 2026-10-04 11:40:47Z. Both are exactly 4 hours after the true instant, so D575 holds for this week's rows.
**Three lists for this week:**

| List | Rows |
|---|---|
| A. Listed and dropped by the filter | 77 of 79: every Medium (6), Low (65) and Holiday (4) row, plus the two High CAD rows (F2 and F3) |
| B. Listed, kept, and stored | 2: `BOJ Gov Ueda Speaks` (JPY, High), `FOMC Meeting Minutes` (USD, High) |
| C. Listed, kept by the filter, and absent from the store | none |

A is 2 High CAD (F3) + 6 Medium + 65 Low + 4 Holiday (F2) = 77; with the 2 kept rows the total is 79.

The store's two rows for the week match the logged `Calendar refreshed: 2 high-impact events` (all three products, 10-04T11:36 to 11:40Z) and the feed's post-filter count.

## Q4. How an actual arrives, and on what clock

**What fetched Friday's actuals (measured plus mechanism).**

| Step | Evidence |
|---|---|
| GC's release-day sweep ran at 12:15Z on 2026-10-02 | `booksmart.log` lines 18150-18153: `Running job ... run_macro_actual_sweep (trigger: date[2026-10-02 12:15:00 UTC]` then `Macro actual sweep complete: day=2026-10-02 checked=3` at 12:15:03 |
| The actuals landed at 12:31:42, 12:31:44, 12:31:59 | `Calendar actual recorded: Non-Farm Employment Change (USD) = 29K` etc., lines 18341, 18343, 18353; stored `fetched_at` 12:31:42.9, 12:31:44.3, 12:31:59.4 |
| Telegram posts followed within a second | `Macro actual posted: ...` 12:31:45 to 12:32:00 |

Mechanism, from the code: `sweep_actuals_for_day` (`calendar.py:690-717`) puts each unreleased event of the day into `_pending_checks` and calls `_check_single_actual` at once. That scrapes the FF event page (`_scrape_event_page`, `:853-892`). With no actual yet it retries after 60 s, then every 5 minutes (`:659-670`) until 20 minutes have passed since the entry's timestamp (`:647-657`). A 12:15 start polls to about 12:35, so the 12:30 print was caught on the 12:31 poll. The sweep slots are fixed at 00:15, 06:15, 12:15, 18:15 UTC on each release day (`main.py:4528`), on `event_date` taken from the stored (shifted) rows (`main.py:4485-4491`).

So the arrival clock is the sweep grid and the FF page, not the stored `event_time`. The per-event check (`_schedule_upcoming_checks`, `calendar.py:497-544`) sleeps until stored `event_time + 10 s + up to 20 s jitter`, which for NFP is 16:30:10Z. It did nothing on 10-02: by 16:30 the key had left `_pending_checks` (timed out by the sweeps at 00:26 and 06:37, `:656`, or recorded at 12:31, `:644`), and `_check_single_actual` returns at once when the key is absent (`:579-580`). No `timed out` line exists for 16:30 on 10-02.

**Measured arrival against the true release, from the logs and the store (first `Calendar actual recorded` per event):**

| Event | Stored time | True time (stored minus 4h) | First recorded | Lag |
|---|---|---|---|---|
| NFP, AHE, Unemployment Rate (10-02) | 16:30 | 12:30 | 12:31:42 to 12:31:59 | about 1 min |
| CPI and Core CPI (09-11) | 16:30 | 12:30 | 12:31:20 to 12:31:39 | about 1 min |
| PPI and Core PPI (09-10) | 16:30 | 12:30 | 12:31:57 to 12:32:05 | about 2 min |
| Main Refinancing Rate (09-10) | 16:15 | 12:15 | 12:16:10 | about 1 min |
| Claimant Count (GBP, 09-15) | 10:00 | 06:00 | 06:15:01 | 15 min (waited for the sweep) |
| BOJ Policy Rate (09-18) | 06:30 | 02:30 | 06:15:01 | hours (waited for the sweep) |
| **Core PCE and Final GDP (09-30)** | 16:30 | 12:30 | **18:15:00 and 18:15:02** | **5h45m** |

The Core PCE row is the failure: the 12:15 sweep on 09-30 logged `Actual check timed out` at 12:15:04 for both events (`booksmart.log`, 2026-09-30T12:15:04.048Z and .807Z) and the actuals were recorded only by the 18:15 sweep. Mechanism: `_pending_checks[key]` is stamped at schedule time (`calendar.py:537`) and the 20-minute budget is measured from that stamp (`:582-583`, `:648`). GC's refresh at 2026-09-30T07:50:06Z had re-armed the key about 4h25m before the 12:15 sweep, so the sweep's first attempt found no print and `elapsed > 20 min` ended it with no retry. That causal chain is mechanism, not observed; the log lines are measured.

**Would correcting the stored time change when actuals are fetched? Mechanism only, not run.** On a normal day, little: the per-event check would then wake at about 12:30:10Z instead of 16:30:10Z, but it shares `_pending_checks` with the sweep chain, so it is a parallel extra poll when the 12:15 chain is live and an early return when it isn't. If it wakes with its entry stamped hours earlier, the 20-minute budget is already spent, so it gets one attempt and no retry (`:647-657`). The sweep grid stays the dominant clock. The 09-30 failure mode would remain.

## Q5. What a live chart showed for the payrolls mark in the four hours after the release (mechanism only, none of it observed)

1. **Server.** `news_window_snapshot` (`store.py:365-385`) reads `kind='econ_event'` rows with `event_time` in `[now - 14d, now + 24h)` (`:361-362`, `:294-298`); `ts = _epoch(event_time)` (`:310`). The store's NFP rows have `event_time` 16:30Z, so they entered the window from Thursday 16:30Z. `_poll_news_once` (`websocket/server.py:1174-1202`) broadcasts `NEWS_STATE` when a fingerprint over key, ts, actual, forecast, previous changes; the poll period is 60 s (`server.py:247`). Wired at `main.py:3283-3294`.
2. **Actual.** The store row received its actual at 12:31:42 to 12:31:59Z (Q4), so the fingerprint changed and a `NEWS_STATE` carrying `actual` went out within about 60 s, so by about 12:33 to 13:00Z at the latest.
3. **Client.** `applyNewsState` (`useOverlayData.ts:281-320`) replaces the news list from each snapshot. `newsGroups` (`overlays/pins.ts:637-686`): a release with `p.ts > vb[n-1].time` is clamped onto the live bar when the view is at the live edge (`:648`, `:654-656`) and dropped when the view is scrolled back (`:655`). Before 16:30Z the NFP `ts` (16:30Z) was later than the newest bar, so the mark sat on the live bar, grouped as one tablet with `x3` (`:665-674`), moving right with each new bar, and was not drawn at the 12:30 bar.
4. **State.** `newsStateAt` (`pins.ts:123-127`) returns `released` as soon as `actual !== null`. So after about 12:33Z the tablet was solid with the actual in its card. Before that, `scheduled` (hollow) until `ts + 30 min`.
5. **At 16:30Z** the live bar reached the stored time and the mark stopped moving and stayed on the 16:30 bar, four hours right of the 12:30 move.
6. **Gates.** Nothing draws unless the "Event + signal pins" overlay is on (`pins.ts:143`, default `pins: false` at `frontend/src/store/overlaySettings.ts:174`) and the news gear is on (default `news: true`, `overlaySettings.ts:187`; `pins.ts:158`).

So: with the overlay on and the view at the live edge, a trader saw an NFP tablet riding the live bar from Thursday evening, turning solid at about 12:33Z, and no mark on the 12:30 candle. With the overlay off (the default), nothing. With the view scrolled back, the mark was dropped.

## Q6. D575's citations against the current source

| D575 cite | Today (`file:line`) | Note |
|---|---|---|
| `_ff_to_utc` `:782-817` | `calendar.py:781-817` (decorator `:781`, def `:782`) | unchanged |
| `All Day` and `Tentative` branch `:796-805` | `calendar.py:796-799` (All Day, Tentative, blank) and `:803-805` (no regex match) | unchanged |
| `_tentative_twin_key` `:341-369` | `calendar.py:340-370` (decorator `:340`, def `:341`, ET at `:362-363`) | one line longer |
| FF-date lookup `:597` | `calendar.py:594-598` (ET at `:597`) | unchanged |
| `natural_key` carries the time `:768` | `calendar.py:767-768` build `event_date` and `event_time` from the shifted UTC; the key is `econ_event_natural_key` at `store.py:50-63` (the key string at `:63`), applied at `calendar.py:395` and `:401` | unchanged |
| Supersede path `store.py:111-120` | `store.py:94-127` `_rekey_row` (free-key guard `:110-114`, re-key UPDATE `:115-121`, race handler `:122-127`); entered from `upsert_news_item` at `:220-223`; `supersedes_natural_key` passed at `calendar.py:426` | the cited lines now sit inside the function |
| `FF_XML_URL` `:37` | `calendar.py:37` | unchanged |
| `check_actuals` `:487` | `calendar.py:487-495` | now a deprecated wrapper; **no caller anywhere under `src/`** (grep: `check_actuals` appears only at its definition), so it is not a live reader |

**Every other place under `src/booksmart/news/` that treats a feed date or time as Eastern** (grep of `_ET`, `America/New_York`, `ZoneInfo`, `Eastern`):

| Site | file:line |
|---|---|
| The zone constant | `calendar.py:39` (`_ET`), import `:15` |
| `_ff_to_utc`, three constructions | `calendar.py:798`, `:804`, `:816` |
| `_tentative_twin_key` | `calendar.py:362-363` |
| `_check_single_actual`, FF history date | `calendar.py:597` |
| Docstrings and comments stating the Eastern reading | `calendar.py:345`, `:348-349`, `:594-595`, `:725`, `:760`, `:786`, `:797`, `:829`, `:858` |
| `store.py` | none: no zone logic |

`_parse_event_time` (`calendar.py:894-918`), `_parse_iso` (`:477-485`) and `get_today` (`:685-688`) read stored `event_date` and `event_time` as UTC, which matches the stored convention.

**Every reader of the stored event time or the calendar's upcoming list under `src/booksmart/`:**

| Reader | file:line | D575 named it? | What it does with the time |
|---|---|---|---|
| `ContextEngine` `get_upcoming(hours=4)` | `ai/context_engine.py:247-248` | yes (said `:244`) | brief context; `context["calendar"]` |
| Context meta | `ai/context_engine.py:703-708` | no | freshness meta for the same list |
| Prompt calendar block | `ai/prompt_builder.py:1876-1896` | no | prints name, `minutes_until`, impact, forecast, previous, actual |
| Key-event item within 60 min | `ai/prompt_builder.py:2159-2168` | no | `calendar[0]` `minutes_until <= 60` |
| `calendar_next` builder | `ai/mech_inputs.py:504-521` | no (named only as source) | nearest by `minutes_until` |
| CAUTION line | `ai/mech_directive.py:1175-1185` | yes (said `:1119-1129`) | `minutes_until <= 60` text in the directive |
| Narrative fields | `ai/narrative.py:66-68` | yes (said `:48-50`) | `next_event_*` |
| Weekly schedule and sweeps | `main.py:4554-4559` (`get_upcoming(24*7)`), `:4485-4491` (`_collect_release_days`), `:4518-4542` (sweep slots) | partly | day list from the stored `event_date`, sweeps at 00/06/12/18 :15 |
| Telegram datetime parser | `telegram/formatters.py:89-104` (`_parse_calendar_event_datetime`) | no | reads stored date and time as UTC |
| Telegram macro card | `telegram/formatters.py:1314-1336` (`_macro_event_card`; local time shown at `:1316`, labelled `CAT` at `:1330`) | no | prints the shifted time |
| Weekly and update messages | `telegram/formatters.py:1339-1371`, `:1381-1386` | no | use the card |
| Chart window | `news/store.py:278-316` (`fetch_econ_events_between`), `:365-385` | no | `ts` from `event_time` |
| `NewsStoreReader.get_upcoming` and `get_today` | `news/store.py:410-461` | no | used only when `features.news=off`; no current profile |
| WebSocket "ECONOMIC_CALENDAR" payload | `main.py:4391-4395` per D575, **not present at this sha** | D575 yes | grep shows no construction of `CalendarEvent` anywhere (class at `core/types.py:407`, serializer at `websocket/serializers.py:321-340`, topic names at `websocket/server.py:162`, `:284`); the server's calendar use is holidays only (`server.py:1214-1224`) |

D575's "not a reader: any rule, gate or score on the signal decision path" is consistent with this list (every reader is context text, a directive line, a Telegram message, a sweep schedule or the chart); I did not trace the signal path beyond this grep.

## Open items

1. **Resolved before delivery.** An earlier draft of Q3 listed wrong true-UTC times for ISM Services and FOMC Minutes and raised a false conflict with D575. Re-read from the saved body at 2026-10-04T15:41Z: both stored rows are true time plus 4 hours, as D575 says.
2. **Filter versus feed for past weeks can't be answered.** `thisweek` serves only the current week and `lastweek` and `nextweek` returned 404 (`tasks/news-mark-plan.md:837`). The kept count equals the stored count in every logged week, so nothing the filter kept went missing; whether the feed listed other High events for the week of 2026-09-21 that were dropped is unknown. The operator's "others also didn't show" can be answered only by naming them; Friday's dropped releases are by design the Medium and Low ones.
3. **ISM Manufacturing PMI of 2026-10-01 is not stored** while the 2026-09-01 one is. Cause unknown (rated Medium that week, or dropped).
4. **09-30 actual-check timeout (Q4).** Core PCE and Final GDP actuals were recorded 5h45m late. The mechanism (a re-armed `_pending_checks` stamp spending the 20-minute budget) is read from the code, not run. Independent of D575.
5. **Skipped crons 2026-10-03.** No calendar refresh at 00:05, 00:13, 00:21 on 2026-10-03 and a two-hour wall-clock jump at 00:55Z. Not pursued; outside the question.
6. **Docker logs are no longer a source for history.** The three product containers were recreated 2026-10-04T11:36Z, so the docker logs hold 4 hours; the D: app log files hold the history.
7. **Overlay default** (`pins: false`) and **whether the calendar should keep more than High-impact USD/EUR/GBP/JPY** stay the operator's, as the task file says.

# Section 21 — Economic Calendar

> **Scope:** This section covers `EconomicCalendar` — the Forex Factory XML feed integration, the CME holiday table, `daily_refresh()`, `get_today()`, and the `CalendarEvent` schema.

---

## 21.1 `EconomicCalendar` — Forex Factory XML Feed (Scrape-Based)

**File:** `src/booksmart/news/calendar.py`

`EconomicCalendar` has two data sources:

1. **Forex Factory XML feed** (`https://nfs.faireconomy.media/ff_calendar_thisweek.xml`) — the week's economic events with forecast, previous, and (after release) actual values.
2. **Hardcoded CME holiday table** (`CME_HOLIDAYS`) — US market closures, early closes, and low-liquidity days hard-coded as month/day or nth-weekday rules.

The design choice to use Forex Factory rather than a paid calendar API (Bloomberg, Refinitiv) was driven by cost and simplicity. Forex Factory's XML feed is freely available, well-structured, and covers the high-impact releases that matter across the traded products (CPI, NFP, FOMC, PPI, GDP, Retail Sales, plus ECB/BoE/BoJ policy decisions). The trade-off is that the feed can be unavailable or malformed without warning — all fetch calls are wrapped in `try/except` and calendar failures are non-fatal.

**Country filter:** `COUNTRIES = {"USD", "EUR", "GBP", "JPY"}` — the four majors whose central-bank decisions move gold and the index futures. It was USD-only until 2026-07-25 (S41); the widening admits ECB, BoE and BoJ policy events, which are the most `Tentative`-heavy category on the feed and therefore the ones most exposed to time revisions.

Note that Forex Factory uses **identical titles** across central banks — "Monetary Policy Statement", "Press Conference", "Policy Rate" are emitted verbatim for the Fed, ECB, BoE and BoJ alike. Any surface rendering these events must carry `country`, or the operator cannot tell whose decision they are looking at.

**Impact filter:** Only impact=`"High"` (3-star) events are retained. Medium and low-impact events add noise to AI prompts without contributing meaningful signal context.

---

## 21.2 `daily_refresh` Cron Job and `get_today()` Interface

**File:** `src/booksmart/news/calendar.py` — `daily_refresh()`

`daily_refresh()` is called by the APScheduler cron job at 00:05 UTC each day (`main.py` registers it via `Scheduler.add_cron_job(calendar.daily_refresh, hour=0, minute=5, job_id="calendar_daily")`). It:

1. Fetches and parses the Forex Factory XML feed via `_fetch_ff_xml()`
2. Clears `_events` and repopulates it with high-impact events from the `COUNTRIES` set
3. Calls `_schedule_upcoming_checks()` to schedule actuals-refresh tasks for each event

The events are stored as raw dicts in `_events` (a `deque(maxlen=200)`). The 200-item cap is a safeguard against memory growth if the feed returns unexpectedly large payloads — a normal week has 10–20 high-impact events.

### `get_today()` Interface

The primary read interface for other components is `get_today()` (synchronous), which filters `_events` to the current date and returns a list of `CalendarEvent`-compatible dicts. `ContextEngine` calls `calendar.get_upcoming(hours=4)` which further filters to events within the next 4 hours.

**Warning:** `get_today()` is based on the ET (Eastern Time) date, not UTC. A call at 23:30 UTC (18:30 ET) on Monday returns Monday's events, not Tuesday's. This is intentional — economic events are scheduled in ET and the AI prompt should reference them in the context of the current ET trading day.

---

## 21.3 `CalendarEvent` Schema and Impact Level Definitions

**File:** `src/booksmart/core/types.py` — `CalendarEvent`

Each calendar event is a dataclass with the following fields:

| Field | Type | Description |
|---|---|---|
| `event_id` | `str` | Forex Factory event identifier |
| `title` | `str` | Event name (e.g. `"Core CPI m/m"`) |
| `country` | `str` | Currency code — one of `USD`, `EUR`, `GBP`, `JPY` |
| `date` | `date` | Event date |
| `time` | `str` | Event time in ET (e.g. `"8:30am"`) |
| `impact` | `int` | Numeric impact: 3=High, 2=Medium, 1=Low, 0=Holiday |
| `forecast` | `str \| None` | Consensus forecast value |
| `previous` | `str \| None` | Previous release value |
| `actual` | `str \| None` | Actual value (populated after release) |

The `actual` field is populated by `check_actuals()`, which scrapes the Forex Factory event page after the scheduled release time. This is used to provide the AI with post-release context (e.g. "CPI came in at 0.4% vs 0.3% forecast") during killzone sessions that follow the release.

### CME Holiday Table

The `CME_HOLIDAYS` list defines three holiday types for AI signal generation and trading restriction logic:

| Type | Effect on Trading |
|---|---|
| `"CLOSED"` | Market closed — signal generation blocked entirely |
| `"EARLY_CLOSE"` | Market closes before normal hours — `0.7×` confidence adjustment |
| `"LOW_LIQUIDITY"` | Bank holiday / reduced participation — `0.8×` confidence adjustment |

Holidays with a `"day"` key use fixed calendar dates (e.g. Christmas Day = December 25). Holidays with a `"weekday"` + `"n"` key use nth-weekday rules (e.g. MLK Day = 3rd Monday in January, `n=3`). Memorial Day uses `n=-1` for the last Monday in May.

**Design Decision:** The CME holiday table is hardcoded rather than sourced from an API because CME's official holiday schedule changes rarely (once per year at most) and the consequences of an API failure here — missing a market closure — are severe. Hard-coded correctness is preferred over dynamic correctness in this case.

**Warning:** The holiday table must be manually reviewed and updated each January for the upcoming year. Missing a `CLOSED` day will cause the AI to generate signals on a dark market. Missing an `EARLY_CLOSE` will result in full-confidence signals that expire before the close.

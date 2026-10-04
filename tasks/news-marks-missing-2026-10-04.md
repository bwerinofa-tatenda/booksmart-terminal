# News marks missing from the chart on Friday 2026-10-02

```
STATUS: IN PROGRESS, read-only. Two causes are measured. One question is out with an investigator: which releases the calendar keeps, and whether it missed any it should have kept.
LAST UPDATED: 2026-10-04T15:28:48Z (pasted), by the dispatching session
DONE:
- Phase 0, the record: D575 (`docs/work-inventory.md`, 2026-09-21) already holds the time fault. No other prior claim on the chart's news marks was found.
- Phase 1, the probe: what `booksmart_data.news_items` holds for the week, below.
- The look in the operator's tab, 15:25Z to 15:27Z: the overlay state on each product, and where the mark draws on ES with the overlay ticked.
NEXT: `sonnet-investigator` (Sonnet 5.5 at high) is out, dispatched 15:29Z, reading commit `e64694ff`. Its report goes to `tasks/news-marks-missing-2026-10-04-store.md`; `ls tasks/news-marks-missing-2026-10-04-store.md` shows whether it left one. Its scope is Q1 to Q6 below, read-only: the source under `src/booksmart/news/`, the database, the container logs, and at most one request to the calendar feed. When it returns: file the report, re-check its load-bearing claims, answer the operator, then dispatch `opus-planner` for the fix with D575's row and the report as its inputs. The plan ends the work; the fix needs a go in words.
DECIDED:
- The two measured causes came from this session's own probes, so no diagnosis leg is dispatched for them. What is left is fact-finding (which filters sit between the feed and the store, what the logs say), so it goes to `sonnet-investigator`. If it ends on a choice among causes, it stops with OPEN "needs `opus-diagnoser`".
- This session ticked "Event + signal pins" on ES once and unticked it again. It is a chart operation of the same kind as the session shading tick of the earlier look.
- D575's deferral was mine, with a trigger. The operator meeting the fault on the chart is reason enough to lift it, so the fix is planned now and no longer waits for a deploy batch that touches `news/`.
OPEN:
- Whether the "Event + signal pins" overlay should be on by default. It is how the chart looks, so it is the operator's.
- Whether the calendar should keep more than high-impact releases. The same.
```

## What was asked

> Also tell me why the news events on friday didnt show on the chart, nfp for example there were other that also didnt show? this may also need a fix

## Premises

| Claim | Label | Evidence | When |
|---|---|---|---|
| The store holds Friday's three NFP rows, with their actuals, at 16:30Z | measured | `select event_time, impact, country, title, forecast, actual, first_seen_by, fetched_at from booksmart_data.news_items where kind='econ_event' and event_time >= '2026-09-14'`: Non-Farm Employment Change 29K, Average Hourly Earnings m/m 0.1%, Unemployment Rate 4.2%, all at `2026-10-02 16:30:00+00` | 2026-10-04 |
| The true release was at 12:30Z | mechanism | 08:30 Eastern is 12:30Z in October; the same rows' `fetched_at` is 12:31:43Z to 12:31:59Z, the minute the numbers printed | 2026-10-04 |
| Every econ row stored since 2026-09-14 has impact 3 | measured | The same query: 23 rows, all `impact = 3` | 2026-10-04 |
| The week of 2026-09-28 holds five econ rows, and the week of 2026-09-21 holds one | measured | `select kind, source, date_trunc('week', event_time)::date, count(*) ... group by 1,2,3`: 5 and 1, against 10 and 15 in the two weeks before | 2026-10-04 |
| The chart's news window is 14 days back and 24 hours ahead, read from the store | mechanism | `src/booksmart/news/store.py:361-385` | 2026-10-04 |
| The news mark draws only when the "Event + signal pins" overlay is on, and that overlay is off by default | mechanism | `frontend/src/features/chart/overlays/pins.ts:143` (`if (!dc.ov.pins) return`); `frontend/src/store/overlaySettings.ts:174` (`pins: false`) | 2026-10-04 |
| The overlay was unticked on ES and ticked on NQ and GC | observed | The OVERLAYS menu on each product in the operator's tab, 15:25Z to 15:27Z. Who set each isn't known. | 2026-10-04 |
| With the overlay ticked on ES, the NFP mark draws at 18:30 on the axis, which is 16:30Z | observed | A `$` tablet with `x3` under the 18:30 bar; its card reads "AVERAGE HOURLY EARNINGS M/M, USD High, Actual 0.1%, Fc 0.3%, Prev 0.3%, +2 more this bar, 18:30:00 Non-Farm Employment Change, 18:30:00 Unemployment Rate". The move itself is the candle at 14:30 on the axis. | 2026-10-04 |

## What is established

| Why a mark was missing | Where | Kind |
|---|---|---|
| The release is stored four hours late (five in winter), so its mark sits four hours to the right of the move it caused. On Friday the NFP candle is at 14:30 on the axis and the mark at 18:30. | All three products | D575: `_ff_to_utc` in `src/booksmart/news/calendar.py` reads the feed's UTC wall times as Eastern. Deferred on 2026-09-21 with a trigger. |
| The overlay that draws news marks was off | ES | A setting, off by default, kept per product in the browser |

## What isn't established yet

The operator also said other releases didn't show. The store keeps high-impact rows only, and two
recent weeks are thin. Whether that is the calendar's own filter or fetches that failed isn't
measured. Friday itself holds only the three NFP rows.

## Questions for the investigator

- Q1. Every filter between the feed and the store, with `file:line`: impact, country, keyword
  lists, date window. Which releases are kept and which are dropped.
- Q2. Whether the thin weeks are the filter or failed fetches: the fetch cadence, which products
  fetch, and every failure or rate-limit line for the calendar fetch in the container logs.
- Q3. This week's feed beside this week's store, from at most one request to the feed's JSON
  serialisation: which listed releases the filter drops, which are stored, and which the filter
  keeps and the store lacks.
- Q4. How an actual arrives and on what clock, given that Friday's arrived at the true release
  minute while the stored time was four hours later.
- Q5. What a live chart showed between 12:30Z and 16:30Z on Friday, from the code path.
- Q6. D575's citations re-read against the current source, every other Eastern-zone date site
  under `news/`, and every reader of the stored time.

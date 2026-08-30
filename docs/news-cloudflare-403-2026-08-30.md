# News pipeline dark since Monday — Cloudflare 403 on forexfactory.com

Diagnosis only. No fix applied; the operator asked to stop before planning.

**Reported** 2026-08-30 by the operator: the Telegram news thread last posted on Monday, while
Forex Factory listed high-impact USD events on Wednesday and Friday.

## Verdict

`www.forexfactory.com` now returns **HTTP 403 behind a Cloudflare interstitial** to every request
the calendar makes. The XML feed lives on a *different host* (`nfs.faireconomy.media`) and is
unaffected, so the calendar still knows about every event and still posts the Monday schedule. Both
paths that reach the HTML site are dead, and both fail silently.

| Path | Host | Status | Telegram effect |
|---|---|---|---|
| `_fetch_ff_xml` | `nfs.faireconomy.media` | **200**, 38,512 bytes | weekly schedule still posts (Monday) |
| `_scrape_event_page` | `www.forexfactory.com` | **403**, Cloudflare | no `actual` ever recorded, so no release message |
| `fetch_breaking_news` | `www.forexfactory.com/news` | **403**, Cloudflare | no daily breaking-news digest |

The Monday post is the weekly macro schedule, built from XML. Everything the operator expected on
Wednesday and Friday is a release message, and a release message is emitted only when an `actual`
arrives. None ever does.

## Probe and evidence

Prediction stated before running: if the pipeline were healthy, `news_items` would hold high-impact
USD rows dated Wed 2026-08-26 and Fri 2026-08-28, each carrying a non-null `actual`.

```sql
select kind, source, count(*) n, count(actual) with_actual
from booksmart_data.news_items where event_time >= '2026-08-23' group by 1,2;
--  econ_event | forexfactory_xml | 9 | 0
```

Every event is stored. **Not one of the nine has an `actual`.** The four the operator named are all
present, all with a usable `url`:

```
 Wed 08-26 16:30 | USD | 3 | Core PCE Price Index m/m           | - | NQ
 Wed 08-26 16:30 | USD | 3 | Prelim GDP q/q                     | - | NQ
 Fri 08-28 18:00 | USD | 3 | Fed Chairman Warsh Speaks          | - | NQ
 Fri 08-28 18:00 | USD | 3 | Prelim Benchmark Payrolls Revision | - | NQ
```

Driving the production scrape path against two of those URLs returns `None` for both, on a 403
whose body is `<title>Just a moment...</title>` — the Cloudflare challenge page.

**The control**, which is what makes this a finding rather than a local network artifact: the same
three requests issued from inside `booksmart-booksmart-1` reproduce it exactly.

```
CONTAINER 403 5823  /calendar/85-us-core-pce-price-index-mm
CONTAINER 403 5678  /news
CONTAINER XML 200 38512
```

Production logs carry the matching outcomes, naming the exact four events:

```
"Actual check timed out for ('2026-08-26','16:30','USD','core pce price index m/m') — release likely postponed"
"Actual check timed out for ('2026-08-26','16:30','USD','prelim gdp q/q')"
"Actual check timed out for ('2026-08-28','18:00','USD','fed chairman warsh speaks')"
"Actual check timed out for ('2026-08-28','18:00','USD','prelim benchmark payrolls revision')"
"Breaking news fetch failed: HTTP 403"          2026-08-28T21:00:03Z
"Weekly macro schedule already posted for 2026-W35"
```

## Ruled out

Each of these was tested, not reasoned about. They are recorded because a ruled-out cause is worth
as much as the found one.

- **XML fetch failing or rate-limited.** Live fetch returns 200 with 15 high-impact events. The S27
  429 retry never fires.
- **Events not reaching the store.** All nine rows are present, `first_seen_by = NQ`.
- **Missing `url` on the event.** Every row carries a well-formed calendar URL.
- **`features.news` not set to `broadcast`.** The checks are scheduled and do run; they run and get
  403. The timeout warnings prove the scheduler reached them.
- **The weekly post suppressing later posts.** `mark_weekly_posted` gates only the weekly schedule.
  Release messages run through a separate callback.
- **A host-IP block on this machine only.** Refuted by the container control above.

## Two things worth naming beyond the root cause

**The log misattributes.** `Actual check timed out ... release likely postponed` is what an operator
reads when the truth is "we are blocked by Cloudflare". `_scrape_event_page` swallows the status
code with a bare `return None` at the `!= 200` branch and logs nothing, so the HTTP status never
reaches a log line. This is the `diagnose` trap of trusting a log line's attribution: the message is
about the *release*, and the failure is in *our* client.

**Two failures, one cause, and the second is not what was reported.** The daily breaking-news digest
at 21:00/22:00 UTC has been failing on the same 403. It logs honestly, but nobody was watching, so
it went unnoticed until this investigation. Whatever fix lands must cover both paths, not only the
release scrape.

## Not established

- **When it started.** The retained log window does not reach far enough back to date the first 403.
  `news_items` cannot answer it either, because a never-filled `actual` leaves no timestamp.
- **Whether Cloudflare is blocking the datacentre IP, the client fingerprint, or both.** That
  distinction decides the fix and has not been measured.

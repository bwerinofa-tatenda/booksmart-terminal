# Leg brief: calendar effects on our own tape

## Amendments, 2026-09-07, after legs 1 and 2 landed

These override anything below that disagrees with them.

1. **Do not compute expiration dates yourself.** Leg 2 has produced them. Read the dated table in
   `docs/mech-calendar/2026-09-07/exchange-calendars.md` and use it. Item 3 below tells you to
   derive dates from the exchange rule or the chain, and that instruction is now superseded. Note
   the two June expirations, 2026 and 2027, that shift off Juneteenth by two different mechanisms;
   they are in that report and a naive third-Friday assumption gets both wrong.
2. **The ES and NQ options this system ingests are CBOE SPX and NDX chains, not CME ES and NQ
   options.** That does not change what you measure, because you are measuring the price of the
   futures, but it does change how you write the finding: say "third Friday" and "quad witch" as
   calendar dates, and do not assert which options pool caused an effect. Attribution is leg 4's
   job.
3. **Do not read `AGENTS.md` in full.** The rules that bind you are quoted at the end of this file.
   Read only what you need for the database work.
4. **Nested dispatch is forbidden.** This leg runs alone.
5. **Write the report incrementally**, section by section, as each measurement finishes. A
   half-written file on disk is recoverable and an unwritten one is not.
6. **Record `git rev-parse HEAD` in your report header** so citations resolve against the revision
   you read.
7. **If the database is unreachable, say so and stop.** Do not substitute reasoning for a
   measurement. A blocked probe named plainly is a useful result; an inferred one is not.

Dispatched 2026-09-07 as a `general-purpose` agent on Opus 5, effort inherited from the session.
Report path: `docs/mech-calendar/2026-09-07/tape-calendar-effects.md`. A finished report ends with
the verdict table (`effect | product | measured ratio | n | survives hour control? | verdict`) and
a short section on what a mech rule can and cannot say. If the file is absent or stops before that
table, re-dispatch this brief fresh; do not resume the dead agent. Docker must be up.

## Prompt, verbatim

You are one of three research legs for a BookSmart planning task. Repo: `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`. Read `AGENTS.md` first (whole; it carries the DB and shell traps you will hit, especially the "An absence is not a finding" bullet and the schema notes), then `tasks/mech-calendar-opex-2026-09-07.md` for the task, then `docs/trader-manual/findings/timing-study-2026-08-04.md` sections 0 to 2 for the controls a study on these bars must run, and ledger entries 8.21 and 8.23 in `docs/market-dynamics-ledger.md` (grep `^## 8.21` and `^## 8.23` for the lines, Read from there).

The task: the mechanical brief synthesizer is to gain calendar awareness (weekday, month-end, options expiration days, quad-witch week), and a rule with no evidence behind it is not written. Your job is the EVIDENCE FROM OUR OWN TAPE. Write ONE report to `docs/mech-calendar/2026-09-07/tape-calendar-effects.md` (create the directory if it does not exist) and return a five-line summary. The report is the deliverable. Read-only: edit nothing under `src/`.

Measure, per product (GC, ES, NQ), on `minute_bars` with `source='history'` only (the timing study's reason: live bars carry feed outages that are not uniform across the clock), bars end-labelled, in US Eastern time, with the same three controls the timing study ran (timezone hole at 17:00 ET, end-labelling, coverage per present bar):
1. **Day of week.** Volume and range per present bar, by weekday, as a ratio to the product's all-week average; also RTH only (09:30 to 16:00 ET) separately. State the prediction before you run it: the course document the operator uses says Friday ATR is 60 to 80 percent of Wednesday's and Friday afternoon breakouts fail; ledger 8.21 says hour of day dominates, so weekday effects must be measured within an hour band or they are confounded.
2. **Month end and quarter end.** The last three trading days of a month, and the last five of a quarter, against ordinary days, same normalisation and same hour-band control. The sample runs from about 2026-02 to now, so name the number of month-ends and quarter-ends in it and do not round a thin sample into a finding.
3. **Options expiration days.** ES and NQ: the monthly third Friday, the quad-witch Fridays (the third Friday of March and June 2026 are in the sample; September's is 09-18 and is not), and ordinary Fridays, against Mondays to Thursdays. Look at the whole day and at the last two hours of RTH, volume, range, and whether price closes near the day's midpoint (a pinning proxy: distance of the 16:00 close from the day's VWAP or midpoint, in ATR units) on expiry days versus not. GC: COMEX gold monthly option expiry days. Compute the dates from the exchange rule if you can source it, or from the persisted options chain's expiration dates in the database (find the table via `information_schema.tables where table_name ilike '%option%'`), and say which you used.
4. **The day after monthly opex.** Range and volume on the Monday after the third Friday against other Mondays, ES and NQ.
5. **Hour-band interaction.** For any weekday or expiry effect you find, show it within the 09:30 to 10:30 and the 14:00 to 16:00 ET bands separately, so an effect that is just a different mix of hours is exposed as one.

For every measurement: state the prediction, paste the SQL and its output, give n, and say whether the effect survives the hour-band control. Report inconclusive as inconclusive. Ledger 8.23 says a day holds about 26 independent hour-observations, so a 7-month sample has roughly 30 Fridays per product and 7 monthly expiries; treat anything on 7 observations as a description, not a finding. Close with a table `effect | product | measured ratio | n | survives hour control? | verdict (finding / description / inconclusive)`, and one short section on what a deterministic mech rule could safely say on this evidence and what it cannot.

Run SQL from PowerShell, never the Bash tool: `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "<sql>"`. The database is `booksmart`; there are three schemas (`public`, `booksmart_data`, `research`), and `minute_bars` may not be where you expect, so ask the catalog first. `minute_bars` holds ONE contract per product at a time and a contract roll changes the volume level; check the instrument column and the volume series before pooling across a roll. A query returning zero rows is never evidence of absence: state what the healthy case returns for that query before reading a zero.

Rules that bind: read files with `Read`, search with `Grep` and `Glob`, never `cat`, `head`, `tail` or `sed -n`. Never open `.env.prod` or `.env.staging` with any tool. Label every claim measured / mechanism / observed. Write ordinary careful technical English; no em dashes; no emoji. The host clock is UTC+2; today is 2026-09-07, a US holiday.

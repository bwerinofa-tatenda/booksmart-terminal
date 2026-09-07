# Leg brief: the exchange expiration calendars

Leg 2 of 4. Dispatched 2026-09-07 as a `general-purpose` agent on **Sonnet**, effort inherited from
the session. Report path: `docs/mech-calendar/2026-09-07/exchange-calendars.md`. A finished report
ends with a `## Rules as code` section. If the file is absent or stops before that section,
re-dispatch this brief fresh; do not resume the dead agent.

This is the transcription half of what was originally one research leg. The judgement half, what
the evidence says these dates DO to price, is leg 4 and is not this leg's job. Say what the rule
is and where it is published. Do not argue about whether it matters.

Nested dispatch is forbidden. Do not spawn a subagent.

## Prompt, verbatim

You are leg 2 of a BookSmart planning task. Repo: `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`. Do NOT read `AGENTS.md` in full; the parts that bind you are quoted at the bottom of this brief. Read `tasks/mech-calendar-opex-2026-09-07.md` sections 1 and 2 only, for the task and its premises.

The task: BookSmart's mechanical brief synthesizer is to gain calendar awareness, including options expiration and days to expiry. Your job is to establish, from the exchanges themselves, WHAT THE EXPIRATION CALENDAR ACTUALLY IS for the three products this system trades. Write ONE report to `docs/mech-calendar/2026-09-07/exchange-calendars.md` and return a five-line summary. The report is the deliverable. Read-only: edit nothing under `src/`.

Every rule you state carries the URL you took it from, and where possible the CME rulebook chapter number. Where a source is a vendor or a broker rather than the exchange, say so, because those are wrong often enough to matter. Where you cannot source something, write "not sourced" and move on; do not reason it out and present the result as a rule.

Cover these, in this order.

1. **COMEX gold options (OG) on GC futures.** The termination rule, verbatim from the CME rulebook or the contract specs page. This repo already implements a rule at `src/booksmart/core/contract_calendar.py:547` (`calculate_option_expiry`), documented as "the 4th-to-last business day of the month PRIOR to the contract month; when that day is a Friday, or the day before a holiday, it walks back one business day", and pinned by `tests/options/test_gc_monthly_candidates.py` to OGQ6 2026-07-28, OGU6 2026-08-26, OGV6 2026-09-24 and OGZ6 2026-11-24. **Your job is to confirm or refute that against the exchange, and to say whether the Friday walk-back clause and the holiday clause are really the published rule or an approximation of it.** This matters because the holiday clause is not exercised by any stored chain, so nothing in the repo tests it. Also cover the WEEKLY gold options (the `OG1`-style Friday families and the `G1M`/`G1T`/`G1W`/`G1R` Monday-to-Thursday families) and give their termination rule too.

2. **CME equity index options on ES and NQ futures.** These are the ones the operator called out as mattering most. Give the full family: the quarterly options that expire with the futures on the third Friday of March, June, September and December; the serial monthly options on the other months; the weekly Friday options (EW1 to EW4 style); and the Monday, Tuesday, Wednesday and Thursday weeklies if they exist for these products. For each: the termination day, the termination TIME, and critically whether settlement is AM or PM. The AM/PM distinction is the point of this item, because an AM-settled quarterly stops trading the night before and its gamma is gone at the open, while a PM-settled weekly holds gamma into the close, and a mechanical rule that treats them alike will be wrong on exactly the days that matter most.

3. **Quad witching.** Define it precisely, name which four instruments expire, and give the 2026 and 2027 dates. Say what is actually simultaneous and what is merely nearby, since the popular description and the exchange mechanics differ.

4. **A dated table, 2026-01 through 2027-12.** Columns: date, weekday, product (GC / ES / NQ), expiration family, AM or PM settled, quad-witch flag. This is the artifact the rest of the task consumes, so it is worth more than the prose around it. If the range is too large to complete, do 2026-02 through 2027-03 in full rather than all of it in part, and say where you stopped.

5. **The CME holiday calendar for 2026 and 2027**, and specifically which holidays shift any expiration in your table.

6. **The underlying futures roll dates** for GC, ES and NQ over the same window, and their relationship to the option expirations. GC's option expires in the month before its contract month, so the two are far apart; the equity index ones are closer. Say which.

Close with `## Rules as code`: for each product, the termination rule written as an unambiguous algorithm a Python function could implement, in the form "start from X, count back N business days, apply clause Y", plus the exact edge cases (holidays, Fridays, month boundaries, year boundaries) that a naive implementation gets wrong. Name any place where the published rule is genuinely ambiguous.

Rules that bind you, and they override any default you have: read files with `Read`, search with `Grep` and `Glob`, never `cat`, `head`, `tail` or `sed -n`. Never open `.env.prod` or `.env.staging` with any tool, and never run `docker compose config`, which prints it in full. Write ordinary careful technical English for a reader whose English is a third language. No em dashes, no en dashes, no emoji. Label every claim as sourced (with the URL) or not sourced. Today is 2026-09-07 and it is a US holiday weekend; the host clock is UTC+2, so a `Z` timestamp from the shell reads two hours fast. You have web access: use it, and prefer cmegroup.com over any secondary source.

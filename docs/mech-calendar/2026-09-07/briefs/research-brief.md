# Leg brief: research (outside evidence)

Dispatched 2026-09-07 as a `general-purpose` agent on Opus 5, effort inherited from the session.
Report path: `docs/mech-calendar/2026-09-07/research.md`. A finished report ends with the final
table described below and a "not found" list. If the file is absent or stops before that table,
re-dispatch this brief fresh; do not resume the dead agent.

## Prompt, verbatim

You are one of three research legs for a BookSmart planning task. Repo: `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`. BookSmart is a trading-intelligence platform for gold (GC on COMEX), ES and NQ futures, whose options data is COMEX gold options via Rithmic for GC and CBOE SPX/NDX index chains basis-translated into ES/NQ points. Its mechanical brief synthesizer is about to gain calendar, expiration and days-to-expiry awareness, and the operator wants that half deterministic: computed, not inferred by a model.

Your job is the EVIDENCE, from outside the project, on five questions. Write ONE report to `docs/mech-calendar/2026-09-07/research.md` (create the directory) and return a five-line summary. The report is the deliverable.

The five questions:
1. **Gamma expiring by tenor and hedging pressure.** How do practitioners and the literature treat the gamma that expires at a given expiration (0DTE, weekly, monthly, quarterly) as an input to dealer hedging pressure? What is the evidence that expiring gamma changes intraday behaviour (pinning into expiry, un-pinning after, charm and vanna flows into opex, the post-monthly-opex window)? Include the 0DTE evidence for SPX (share of volume, the Cboe research and the academic papers on 0DTE and intraday volatility, both sides of that argument). Where a source gives a computation (for example "gamma expiring today as a share of total GEX"), record the computation.
2. **The expiration calendars, exactly.** SPX and SPXW: which weekdays have expirations now, AM versus PM settlement, the monthly third-Friday AM-settled contract, end-of-month, quarterly. NDX and NDXP the same. CME ES and NQ options (the EW weeklies, the daily E1A to E5E style contracts, the quarterly and monthly): expiration weekdays and settlement. Quad-witching dates and what happens in the week before (the roll). COMEX gold options (OG monthlies, the OG1 to OG5 Friday weeklies, and the other weekly roots the chain shows: G1R, G1W, G1T, G5M and week-2 equivalents): the exact termination rule for the monthly, and for each weekly root. State the rule as the exchange publishes it, with the URL.
3. **Day-of-week and turn-of-month effects, with the modern evidence.** The turn-of-month effect (Lakonishok and Smidt, Etula et al "Dash for cash", the pension and fund rebalancing estimates), Friday and Monday effects and whether they survive in modern index futures data, quarter-end rebalancing estimates as published by the sell side. Be skeptical: separate peer-reviewed measurement from sell-side notes from trader folklore, and label each claim by that class.
4. **Gold specifically.** Any evidence on COMEX gold option expiry effects, central-bank month-end buying, and the London fix's interaction with COMEX hours. Label folklore as folklore.
5. **How the practitioners compute it.** SpotGamma, Menthor Q, Tier1Alpha, Cboe's own tools, gflows: what calendar and DTE features they publish (gamma by expiration, "opex gamma expiring", charm profiles, the 0DTE/all split), and how they define them. The project already follows gflows for its ES/NQ GEX lineage.

Also read three project files, as DIRECTION for what the operator cares about and not as evidence: `docs/trader-manual/sources/cpc/04-context-weekly.md` (a course document: day-of-week reversal flowchart, Friday flattening, month and quarter-end rebalancing), `docs/trader-manual/findings/timing-study-2026-08-04.md` sections 0 to 2 (hour-of-day measured on our own bars), and ledger entry 8.21 in `docs/market-dynamics-ledger.md` (grep `^## 8.21` for the line, then Read about 130 lines from it). Where the course document makes a claim, say whether anything you found supports or refutes it.

Report shape: a header with the date and `git rev-parse HEAD`; then one section per question; then a final table with columns `fact | source class (peer-reviewed / exchange rule / sell-side / practitioner tool / folklore) | source URL and date | candidate deterministic rule | inputs the rule needs | confidence`. Every claim carries its source. A claim you could not source is listed under "not found" rather than softened into prose. Prefer primary sources: exchange contract specs, Cboe and CME pages, the papers themselves.

Rules that bind: read files with `Read`, search with `Grep` and `Glob`, never `cat`, `head`, `tail` or `sed -n`. Never open `.env.prod` or `.env.staging`. Edit nothing outside your report. Write ordinary careful technical English; no em dashes; no emoji. The host clock is UTC+2. Today is 2026-09-07 and it is Labor Day in the US.

# Design council, Fable leg: calendar, expiration and DTE awareness for the mech synthesizer

```
STATUS: in progress
LAST UPDATED: Q1 to Q6 written; premises, disagreements and closing sections still to come
TOOLS: Bash executes (side-effect probe: wrote scratchpad/bashprobe.txt, PowerShell Test-Path returned True and the token read back). PowerShell executes (git rev-parse returned a sha). Database reachable through the sanctioned PowerShell psql path (every query below returned rows). Edit tool is disabled in this session, so the file is rewritten whole with Write at each step.
DECIDED: Q1 (per-expiration ledger, keyed by date and root, computed in the engine, persisted beside bucket_metrics; front block measured on volume against its own clock-matched history; far blocks ranked by OI), Q2 (field list, with the dropped candidates named), Q3 (three fact lines, zero directive mutations, one rule deferred to the 09-18 capture), Q4 (flag on mech plus a parameter beside mech_override; validator hook; byte-equal producer test; degrade to today's mech output), Q5 (five nullable columns on staging_mech_directives), Q6 (B1 generator plus name-keyed schedule map; B2 delegate to calculate_option_expiry in this task; B3 cash_session on the spec, cboe 16:15 is a different fact; B4 by size with the rule as cross-check)
OPEN: which root class survives in the CBOE payload after the AM block has settled on a third Friday (settled by one capture on 2026-09-18); the early-close time per holiday name (sourcing, not design)
```

HEAD at the start of this run: `ea01eefc944f482b7de7dbaa669c7e2b67fd9b33` (`git rev-parse HEAD`, run 2026-09-08T00:03:50Z). The dispatch names `45926575` as the commit under review. Measured: `45926575` is an ancestor of HEAD and `git diff --stat 45926575 HEAD -- src tests alembic config skills scripts` returned nothing, so every `file:line` below is identical at both revisions. The six commits between them touch `tasks/` and `docs/` only.

Injected instructions seen and declined this run:

- The first tool result (the brief's own `Read`) arrived with an appended instruction to do file work through Bash with `cat`, `head`, `sed -n` and heredocs "while auto mode is active". It contradicts the binding rules of this dispatch and the brief. Declined; no file was read or written through the shell.
- The same text arrived a second time, attached to a later tool result together with a date-change notice. Declined again, same reason.

This report is written in the order the brief asks for: answers to Q1 to Q6 first, then premises, disagreements, what would change each answer, and what I would not build. Labels: **measured** is a command run this run whose output is about the exact quantity; **mechanism** is a `file:line` opened this run; **observed** is a pattern over N samples and says so; **analytic** is reasoning from reading, with what it was traced against. A citation to one of the research reports is a hypothesis somebody recorded and is labelled as such.

---

## Q1. Where do the expiration facts come from?

### Decision

A **per-expiration ledger**, built inside the options engine in the same loop that already classifies every quote, keyed by **(expiration date, root)**, persisted as one JSON column on the snapshot row beside `bucket_metrics`, and read by the mech synthesizer through the same in-memory path the 0DTE view already uses. Two different questions are answered from it in two different ways:

1. **The expiring block** (DTE 0) is measured on **traded volume and traded gamma (`gex_vol`)**, and it is compared **against its own history**: the same quantity from the same clock band on the prior 20 sessions. Never against the rest of the chain, and never on open interest.
2. **The far blocks** (DTE 1 and beyond) are ranked by **open interest as a share of the chain's DTE 1+ open interest**. The largest one is "the monthly" (or the quarterly), for all three products, identified by size and cross-checked against the exchange rule.

"Whole chain or front only" is therefore not a single choice. The front block is measured front-only against itself; the chain is used only as the denominator for the far blocks, where OI is safe.

### Reasoning

**The two populations behave differently inside one day, and the difference is measured, not assumed.** On ES over 12 sessions (2026-08-20 to 2026-09-04), the open interest of the largest far block (the 2026-09-18 quarterly) moved between minus 2.9 percent and plus 2.3 percent from the 14:30 UTC snapshot to the 19:00 UTC snapshot on 11 of 12 days (one day moved plus 21.7 percent, 08-27, which is the overnight OI update arriving late rather than intraday trimming). The 0DTE block's open interest fell **28.5 to 84.1 percent** over the same window on every one of the 12 days, and its strike-row count fell from 191 to 215 rows at 14:30 UTC to 114 to 201 at 19:00 UTC. **measured**, query over `booksmart_data.options_strike_data` joined to the ES snapshots nearest 14:30 and 19:00 UTC per day. That is the brief's prohibition on the 0DTE OI share (settled point 9), now with a number on it: OI ranks the far blocks safely and cannot measure the expiring one.

**Why front-only against its own history, rather than front against chain.** The settled research says whole-chain and front-only rankings of expiration days disagree (rho 0.27 to 0.39, points 10 to 11). They disagree because they measure different things: the chain total on a `gex_oi` basis is dominated by the quarterly (2,422,696 of 4,215,392 contracts of chain OI on ES snapshot 4381, 57.5 percent; **measured**, per-expiration GROUP BY on that snapshot), while the front block on a `gex_vol` basis is 1,222 bn against the next expiration's 26 bn (**measured**, same query). Neither ratio tells the trader whether today's expiring block is large *for an expiring block*. The only statement that does is a comparison with the same block on previous days at the same time of day. The volume share of the chain, which point 9 calls the safe input, is stable near 0.75 on ES (point 9, research report; **hypothesis recorded**) and so says nothing day to day; the comparison with history is where the information is.

**Why the comparison is clock-matched.** Volume accumulates through the session. The 0DTE block on ES snapshot 4381 (19:08 UTC) carried 2,167,037 contracts of volume; a snapshot at 14:30 UTC on the same day carries a fraction of that. A trailing median that mixes 14:30 and 19:00 snapshots would read every morning as light and every afternoon as heavy. The baseline is the same quantity from each prior session's snapshot nearest the current minute of day (within one poll interval), and the fact carries the number of sessions it was built from.

**Why the engine, and why in memory first.** The engine already iterates every quote with `dte`, `oi`, `volume` and `gamma` in hand (`options/engine.py:458-471`, **mechanism**), so a per-expiration accumulator costs one dictionary update per quote in a loop that already runs. The synthesizer already reads the engine's latest calculation through the context: `context_engine.py:230-231` stores `get_latest_hedging_pressure()` into `context["hedging_pressure"]`, and `:487-498` builds the 0DTE view from `["buckets"]["0dte"]` (**mechanism**). The WP7c guard at `engine.py:938-944` carries `net_vanna`, `net_charm` and `zero_delta` only when present (**mechanism**, opened earlier this run), which is the pattern the new key follows: present when computed, absent otherwise, so no consumer sees a new key with a null shape.

**Freshness is set by the feed, not by the read.** ES snapshots arrive 41 to 65 times per day around the clock (poll every 10 minutes, `products/es.py:85-92`, **mechanism**; counts **measured** over 2026-08-31 to 09-04), GC 43 to 46 times per day, NQ 4 to 20 times per day between 13:25 and 20:11 UTC only because `nq.py` sets `rth_only=True` (**measured** counts; **mechanism** for the flag). The CBOE payload is itself delayed (`_PAYLOAD_DELAY`, `cboe_feed.py:311`, **mechanism**). A database query at mech-cycle time cannot be fresher than the last snapshot, so the in-memory ledger is the freshest source available. Two consequences the design carries: **DTE is derived at bind time from the persisted date and the current clock**, never stored as a number, so an overnight NQ chain does not report yesterday's front as DTE 0; and the **volume-based comparative is None whenever the snapshot's session date is not the current session date**, which is NQ every night and every product at the weekend.

**Why persist a per-snapshot summary at all.** The trailing baseline needs 20 sessions of the same quantity. Computing it from strike rows is 53 ms for one snapshot (**measured**, `\timing on`, 29 rows returned for ES snapshot 4381) but a session-day scan across 20 days is a query the engine should not be running on a poll tick, and the research legs measured the whole-table version at seconds. A summary of about 29 entries of nine numbers per snapshot is 2 to 3 KB, the same order as `bucket_metrics` (3,362 bytes on the same ES snapshot, **measured**). The engine already holds a repository read for a comparative baseline: `_load_oi_shift` (`engine.py:342-355`, **mechanism**) loads the two most recent `oi_daily` baselines, fail-open, and that is the shape the trailing-20 read takes, refreshed once per session day.

**Why the key includes the root.** On ES snapshot 4381 the two third-Friday dates carry exactly two rows per (strike, right) pair: 2026-09-18 has 496 rows over 248 distinct pairs and 2026-10-16 has 480 over 240, while all 27 other expirations have zero duplicates. Every one of the 248 doubled pairs on 09-18 has **two distinct quote tuples** (open interest, volume, bid, ask), so they are two instruments, not a repeated row. **measured**. On NQ snapshot 4376, 2026-09-18 has 376 rows over 188 pairs and 2026-10-16 has 270 over 188 (82 doubled). **measured**. GC has no doubled pair on any date (**measured**, snapshot 4385). So the AM-settled and PM-settled roots are both in the index payload and they collapse onto one date in the persisted chain, which has no root column (**measured**, `information_schema.columns` for `options_strike_data`: 17 columns, none a symbol or root). The root is recoverable at engine time: `cboe_feed.py:320-327` keeps the vendor symbol on the leg and `:277-280` passes it into `OptionQuote.symbol` (**mechanism**), and the parser's regexes discard only what they match. Keying the ledger by (date, root) is free at that point and is the only way the AM/PM split ever becomes observable in stored data.

### Cost

One accumulator in an existing loop; one nullable JSON column on `options_snapshots`; one repository read per session day per product for the baseline; about 2 to 3 KB per snapshot row. The baseline is dark for the first 20 sessions unless the column is backfilled from strike rows, which is possible because the grouping key (`expiration`) is persisted and the derivation is a pure function of the rows; whether to backfill is a plan choice, and without it the comparative fact reads None with a stated reason for a month.

### Rejected

- **Query the strike table at mech-cycle time.** No fresher than the snapshot (the cycle is hourly and the poll is 10 to 30 minutes), couples the mech tick to a scan of a 12-million-row hypertable, and leaves nothing behind for research. The per-snapshot query is cheap (53 ms) but the trailing baseline is not.
- **Extend `bucket_metrics`.** It is keyed by view name (`0dte/1dte/weekly/monthly/all`, `engine.py:995-1052`, **mechanism** opened earlier this run) and read by `context_engine.py:498` by that shape. Putting a date-keyed list inside it changes a consumer-visible structure to save one column.
- **A separate per-expiration table.** Friendlier to SQL, but it needs a hypertable and retention decision, it duplicates what a GROUP BY over the strike rows already answers for research, and it adds about 5,000 rows a day for a live path that reads one snapshot at a time. The JSON column follows the `bucket_metrics` precedent and is enough for the live path plus a 20-row baseline read.
- **Whole-chain ratios for the expiring block.** The OI share is prohibited and now measured to collapse intraday; the volume share is stable and uninformative.
- **A DTE-weighted gamma total.** `total_gex_weighted` is a copy of `total_gex` (`engine.py:325-326`, **mechanism** opened earlier this run) and the research killed tenor weighting as a ranker (points 10 to 11). Reviving it would put a second, differently-scaled gamma number into the prompt with no consumer.

---

## Q2. The CalendarFacts shape

### Decision

One frozen dataclass bound in `build_synth_inputs` beside `calendar_next` (`mech_inputs.py:299-320`, **mechanism** opened earlier this run), total in the same sense: every field exists, and None means "unknown or not applicable" with the reason available to the digest. Nested blocks are themselves frozen dataclasses, the way `CalendarNext` already is. `synth_inputs_json` serialises with `asdict` (`mech_inputs.py:352-362`, **mechanism**), so every field lands in `staging_mech_directives.inputs_json` with no further work, which is what makes the month of observation in Q3 possible.

| Field | Type | Source | None when |
|---|---|---|---|
| `weekday` | str | the cycle clock, same value the frame already renders as `day=` (`prompt_builder.py:1995`, `context_engine.py:460`, **mechanism**) | never |
| `session` | str | `ctx["session"]` from `killzones/scheduler.get_current_session` (`:130-167`, **mechanism** opened earlier this run) | never |
| `holiday_today` | str | name from the per-year generator (Q6, B1) | not a listed holiday |
| `minutes_to_cash_open`, `minutes_to_cash_close` | float | the new `cash_session` on `MarketHoursSpec` (Q6, B3) | the exchange is closed, or today is a listed holiday whose close time is not yet sourced |
| `front` | `ExpirationBlock` | ledger entry with the smallest non-negative DTE, DTE derived at bind time | no chain, or the chain's session date is not today |
| `front.date`, `front.dte`, `front.root` | date, int, str | ledger | as above |
| `front.settles_utc` | time | GC: 12:30 CT from the OG rule; ES/NQ: 16:00 ET when the root is a PM root | root is an AM root or unknown (until the 09-18 capture, Q3) |
| `front.volume`, `front.abs_gex_vol` | int, float | ledger, current snapshot | as `front` |
| `front.volume_ratio`, `front.abs_gex_vol_ratio`, `front.rank`, `front.n_sessions`, `front.as_of` | float, float, int, int, datetime | the clock-matched trailing-20 baseline | fewer than N sessions in the baseline (N is a plan constant; I would not accept fewer than 10) |
| `largest` | `ExpirationBlock` | the DTE 1+ entry with the largest OI | no DTE 1+ entry with OI |
| `largest.date`, `largest.dte`, `largest.root`, `largest.oi_share` | date, int, str, float | ledger; share is of DTE 1+ chain OI | as `largest` |
| `largest.matches_rule` | bool | date equals the exchange rule's next monthly (GC: `calculate_option_expiry`; ES/NQ: third Friday walked back) when that date is inside the chain's listing window | rule date outside the window |
| `next_quarterly_dte` | int | ES/NQ: `EquityIndexContractCalendar.calculate_expiry` (`contract_calendar.py:657-680`, **mechanism**); GC: None | GC |
| `next_monthly_termination_dte` | int | GC: `calculate_option_expiry` (`contract_calendar.py:547-584`, **mechanism** opened earlier this run); ES/NQ: None | ES/NQ |

`ExpirationBlock` is one shape used twice so that the digest and the LLM see the same vocabulary for "a block". The far-block fields that only make sense for the front (volume ratios) are None on `largest`; the OI share that only makes sense for a far block is None on `front`. That asymmetry is the prohibition of point 9 written into the type, so a future rule cannot read `front.oi_share` because there is no such value.

### Reasoning

Each field is either a **clock fact** (the first four rows), an **exchange-rule fact** (the last two rows), or a **chain fact** (the two blocks). The clock facts are there because the operator's question is about time of day and week; they are cheap and already rendered to the LLM, and the mech does not read them today (`SynthInputs` has no clock field, `mech_directive.py:236-282`, **mechanism** opened earlier this run). The chain facts are the substance. The two exchange-rule facts exist because the chain window is 45 days on ES/NQ (`es.py`, `max_days_to_expiry=45`, **mechanism**) and the next quarterly is out of the window for two months of every three; on 2026-09-04 the chain's largest block was the September quarterly, and from 09-21 it will be the October monthly (617,272 OI, 14.6 percent, **measured**) while the December quarterly is invisible.

**Why `largest` is by size and not by rule, with the rule as a cross-check.** On GC snapshot 4385 the monthly (2026-09-24, a Thursday) carries 57,162 OI against 7,177 for the largest weekly, 8.0 times (**measured**). On ES the quarterly is 57.5 percent of chain OI (**measured**). Size is unambiguous on all three products, and it is measured from the same rows the rest of the directive is built from. The rule is right for GC only in `contract_calendar.calculate_option_expiry` and wrong in `resolve_option_expiration` (B2, Q6), so a rule-first design would inherit the choice of which rule. `matches_rule` is the alarm: a chain whose largest block is not on the rule's date is either a data fault (a fallback-stamped expiration, see B2) or a listing the rule does not know, and either way the digest should not name a monthly that the two sources disagree about.

**What is dropped, and why each one is a claim.**

| Candidate | Dropped because | Evidence label |
|---|---|---|
| 0DTE OI share of chain | prohibited (point 9); intraday collapse of 28.5 to 84.1 percent on 12 of 12 ES days | **measured** this run |
| Monday/Wednesday/Friday expiration flags | prohibited (point 9); no weekday structure (point 8) | research report, **hypothesis recorded** |
| Friday flag for ES/NQ | `weekday` exists; only the GC rule reads it (point 12: GC only, 17 Fridays) | research report, **hypothesis recorded** |
| month-end and quarter-end windows | nothing measurable on the tape (point 15); the literature moved the pivot to T+1 and the dealer sign is unobservable (points 21 to 22) | research reports, **hypothesis recorded** |
| day-after-opex flag | one observation (point 15) | research report, **hypothesis recorded** |
| quad-witch flag | the same date as `next_quarterly_dte`; nothing measurable (point 15); a separate flag asserts a distinct effect | research report, **hypothesis recorded** |
| pinning distance | untested (point 16); a field nobody may read is a rule waiting to be written | brief, **hypothesis recorded** |
| futures roll and first notice | signal geometry is out of scope (brief, scope) | brief |
| DTE-weighted gamma | killed as a ranker (points 10 to 11); `total_gex_weighted` is already a copy | **mechanism** (`engine.py:325-326`) |
| an "expiring today" boolean | true on every ES/NQ weekday and 92.9 percent of GC weekdays (points 7, 14); `front.dte` carries the same information as a number | research report, **hypothesis recorded** |

### Cost

One dataclass with two nested blocks, one binder in `build_synth_inputs`, and the clock fields need B3 (Q6) for the cash-session bounds. Nothing here changes the directive fields or their types.

### Rejected

- **A flat dict of facts.** The brief's own reason for frozen dataclasses (a rule cannot silently read a field that does not exist) is the whole point; a dict lets a rule read `oi_share` off the front block.
- **Storing DTE in the ledger.** A stored integer goes stale on the first overnight snapshot (NQ every night); a stored date and a bind-time subtraction cannot.
- **A holiday boolean.** The tape refutes "holiday means closed" (Q6, B1); a name lets the digest say what day it is without asserting a closure.

---

## Q3. Which rules, and what does each one change?

### Decision

**Three fact lines in the digest, zero changes to any directive field, and one rule deferred to a dated capture.** Every line goes into the ACTION WINDOW section beside the existing CAUTION line (`mech_directive.py:1064-1074`, **mechanism** opened earlier this run), all constants, and each one fires only when its input is non-None.

| Rule | Products | Fires when | Says (shape; wording is the operator's) | Directive change |
|---|---|---|---|---|
| **EXPIRY** | all | `front.volume_ratio` non-None | "front block DATE settles HH:MM UTC; traded volume R times its 20-session norm for this hour (rank r of N)" | none |
| **BLOCK** | all | `largest` non-None and `largest.matches_rule` is not False | "largest listed block DATE in D days, P percent of chain OI (quarterly or monthly)" | none |
| **GC FRIDAY** | GC | `weekday` is Friday and `session` is NEW_YORK before 14:00 ET | the front-loaded prior: about 20 percent above normal in the first hour, about 15 percent below in the last two, on 17 Fridays (point 12) | none |
| **AM SETTLED** (deferred) | ES/NQ | third Friday, after 09:30 ET, an AM root present for today's date | "AM block P percent of chain OI settled at the open; live gamma excludes it" | none |

**Suppressions**, which bind the digest now and the narrative prompt in Q4: no claim that an expiry day is volatile (expiry days are quieter on GC, 0.86 and 0.74, point 13, and nothing else was found); no pin-to-strike claim (point 16); no weekday-of-expiration claim (points 8 to 9); no month-end or quarter-end flow claim (points 15, 21, 22); no directional or conviction statement derived from any calendar fact; no 0DTE OI share (point 9, **measured** above).

### Reasoning

**Why no directive mutation.** The directive's fields are regime, bias, conviction, probability and invalidation. The settled research found no calendar effect that bears on any of them: no weekday structure (8), tenor weighting dead as a ranker (10 to 11), nothing at quarter end, month end, day after opex or quad witch (15), pinning untested (16), dealer sign unobservable (22). The one supported finding, the GC Friday prior, is about the distribution of activity inside the day, not about direction or edge. Moving conviction on a 17-Friday activity ratio would be exactly "a rule from a tape ratio" that the brief's own posture warns against, and it would do it on the product with the smallest options book. The mech's conviction ladder stays as it is.

**What would earn a directive rule, and this design is how it gets earned.** Every calendar fact lands in `inputs_json` on every mech cycle (Q2), and the mech row is already the join key of the weekly signal review (rows: mech 582 ESU6, 586 GCZ6, 585 NQU6 from 2026-08-05 to 2026-09-04 20:00 UTC, **measured**). After a month, "did signals emitted with `front.rank` in the top quintile behave differently" is one query over data that exists, with the outcome measured by the review rather than by a tape proxy. That is the instrument the research legs did not have. A rule that changes conviction is written after that query says so, not before.

**Why EXPIRY reads volume and traded gamma, not OI.** Measured intraday collapse of the 0DTE OI (above). Volume on the expiring block is what the vendor updates through the day, and `gex_vol` is what the engine already weights the front by (`DTE_VOLUME_PREFERRED_MAX = 1`, `engine.py:69`, `:507-510`, **mechanism** opened earlier this run), so the fact line and the gamma number in the same digest are on one basis.

**Why BLOCK is gated on `matches_rule` not being False.** A False means the chain's largest block and the exchange rule name different dates. On GC that is the B2 signature (a third-Friday stamp on a monthly quote would land on the weekly's date; on snapshot 4385 the 09-18 weekly holds 7,177 OI against the monthly's 57,162, so a misstamped monthly would be visible as a weekly eight times its size). The digest should say nothing rather than name the wrong day; the disagreement is a log line and a metric for the operator, not a sentence for the trader.

**Why GC FRIDAY is bounded to the New York morning.** It is a prior about the day ahead; after 14:00 ET the trader can see what the day did. Keeping it to one session band also keeps it out of the overnight digest, where nothing was measured.

**Why AM SETTLED is deferred and what settles it.** The payload carries both roots on third Fridays on ES and NQ (**measured** above), so the ledger can split them now. What is not known is what the payload shows on the third Friday *itself*: the AM root's last trading day is the Thursday, so on Friday morning it may be absent, present with Thursday's OI and zero volume, or present until the settlement value publishes. One capture between 13:30 and 14:30 UTC on **2026-09-18**, reading the ledger's entries for that date by root, answers it. The rule's wording depends on the answer; its inputs do not, so the ledger is built now and the rule is written from the capture. The brief's OPEN item on AM-against-PM collapse is answered in the same capture, because the ledger is the schema change the brief said was missing.

### Cost

Three constant strings, one per-rule predicate on fields that already exist once Q1 and Q2 land, no change to `rules_fired` semantics (each fires as a named rule so the C.1 diff can count it). The suppressions cost nothing in the mech digest (they are absences) and are a prompt clause plus an audit in Q4.

### Rejected

- **A CAUTION at the settlement print.** Nothing on the futures tape around the settlement moment was measured (the brief's own list of what would settle it names this as unmeasured). A CAUTION is a stand-down instruction and needs a measured reason.
- **A conviction step on the GC Friday prior.** Direction-free finding, 17 samples, smallest book.
- **"Expiring today" as a rule.** True nearly every weekday (points 7, 14), so it carries no information and would train the reader to ignore the section.
- **A quarterly or quad-witch line beyond BLOCK plus `next_quarterly_dte`.** The date is stated as a fact; a rule would assert an effect that point 15 could not find.
- **Regex enforcement of the suppressions on LLM prose.** "Pin", "volatile" and "quarter end" appear legitimately in sentences that deny them. The suppressions are prompt clauses, and the audit is the stored prose (Q5) read weekly, not a pattern match that would teach the model to paraphrase.

---

## Q4. The narrative mode: how it is delivered, and what the parser rejects

### Decision

**Neither a new `brief_mode` value nor a bare parameter. A settings flag layered on `mech`, plus a parameter beside `mech_override`.** `AI_BRIEF_MODE` stays `mech`; a new boolean (`AI_BRIEF_NARRATIVE`, default off) is valid only with `mech` and is checked in the same validator that already couples the mode to `mech_candidate_enabled` (`config.py:346-379`, **mechanism** opened earlier this run). The two cycle call sites that pass `mech_override` today (`orchestrator.py:2707` and `:3038`, **mechanism**) pass the flag through as a parameter, and the work happens inside the existing override block (`:2172-2205`, **mechanism**), which is the only place that knows the directive is mech-authored.

Inside that block, when the flag is on:

1. The LLM is called through `_generate_brief_text_with_fallback` (`:883-911`, **mechanism** opened earlier this run) with a **small, purpose-built prompt**: the system text is the narrative contract; the user text is the mech `digest_text`, the mech `directive_block`, the rendered `CalendarFacts` and the rendered `calendar_next`. Not the 83,000-character brief prompt.
2. The response goes through the **`response_validator` hook** that this chain already exposes (`:714`, applied at `:814-820`, **mechanism**). A rejection raises inside the attempt loop and the chain moves to the next model (`:821-834`, **mechanism**), exactly as the degenerate-output guard does today.
3. On acceptance, the delivered content is **prose plus the mech `directive_block` appended by the orchestrator**, byte for byte the output of `render_directive_block` (`mech_directive.py:1079`, **mechanism**). The result carries the LLM's real provider and model (cost is real and should be attributed), and `parsed_brief` is parsed from the delivered content with the normal parser as the override block already does (`:2181`).
4. On exhaustion of the chain, or on any exception, the block **returns what it returns today**: digest plus block, provider `mech`. The cycle never fails because of the narrative, and the reason is recorded (Q5).

**Provenance moves from the provider string to the bytes.** `brief_producer` today reads `provider == "mech"` off the artefact (`:2743-2748`, **mechanism** opened earlier this run). In narrative mode the provider is the LLM, so that test would call a mech-authored directive an LLM one and the mech candidate would decline. The producer test becomes: the delivered content contains the mech directive block **exactly once and byte-equal** to the render. That is still "read off the artefact", it is stronger than a label, and it is the same predicate the parser contract enforces below, so provenance and contract are one check.

### The parser contract

The validator receives the raw LLM text and returns a reason string or None. Rejections, in the order they are tested:

| Check | Rejects when | Reason string |
|---|---|---|
| Directive block | the text contains `<brief_directive>` in any form. The model never writes the block; the orchestrator appends it | `narrative_directive_block_present` |
| Tags | any XML-style tag other than the one optional `<proposed_adjustment>` block (Q5); `<analysis>` included, the weekly-recap contract already forbids it (`prompt_builder.py:653-654`, **mechanism**) | `narrative_forbidden_tag:<name>` |
| Empty | fewer than a plan-set minimum of tokens after stripping the proposal block | `narrative_empty` |
| Degenerate | the existing `brief_output_quality_issue` (`output_quality.py:258` onward, **mechanism**) finds a placeholder loop or repeated n-grams | its own reason |
| **New numbers** | any numeric token in the prose (after stripping the proposal block) that is not in the **allowed set**, which is every numeric token extracted by the same tokenizer from the user prompt's fact material. A prose token matches an allowed token exactly, or matches an allowed token rounded to the prose token's decimal places. Times and dates are tokens and compare as strings | `narrative_new_number:<token>` |

What is deliberately **not** mechanically enforced: a sentence that contradicts the directive in words (a bias LONG directive narrated as bearish), and the suppressions in Q3 stated in prose. Both are prompt clauses. The directive delivered is the mech render whatever the prose says, so a contradiction is a quality defect and not a provenance breach, and it is caught by reading the stored prose (Q5), not by a pattern. A regex that fires on "pin" or "volatile" rejects the sentence that denies them.

### Reasoning

**Why not a new mode value.** Ten sites branch on the mode string: `config.py:362`; `orchestrator.py:2331, 2486, 2629, 2707, 2709, 2748, 2961, 3038, 3040` (**measured**, grep this run). Five of them are membership tests for `{"mech", "mech_shadow"}` whose meaning is "the synthesizer's directive is canonical". Narrative satisfies that meaning at every one of them, so a new value would have to be added to each set, and the failure mode of a scattered enum is the one set that is missed. A flag on top of `mech` leaves all ten untouched and correct by construction.

**Why not a parameter alone.** A parameter has no operator switch, nothing validates it against `mech_candidate_enabled`, and nothing records in the diff row which state the system was in.

**Why a small prompt rather than the brief prompt.** The number check is only as strong as the allowed set is small. Fed the whole brief prompt, the allowed set holds thousands of numbers and the check passes almost anything. Fed the digest, the block and the facts, the allowed set is a few dozen tokens and an invented level, probability or time is caught. It also removes the model's ability to import a fact from a section the mech did not use, which is the definition of the mode: the model rewrites, it does not add.

**Why the failure mode is today's `mech` output.** The brief's constraint is that the LLM cannot change the directive and cannot invent a fact. The safest state that satisfies both is the one in production now. Falling back to it means a bad model day degrades prose quality and never degrades correctness, and the operator sees the degradation as a count in the row rather than as a missing brief.

**Why the validator hook and not a post-parse repair.** `validate_directive` (`ai/specialists/fusion.py:522`, opened earlier this run) repairs a directive the LLM wrote. Here the LLM writes no directive, so there is nothing to repair; and a repair step is exactly the kind of place where a model-written block could slip in as "repaired". Rejecting at the validator keeps the model's text out of the directive path entirely.

### Cost

One boolean setting and one validator clause; one parameter through two call sites; one branch inside the override block; one small prompt; one hourly LLM call per product with the existing fallback chain; a byte-equality producer test in place of a string compare. The prose contract is enforced on numbers and structure only, and its wording half is audited rather than gated.

### Rejected

- **A new `brief_mode` value (`mech_narrative`).** Ten branch sites (above).
- **Letting the model produce the block and validating it equal to mech's.** Equivalent when it passes and strictly worse when it fails: a near-miss block is a repair temptation, and the model spends tokens on text that is discarded.
- **Feeding the full brief prompt.** Weakens the number check to nothing (above) and reintroduces the 83,000-character context per cycle.
- **Rejecting on vocabulary (pin, volatile, quarter end).** Rejects denials, teaches paraphrase.
- **Provider stamped `mech` with nonzero tokens.** Hides the cost of the call under the wrong label; the byte test gives provenance without lying about who was billed.

---

## Q5. The shadow field: what is stored, where, and what it must answer

### Decision

**Five nullable columns on `booksmart_data.staging_mech_directives`, written by the same call that writes the diff row.** The writer takes `brief_mode`, the brain fields and `inputs_json` today (`signals/repository.py:924-938`, **mechanism**); the model has 32 columns (`booksmart_data_models.py:286-337`, **mechanism**; **measured** column list earlier this run).

| Column | Holds | NULL means |
|---|---|---|
| `narrative_status` | `delivered`, or `rejected:<last reason>`, or `error:<class>` | the narrative flag was off on this cycle |
| `narrative_text` | the prose that was delivered (never a rejected one) | not delivered |
| `narrative_provider`, `narrative_model` | who wrote the delivered prose | not delivered |
| `proposed_json` | the model's `<proposed_adjustment>` block parsed to a bounded object: `{bias, conviction, primary_p, regime, reason}` with each field optional, stripped from the prose before delivery and never applied | no proposal, or not delivered |

The prompt asks for the proposal explicitly and in a fixed shape: "if you would set the directive differently, say which field, to what, and why, inside `<proposed_adjustment>`; it will not be applied". The block is stripped before the number check runs, because a proposed probability is by definition a number not in the inputs.

`brief_mode` on the row stays `mech`, the effective mode. The `brain_*` columns stay NULL on these rows, as the model docstring already defines for `mech` (`:291-294`, **mechanism**).

### Reasoning

**The question a month from now**, stated so the columns can be checked against it: *on the cycles where the model would have moved the directive, in which direction did it want to move it, how often, under which calendar facts, and did the mech directive's outcome on those cycles differ from the others?* Every clause of that maps to something on one row: `proposed_json` (direction and field), a count over `narrative_status` (how often, and the rejection rate as its denominator), `inputs_json` (the calendar facts, because Q2's dataclass serialises into it), and the mech fields on the same row for the counterfactual. The outcome is the weekly signal review's, which already joins on this table's rows (mech rows: 582, 586, 585 per product since 2026-08-05, **measured**). Nothing new has to be joined to answer it.

**Why not the `brain_*` columns.** They mean "the reference brain directive this row is diffed against" and the C.1 diff scopes reference health by reading them together with `brief_mode` (`repository.py:1163-1167, 1296-1298`, grep this run; model docstring `:291-297`, **mechanism**). A proposal is a counterfactual edit by a model that never wrote a directive. Putting it in `brain_*` under `mech` would make "NULL by design" false for the mode and poison the diff query with rows that look like a reference and are not.

**Why not `staging_market_briefs`.** That table holds delivered brief content keyed by panel and cycle (`booksmart_data_models.py:264-283`, **mechanism**) and has none of the directive fields, so the month-later query would rebuild the join the diff row exists to avoid.

**Why prose is stored only when delivered.** A rejected text is evidence about the model, and the reason string carries the useful part of it. Storing rejected prose builds a corpus of text nobody may read as a brief, in a table the dashboard already reads (`websocket/history_api.py:780-790`, grep this run).

**Why the NULL of `narrative_status` is acceptable.** The docstring's objection to NULL `brain_*` was that one NULL had two meanings under one mode. `narrative_status` NULL has one meaning (flag off), and the two on-states are both non-NULL values.

### Cost

Five nullable columns and the writer's parameters; a parse of one optional tagged block; no new table, no new join.

### Rejected

- **Reuse `brain_*`** (above).
- **A separate table.** Nothing to key it on that the diff row does not already have; a second table doubles the join for every question.
- **Free text only.** A month later "how often did it want higher conviction" would be a reading exercise over 1,700 rows.
- **Applying the proposal in a shadow directive and diffing it.** That builds a second directive path, which is what the brief forbids in a different shape.

---

## Q6. The four blockers

### B1. Holiday source and rollover

**Decision.** One module, one **per-year generator**, and a **name-keyed schedule map**; the static 2026 list becomes a pinned fixture; rollover is made loud by a monitoring warning, not by a test that fails on a calendar day.

**What is already there, and it changes the answer.** The repo has two holiday sources today and they disagree. `products/cme_holidays.py` is a hand-typed list of 9 dates for 2026 with no Juneteenth (opened earlier this run; `tests/test_monitoring.py:195` pins `len == 9`, grep this run). `core/contract_calendar.py:170-232` is an **algorithmic per-year generator** (`_get_us_holidays(year)`: observed New Year, MLK, Presidents, Good Friday from an exact Easter at `:266`, Memorial, Juneteenth observed, July 4 observed, Labor Day `:218`, Thanksgiving `:221`, Christmas observed `:224-230`, **mechanism**), used by `_is_business_day` and therefore by both expiry rules (`calculate_option_expiry` `:547-584`, `EquityIndexContractCalendar.calculate_expiry` `:657-680`, **mechanism**). The generator's set is the right one for expiration walk-backs: the June 2026 quarterly settles 06-18 because of Juneteenth, pinned by `tests/test_equity_index_calendar.py` and `tests/options/test_equity_expiry_resolution.py:40` (grep this run).

**The tape refutes "holiday means closed", which is what `MarketHoursSpec.holidays` currently means.** On 2026-06-19 (Juneteenth, absent from the static list) ES, GC and NQ each have 1,020 minute bars from 00:00 to 16:59 UTC, ES volume 165,442; on 2026-07-03 (in the static list) the same shape, 1,020 bars to 16:59 UTC, ES volume 120,274; on 2026-05-25 (Memorial Day, in the list) GC has 2,303 bars across the whole day with 55,766 volume. Control: 2026-06-18 has 1,380 bars per product and Friday 2026-09-04 has 1,246 ES bars ending 20:59 UTC. **measured**, `public.minute_bars` by day, product and source. So the static list is a US-exchange-holiday list applied as a closure list, and Globex trades a shortened session on at least three of its dates.

**The design.** The per-year generator is the single source of holiday **dates and names**. A small map keyed by **holiday name** (not by date) records the Globex schedule for that holiday: full closure, or early close with its time, or unknown until sourced. Keying by name is what makes it roll over: the generator produces next year's dates on its own, and the schedule of "Independence Day observed" does not change from year to year. `MarketHoursSpec.holidays` is derived from the generator through the spec rather than imported as a constant, so the three products, the scheduler (`killzones/scheduler.py:87-95`), `ai/specialists/history.py:134-138` and `ai/cross_context.py:132` (all opened earlier this run) stop reading a hand copy. The clock facts in Q2 read the schedule: on a date whose schedule is unknown they are None, which means the digest says nothing about the close rather than the wrong thing.

**Loud rollover.** Two instruments. A pinned fixture per year, asserted equal to the generator's output: 2026 from the existing list plus Juneteenth, 2027 from the sourced table in the exchange-calendars report (a **hypothesis recorded** until pinned against the CME source in the plan). And a monitoring WARNING to the monitoring topic, once a day, when today is within 60 days of the end of the last pinned year, which is how the operator hears about it in November 2027 rather than on 2028-01-02. A test that fails when the calendar runs out is rejected because it fails for whoever happens to run the suite that day and teaches skipping.

**Cost.** One derivation replacing six imports; one name-keyed map whose values must be sourced from the CME holiday calendar (the sourcing is plan work, and unknown is a legal value until then); one fixture per year; one monitoring rule. The `len == 9` pin changes with the fixture.

**Rejected.** A calendar package (`holidays`, `exchange_calendars`): an image rebuild for a dependency whose CME schedule accuracy would itself need pinning, and it does not know the OG termination rule, which is the one rule this repo already gets right. Extending the static list by hand each year: that is the current state and is what B1 is about. Merging the two sources into one date set: they must disagree, because Juneteenth moves an expiration and does not close Globex.

**Out of this task, and named so it gets a row:** `MarketHoursSpec.is_open` returns closed all day on dates the tape shows trading until 16:59 UTC. Whatever reads it for feed-silence or scheduling is reading a wrong answer on about six days a year. That is a pre-existing defect with its own blast radius, not a calendar-module concern.

### B2. GC's `resolve_option_expiration` uses the third Friday

**Decision.** Fix it in this task, by **delegating to `calculate_option_expiry`**, because the ledger's keys depend on it.

**Reasoning.** The persisted `expiration` on a GC quote comes from `_expiry_by_root` (seeded by bridge discovery, `nats_options_feed.py:1307-1324`) or, when the root is missing there, from `resolve_option_expiry_datetime` at `:1561`, whose monthly branch is `resolve_option_expiration` (`options/feeds/config.py:128-135, :204`), which is `get_third_friday` (all **mechanism**, opened earlier this run). `_discover_expirations` (`:1908-1929`) uses `get_third_friday` directly, `adv_fetcher.py:458` and `GCOptionSymbology.monthly_expiration` (`products/base.py:243`) the same, while `candidate_monthly_contracts` a few lines later already uses `calendar.calculate_option_expiry` (`base.py:298`, **mechanism**). So the repo has the right rule and four call sites that do not use it. On GC snapshot 4385 the monthly is 2026-09-24 (a Thursday) with 57,162 OI and the third Friday 09-18 carries a 32-row weekly with 7,177 OI (**measured**); a fallback-stamped monthly quote lands on the weekly's date and the ledger's `largest` then names a Friday. The chain today shows the correct date, so discovery is working; the defect is latent, and the ledger would make it visible as `matches_rule == False`. Fixing the input is cheaper than explaining the alarm.

**One test pins the defect.** `tests/options/test_expiry_walltime.py:98` reads "GC keeps 12:30 CT and the UNADJUSTED third Friday" (grep this run). It turns red with the fix and it should: it pins behaviour, not a requirement. Red-before-green applies to the new behaviour; the old pin is replaced, not preserved.

**Cost.** Four call sites delegate to one existing function; GC options only; ES/NQ have their own resolvers pinned separately (`tests/options/test_equity_expiry_resolution.py`). One existing test changes.

**Rejected.** Leaving it because discovery masks it: the ledger makes the mask visible, and a latent wrong date under a new instrument is the worst time to find it. A second implementation of the OG rule in `options/feeds/config.py`: the rule exists and is pinned for four months.

### B3. Three RTH hardcodes

**Decision.** Add a **`cash_session`** to `MarketHoursSpec` (09:30 to 16:00 ET on all three products), make `research/signal_capture.py` read it, and leave `cboe_feed.py` alone because its 16:15 is a **different fact**.

**Reasoning.** `MarketHoursSpec` carries open, close, daily break, holidays and extra breaks and no cash session (`products/base.py:21-41`, **mechanism** opened earlier this run), so nothing in the product layer can answer "how long to the New York close". `signal_capture.py:34-35` hardcodes 09:30 to 16:00 (opened earlier this run), the tape study defines its RTH band as 09:30 to 15:59 ET for all three products including GC (`tape-calendar-effects.md:383-384, 429-430`, grep this run; **hypothesis recorded**), and the prompt prose says the same (`prompt_builder.py:134, 142`, opened earlier this run). Those three agree and are one fact. `cboe_feed.py:63-64` is 09:30 to 16:15 and is used at `:181` inside the poll gate (**mechanism**, grep this run): that is the CBOE index options trading session, which ends 15 minutes after the equity cash close. Unifying it with the others would be wrong in both directions. The 15-minute "disagreement" in the brief is two facts, not one hardcode drifting.

For GC the field is the New York cash session by convention, the same window the repo's own research and capture already use, and the docstring says so; GC options settle at 12:30 CT, which is `front.settles_utc` in Q2, a separate field.

**Cost.** One field on the spec with three values; one consumer migrated (the capture); the prompt prose stays (forward-only, and it is text not code).

**Rejected.** Migrating `cboe_feed`'s window: different fact. A product-specific pit session for GC (08:20 to 13:30 ET): nothing in the repo measures against it, and the clock facts would then disagree with every band the tape study reported.

### B4. Gold's monthly identified by size

**Decision.** Already in Q1 and Q2: the ledger's `largest` block is by open interest over DTE 1+, the exchange rule is the cross-check, and a disagreement mutes the BLOCK line. Measured ratio on the latest GC snapshot: 8.0 times the largest weekly (57,162 against 7,177). The two GC monthlies in the research fell on a Tuesday and a Thursday (point 5), which a Friday rule cannot produce and a size rule does not care about.

<!-- next -->

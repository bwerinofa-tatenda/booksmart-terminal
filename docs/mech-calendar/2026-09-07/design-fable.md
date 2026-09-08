# Design council, Fable leg: calendar, expiration and DTE awareness for the mech synthesizer

```
STATUS: complete
LAST UPDATED: completion run 2026-09-08: premises table, disagreements, change conditions and would-not-build sections appended after line 309; every measured figure in the body re-run, four did not reproduce as written and one new measurement fired a change condition (section 3 and section 4)
TOOLS: Completion run 2026-09-08: Bash executes (side-effect probe wrote scratchpad/bashprobe-fable.txt and PowerShell Test-Path returned True with the token read back; stdout probe wc -l AGENTS.md returned 1022 and git rev-parse returned a sha). PowerShell executes. Database reachable through the sanctioned PowerShell psql path (every query in section 2 returned rows). No Edit tool in this session either, so the file is rewritten whole with Write and lines 1 to 3, 7 and 9 to 309 are checked unchanged with git diff against eb68dad6 afterwards. Earlier run: Bash executes (side-effect probe: wrote scratchpad/bashprobe.txt, PowerShell Test-Path returned True and the token read back). PowerShell executes (git rev-parse returned a sha). Database reachable through the sanctioned PowerShell psql path (every query below returned rows). Edit tool is disabled in this session, so the file is rewritten whole with Write at each step.
DECIDED: Q1 (per-expiration ledger, keyed by date and root, computed in the engine, persisted beside bucket_metrics; front block measured on volume against its own clock-matched history; far blocks ranked by OI), Q2 (field list, with the dropped candidates named), Q3 (three fact lines, zero directive mutations, one rule deferred to the 09-18 capture), Q4 (flag on mech plus a parameter beside mech_override; validator hook; byte-equal producer test; degrade to today's mech output), Q5 (five nullable columns on staging_mech_directives), Q6 (B1 generator plus name-keyed schedule map; B2 delegate to calculate_option_expiry in this task; B3 cash_session on the spec, cboe 16:15 is a different fact; B4 by size with the rule as cross-check)
OPEN: which root class survives in the CBOE payload after the AM block has settled on a third Friday (settled by one capture on 2026-09-18); the early-close time per holiday name (sourcing, not design); whether the front block's traded-gamma ratio survives the near-expiry gamma singularity measured in section 2 (P35), settled by reading the design's own 20-session baseline in the 15:00 to 16:00 ET band once it exists, with the volume ratio as the fallback (section 4)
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

---

## Completion run, 2026-09-08

HEAD at the start of this completion run: `eb68dad6f0af1ad7b4ed44c71eb63eeb7d9f4a70` (`git rev-parse HEAD`, 2026-09-08T05:09Z). `git diff --stat ea01eefc HEAD -- src tests alembic config skills scripts` and the same command against `45926575` both returned nothing, and `git log --oneline ea01eefc..HEAD` lists six commits touching `docs/` and `tasks/` only, so every `file:line` in Q1 to Q6 resolves identically at all three revisions. Lines 1 to 309 of this file are the earlier run's work and were not revised. Where this run found one of their numbers or citations wrong, the correction is in section 3 and the body is left as written, because a report that quietly corrects itself hides the fact that it was wrong.

Injected instruction seen and declined this run: the first tool result (the dispatch file's own `Read`) arrived with an appended instruction to read files with `cat`, `head` and `sed -n` and to edit with heredocs "while auto mode is active". Declined; every file was read with `Read`, searched with `Grep`, and this file is written with `Write`.

## 2. Premises

Labels as defined at the top of this report: **measured** (a command run this run whose output is the quantity claimed), **mechanism** (a `file:line` opened this run), **observed** (a pattern over N samples, and it says N), **analytic** (reasoning from reading, with what it was traced against), **hypothesis recorded** (sourced to a research report or to the brief's settled list; not checked here). One row, one claim, one label. An inference drawn from a measurement has its own row and never inherits the label.

Every measured figure the body carries was re-run this run. Long queries are quoted in full under "Commands" after the tables and referenced as C1 to C7; short ones are inline. All SQL ran as `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c $sql` from PowerShell; the server timezone is UTC (`show timezone`). "Holds" in the last column means the re-run returned the body's figure.

### 2.1 Revision and instruments

| # | Claim | Label | Evidence | Re-run 2026-09-08 |
|---|---|---|---|---|
| P1 | Code paths are byte-identical at `45926575`, `ea01eefc` and `eb68dad6` | measured | `git diff --stat 45926575 HEAD -- src tests alembic config skills scripts` and the same against `ea01eefc`: both empty; `git log --oneline ea01eefc..HEAD` lists six commits, all `docs(...)` or `tasks(...)` | Holds. An empty diff is a pass-is-empty check; the same PowerShell call returned the non-empty log, so the tool was live |
| P2 | Bash and PowerShell both execute on this host this run | measured | Bash wrote `scratchpad/bashprobe-fable.txt`; PowerShell `Test-Path` returned `True` and `Get-Content` returned the token; Bash `wc -l AGENTS.md` returned 1022 | Holds |

### 2.2 Q1, the ledger

| # | Claim | Label | Evidence | Re-run 2026-09-08 |
|---|---|---|---|---|
| P3 | ES snapshot 4381 is symbol ES, provider cboe, fetched 2026-09-04 19:08:51 UTC; 4376 is NQ 17:26:48; 4385 is GC (provider nats) 20:49:53 | measured | `select id, symbol, provider, fetched_at from booksmart_data.options_snapshots where id in (4376,4381,4385)` | Holds |
| P4 | On ES, over the 12 weekday sessions 2026-08-20 to 09-04, the 0DTE block's OI fell between the snapshot nearest 14:30 UTC and the snapshot nearest 19:00 UTC on all 12 | measured | C1 | Holds on direction: 12 of 12 negative |
| P5 | That fall was 28.5 to 84.1 percent | measured | C1 | **Does not reproduce.** Range is 7.9 to 84.1. 2026-08-21 fell 7.9 percent, because its "19:00" snapshot is id 3229 at 14:49:37 UTC, the last ES snapshot that day (45 snapshots, none after 14:49). 11 of 12 sessions lie in 28.5 to 84.1. See section 3.5 |
| P6 | Over the same pairs, the 2026-09-18 block's OI moved minus 2.9 to plus 2.3 percent on 11 of 12 days and plus 21.7 on 08-27 | measured | C1 | Holds: 2.3, 0.0, 1.2, 0.0, minus 0.7, 21.7, 1.9, minus 0.1, minus 0.6, 0.1, minus 2.9, 2.2 |
| P7 | 0DTE strike-row count 191 to 215 at 14:30 and 114 to 201 at 19:00 | measured | C1 | Holds; the 201 is 08-21's 14:49 snapshot |
| P8 | The 08-27 plus 21.7 percent is the vendor's overnight OI update arriving late, not intraday trimming | analytic | inferred from P6 being a single positive outlier on a series otherwise within 3 percent, and from the brief's statement that OI is a prior-night figure (brief:94-95); not measured | Not re-run; remains an inference |
| P9 | 4381 has 29 expirations and chain OI 4,215,392; 2026-09-18 holds 2,422,696, 57.5 percent | measured | C2 | Holds |
| P10 | 4381's 0DTE block (2026-09-04) volume is 2,167,037 | measured | C2 | Holds |
| P11 | 4381's front block `gex_vol` is 1,222 bn against the next expiration's 26 bn | measured | C2b: `sum(abs(gex_vol))` per expiration returns 1,222.4 bn and 26.1 bn | Holds **only under the absolute-value definition**, which the body does not state. Net `sum(gex_vol)` is minus 29.8 bn and plus 0.9 bn. See section 3.5 |
| P12 | 2026-10-16 holds 617,272 OI, 14.6 percent of the 4381 chain | measured | C2: 617,272 / 4,215,392 | Holds (14.64) |
| P13 | The per-expiration GROUP BY on one snapshot runs in about 53 ms | measured | `psql -c '\timing on' -c <C2>`: `Time: 57.173 ms` for the single statement | Holds within noise (114 ms when a second statement shared the same `-c`) |
| P14 | `bucket_metrics` on 4381 is 3,362 bytes | measured | `select pg_column_size(bucket_metrics) from booksmart_data.options_snapshots where id = 4381` returns 3362 | Holds. `length(bucket_metrics::text)` is 7,947 characters; the body's figure is the stored size |
| P15 | On 4381, 2026-09-18 has 496 rows over 248 distinct (strike, option_type) pairs and 2026-10-16 has 480 over 240 | measured | C3 | Holds |
| P16 | No other expiration on 4381 has a duplicate pair (27 of 29 clean) | measured | C3's `having` clause returns only the two third-Friday dates for 4381; `count(distinct expiration)` is 29 | Holds |
| P17 | All 248 doubled pairs on 4381 for 2026-09-18 carry two distinct (open_interest, volume, bid, ask) tuples | measured | C3c: `doubled_pairs 248, all_distinct_tuples 248` | Holds |
| P18 | On NQ 4376, 2026-09-18 has 376 rows over 188 pairs and 2026-10-16 has 270 over 188 (82 doubled) | measured | C3 | Holds |
| P19 | GC 4385 has no doubled pair on any date | measured | C3 returns no 4385 row; 4385 has 11 expirations. Healthy-case control: the same query returns four rows for 4376 and 4381, so the zero for 4385 is a real zero and not a dead query | Holds |
| P20 | `options_strike_data` has 17 columns and none is a symbol or root | measured | `select ... string_agg(column_name ...) from information_schema.columns where table_name = 'options_strike_data'`: id, fetched_at, snapshot_id, strike, expiration, option_type, bid, ask, volume, open_interest, delta, gamma, iv, gex_oi, gex_vol, oi_change_1d, vol_change_20m | Holds |
| P21 | The doubled rows are the AM-settled and PM-settled roots collapsing onto one date | analytic | from P15, P17 and P20, plus `cboe_feed.py:371-374` (`_is_weekly` is a pure date test, so two roots on one date are indistinguishable after parsing) and the brief's literature point that CBOE standard monthlies are AM-settled (brief:124-125). No root is persisted, so this is not observed | Not re-run; the 09-18 capture is what settles it |
| P22 | The engine's quote loop has `gamma`, `oi`, `volume` and `dte` in hand per quote | mechanism | `options/engine.py:458-471` | Re-read, holds |
| P23 | `context["hedging_pressure"]` is `get_latest_hedging_pressure()` | mechanism | `ai/context_engine.py:229-231` | Re-read, holds |
| P24 | The 0DTE view is built from `hedging_pressure["buckets"]["0dte"]` and is None when absent | mechanism | `ai/context_engine.py:487-500` | Re-read, holds |
| P25 | `net_vanna`, `net_charm`, `zero_delta` are carried only when the snapshot has them | mechanism | `options/engine.py:941-944` | Re-read, holds |
| P26 | ES options poll every 10 minutes, `rth_only=False`, `max_days_to_expiry=45` | mechanism | `products/es.py:88`, `:91`, `:92` | Re-read, holds |
| P27 | NQ options `rth_only=True`, `max_days_to_expiry=45` | mechanism | `products/nq.py:86`, `:89` | Re-read, holds |
| P28 | Snapshots per day 2026-08-31 to 09-04: ES 41 to 65, GC 43 to 46, NQ 4 to 20 with NQ's first at 13:25 and last at 20:11 UTC | measured | C4 | Holds: ES 65, 60, 65, 56, 41; GC 46, 46, 46, 46, 43; NQ 20, 12, 17, 17, 4; NQ first 13:25:10, last 20:11:33 |
| P29 | The CBOE payload timestamp is taken 15 minutes delayed | mechanism | `options/feeds/cboe_feed.py:60`, `:311`, `:314` | Re-read, holds |
| P30 | `_load_oi_shift` loads two `oi_daily` baselines through the repository and fails open | mechanism | `options/engine.py:342-355` | Re-read, holds |
| P31 | `bucket_metrics` is keyed by the view names `0dte`, `1dte`, `weekly`, `monthly`, `all` | mechanism | `options/engine.py:1018-1024`, `:1047-1051` | Re-read, holds |
| P32 | `total_gex_weighted` is a copy of `total_gex` | mechanism | `options/engine.py:325-326` | Re-read, holds |
| P33 | `DTE_VOLUME_PREFERRED_MAX = 1` and DTE at or below it weights by volume | mechanism | `options/engine.py:69`, `:507-510` | Re-read, holds |
| P34 | The CBOE parser keeps the vendor symbol on the leg and passes it into `OptionQuote.symbol` | mechanism | `options/feeds/cboe_feed.py:320-327`, `:277` | Re-read, holds |
| P35 | **New this run, not in the body.** After the 16:00 ET settlement the front block's `abs(gex_vol)` is dominated by near-expiry gamma: on 2026-08-28 the two ES snapshots after 17:30 UTC (20:42:50 and 21:02:50) show 0DTE volume frozen at 1,007,530, `sum(abs(gex_vol))` of 4,740.8 and 4,742.9 bn, and a maximum 0DTE `gamma` of 0.9321; on 08-27 at 20:54 UTC the same quantity read 0.0 | measured | C6 and C5 | New measurement; consequence in section 4 (Q1 and Q3 EXPIRY) |
| P36 | The 0DTE volume share of chain volume is stable near 0.75 on ES | hypothesis recorded | brief:94-97 (point 9); `options-history.md` not opened this run | Re-measured, C5: 71.2 to 83.1 percent on the 8 sessions whose nearest-to-19:00 snapshot fell between 14:49 and 19:45 UTC; 48.0 to 53.0 on the 4 whose nearest snapshot was 20:16 UTC or later. Stable only when clock-matched |
| P37 | The 0DTE volume at the snapshot nearest 14:30 UTC is a fraction of the 19:00 figure | measured | `select ... sum(volume) filter (where expiration like '2026-09-04%') ... where sn.id in (4364, 4381)`: 522,911 at 13:36:48 against 2,167,037 at 19:08:52 | Holds (24 percent). Note the nearest snapshot to 14:30 on 09-04 is 54 minutes early |
| P38 | Options history starts 2026-07-20 for ES and NQ | measured | `select symbol, provider, count(*), min(fetched_at), max(fetched_at) from booksmart_data.options_snapshots group by 1,2`: ES 2026-07-20 06:41:52, NQ 2026-07-20 13:32:08, GC 2026-06-04 04:46:59 | Holds |
| P39 | Whole-chain and front-only day rankings disagree at rho 0.27 to 0.39 | hypothesis recorded | brief:191-194 | Not checked |
| P40 | The strike table is about 12 million rows and a whole-table per-expiration query takes about 3.5 s | hypothesis recorded | brief:181-184 | Not checked |

### 2.3 Q2, the shape

| # | Claim | Label | Evidence | Re-run 2026-09-08 |
|---|---|---|---|---|
| P41 | `SynthInputs` has no clock, weekday or DTE field | mechanism | `ai/mech_directive.py:245-282` | Re-read, holds |
| P42 | `CalendarNext` is a frozen dataclass bound in `build_synth_inputs` as the nearest event | mechanism | `ai/mech_directive.py:236-242`; `ai/mech_inputs.py:303-320`, `:345` | Re-read, holds |
| P43 | `synth_inputs_json` serialises with `asdict` and returns None on failure | mechanism | `ai/mech_inputs.py:352-362` | Re-read, holds |
| P44 | `day_of_week` is derived from the UTC clock and rendered as `day=` in `<frame>` | mechanism | `ai/context_engine.py:459-460`; `ai/prompt_builder.py:1995`, `:2007` | Re-read, holds |
| P45 | `get_current_session` is a four-band UTC model: SYDNEY, ASIA, LONDON, NEW_YORK | mechanism | `killzones/scheduler.py:130-167` | Re-read, holds |
| P46 | `EquityIndexContractCalendar.calculate_expiry` is the third Friday walked back through `_is_business_day` | mechanism | `core/contract_calendar.py:657-680` | Re-read, holds |
| P47 | `calculate_option_expiry` is the OG rule: fourth-to-last business day of the prior month, walked back off a Friday or the day before a holiday | mechanism | `core/contract_calendar.py:547-586` | Re-read, holds |
| P48 | On GC 4385 the monthly 2026-09-24 holds 57,162 OI and the largest weekly (2026-09-18, 32 rows) holds 7,177; ratio 8.0 | measured | C4b | Holds (7.96). 2026-10-27 is also listed, 160 rows, 0 OI, 0 volume |
| P49 | With a 45-day window the next quarterly is outside the chain for two of every three months | analytic | from P26 and P27 (45 days) against the 91-day quarterly spacing; consistent with P9 and P12 (4381 lists 09-18 and 10-16 and no December date) | Not a measurement |
| P50 | No product has a weekday structure in its expirations | hypothesis recorded | brief:87-90 (point 8) | Not checked |
| P51 | The 0DTE OI share is a prior-night figure that moves with vendor trimming | hypothesis recorded | brief:94-97 (point 9) | Corroborated in a different quantity by P4 and P7, not re-derived |
| P52 | Gold's Friday activity prior: about 20 percent above in 09:30 to 10:30, about 15 percent below in 14:00 to 16:00, 17 Fridays | hypothesis recorded | brief:107-111 (point 13) | Not checked |
| P53 | Gold's expiry days run 0.86 on volume and 0.74 on range | hypothesis recorded | brief:112-114 (point 14) | Not checked |
| P54 | Nothing measurable at quarter end, month end, day after opex or quad witch | hypothesis recorded | brief:115-117 (point 15) | Not checked |
| P55 | Pinning is consistent in direction but rests on 4 gold and 3 index dates | hypothesis recorded | brief:118-119 (point 16) | Not checked |
| P56 | Dealer positioning sign is unobservable; opex-week return effects rejected | hypothesis recorded | brief:121-128 (points 17 and 18) | Not checked |
| P57 | Gold carries same-day expirations on 92.9 percent of weekdays before 17:30 UTC | hypothesis recorded | brief:82-86 (point 7) | Consistent with P48: 4385 at 20:49 UTC carries no 09-04 date |

### 2.4 Q3, the rules

| # | Claim | Label | Evidence | Re-run 2026-09-08 |
|---|---|---|---|---|
| P58 | The calendar CAUTION in `_build_digest` fires on `minutes_until <= 60` with a name | mechanism | `ai/mech_directive.py:1064-1074` | Re-read, holds |
| P59 | Mech rows 2026-08-05 to the 20:00 UTC cycle of 2026-09-04: 582 ESU6, 586 GCZ6, 585 NQU6 | measured | `select instrument, count(*) from booksmart_data.staging_mech_directives where brief_mode = 'mech' and created_at >= '2026-08-05' and created_at < '2026-09-04 20:01:00+00' group by 1` | Holds **with the 20:00 cycle row included**. With `<= '2026-09-04 20:00:00+00'` the counts are 581, 585, 584, because the 20:00 cycle rows land at 20:00:02 to 20:00:07. See section 3.5 |
| P60 | `render_directive_block` is the single renderer of `<brief_directive>` | mechanism | `ai/mech_directive.py:1079-1083` | Re-read, holds |
| P61 | The signal review joins on `staging_mech_directives` rows | analytic | from P59 (the rows exist per product per cycle) and the D506 review record; the join itself was not opened this run | Not re-run |

### 2.5 Q4, the narrative mode

| # | Claim | Label | Evidence | Re-run 2026-09-08 |
|---|---|---|---|---|
| P62 | Exactly ten sites branch on the brief-mode string | measured | `Grep brief_mode` over `config.py` and `ai/orchestrator.py`: comparisons at `config.py:362`; `orchestrator.py:2331, 2486, 2629, 2707, 2709, 2748, 2961, 3038, 3040`; the other hits are assignments, keyword arguments, a field validator and docstrings | Holds |
| P63 | `_validate_mech_combination` couples `brief_mode` to `mech_candidate_enabled` and `mech_dimensions_enabled` | mechanism | `config.py:345-379` | Re-read, holds |
| P64 | The `mech_override` block builds content, parses it with the normal parser and returns provider `mech` with zero tokens | mechanism | `ai/orchestrator.py:2172-2205` (parse at `:2181`, provider at `:2198`) | Re-read, holds |
| P65 | `response_validator` is a hook on the fallback chain; a non-None reason raises inside the attempt loop and the loop continues to the next model | mechanism | `ai/orchestrator.py:714`, `:814-820`, `:821-834` | Re-read, holds |
| P66 | `_generate_brief_text_with_fallback` takes a `response_validator` defaulting to `_brief_generation_quality_issue` and forwards the brief provider chain | mechanism | `ai/orchestrator.py:883-911` | Re-read, holds |
| P67 | `brief_producer` is `provider == "mech" and not directive_repaired` | mechanism | `ai/orchestrator.py:2743-2747` | Re-read, holds |
| P68 | The weekly recap contract forbids XML tags, `<brief_directive>` and `<analysis>` | mechanism | `ai/prompt_builder.py:653-654` | Re-read, holds |
| P69 | `brief_output_quality_issue` exists as the degenerate-output guard | mechanism | `ai/output_quality.py:258` | Re-read, holds |
| P70 | `validate_directive` is a repair path over LLM-written directives | analytic | signature at `ai/specialists/fusion.py:522-524` re-read; the repair behaviour was read in the earlier run and is not re-read here | Not re-run |
| P71 | The brief prompt is about 83,000 characters | hypothesis recorded | AGENTS.md's `_load_skill` paragraph quotes 83,461 for the GC signal system prompt; not measured this run | Not checked |

### 2.6 Q5, the shadow field

| # | Claim | Label | Evidence | Re-run 2026-09-08 |
|---|---|---|---|---|
| P72 | `staging_mech_directives` has 32 columns | measured | `information_schema.columns` count for the table: 32 | Holds |
| P73 | `save_staging_mech_directive` takes `brief_mode`, the `brain_*` fields and `inputs_json` | mechanism | `signals/repository.py:924-938` | Re-read, holds |
| P74 | The model docstring defines `brain_*` NULL by design under `mech` and distinguishes it from a `mech_shadow` reference failure by `brief_mode` | mechanism | `core/booksmart_data_models.py:289-297` (the body cites the file without its directory; it is under `core/`, not `storage/`) | Re-read, holds |
| P75 | The C.1 diff scopes by the stored `brief_mode` and never infers mode from NULL brain fields | mechanism | `signals/repository.py:1163-1168`, `:1296-1298` | Re-read, holds |
| P76 | `staging_market_briefs` carries content, session, alignment and directive flags but no directive fields | mechanism | `core/booksmart_data_models.py:264-283` | Re-read, holds |
| P77 | The dashboard history API serialises `staging_mech_directives` rows | mechanism | `websocket/history_api.py:786-791` | Re-read, holds |
| P78 | `inputs_json` is NULL on rows written before migration 0044 | mechanism | `core/booksmart_data_models.py:323-325` | Re-read, holds |

### 2.7 Q6, the blockers

| # | Claim | Label | Evidence | Re-run 2026-09-08 |
|---|---|---|---|---|
| P79 | `CME_HOLIDAYS_2026` is nine dates and 2026-06-19 is not among them | mechanism | `products/cme_holidays.py:12-22` | Re-read, holds |
| P80 | `tests/test_monitoring.py:195` pins `len(CME_HOLIDAYS_2026) == 9`, importing it from `core.market_hours`, which re-exports it | mechanism | `tests/test_monitoring.py:131`, `:195`; `core/market_hours.py:115-116` | Re-read, holds |
| P81 | `_get_us_holidays(year)` is a per-year generator with observed New Year, MLK, Presidents, Good Friday from an exact Easter, Memorial, Juneteenth observed, July 4 observed, Labor Day, Thanksgiving and Christmas observed | mechanism | `core/contract_calendar.py:170-232`; Easter at `:266`; Juneteenth at `:199-206` | Re-read, holds |
| P82 | Both expiry rules walk through `_is_business_day` and therefore through the generator | mechanism | `core/contract_calendar.py:581-586`, `:678-679` | Re-read, holds |
| P83 | The June 2026 quarterly is pinned to 06-18 | mechanism | `tests/test_equity_index_calendar.py:25`, `:51`; `tests/options/test_equity_expiry_resolution.py:39-43` | Re-read, holds |
| P84 | 2026-06-19: ESU6, GCQ6 and NQU6 each have 1,020 minute bars from 00:00 to 16:59 UTC; ES volume 165,442 | measured | C7 | Holds |
| P85 | 2026-07-03: ESU6 1,020 bars to 16:59 UTC, volume 120,274 | measured | C7 | Holds; GCQ6 1,018 and NQU6 1,019 the same day, also ending 16:59 |
| P86 | 2026-05-25: GC has 2,303 bars across the whole day with 55,766 volume | measured | C7: GCM6 1,225 bars, 44,958 volume, plus GCQ6 1,078 bars, 10,808 volume, both running to 23:58 or 23:59 UTC | Holds as the sum of two contracts. ESU6 and NQU6 carry 214 and 202 bars that day |
| P87 | Controls: 2026-06-18 has 1,380 bars per product; 2026-09-04 ESU6 has 1,246 bars ending 20:59 UTC | measured | C7 | Holds |
| P88 | Globex traded a shortened session on at least three dates the static list treats as closed | observed | inference from P84 to P87, held on the 3 dates measured (05-25, 06-19, 07-03); the bars are `source = 'history'` on all three | Separate claim from the measurements |
| P89 | `MarketHoursSpec.is_open` returns False for the whole of any date in `holidays` | mechanism | `products/base.py:56-57` | Re-read, holds |
| P90 | The static list is what every product passes as `holidays`, and six sites import it | measured | `Grep CME_HOLIDAYS_2026 src/booksmart`: `products/es.py:43, :78`; `products/gc.py:36, :61`; `products/nq.py:44, :76`; `killzones/scheduler.py:14, :95`; `ai/specialists/history.py:34, :138`; `core/market_hours.py:115-116` (re-export). `ai/cross_context.py:132` reads `mh.holidays` off the spec | Holds |
| P91 | A 2027 holiday table exists in the exchange-calendars report | hypothesis recorded | brief:295 names the report; not opened this run | Not checked |
| P92 | `resolve_option_expiration` returns `get_third_friday` | mechanism | `options/feeds/config.py:128-135` | Re-read, holds |
| P93 | `resolve_option_expiry_datetime`'s monthly branch calls `resolve_option_expiration` | mechanism | `options/feeds/config.py:204-206` | Re-read, holds |
| P94 | `_expiry_by_root` is seeded from discovery and the fallback at `:1561` is the third-Friday resolver | mechanism | `options/feeds/nats_options_feed.py:1307-1324`, `:1558-1565` | Re-read, holds |
| P95 | `_discover_expirations` uses `get_third_friday` directly | mechanism | `options/feeds/nats_options_feed.py:1922` | Re-read, holds |
| P96 | `adv_fetcher.py:458` and `GCOptionSymbology.monthly_expiration` use `resolve_option_expiration`; `candidate_monthly_contracts` uses `calculate_option_expiry` | mechanism | `options/uoa/adv_fetcher.py:458`; `products/base.py:241-243`, `:298` | Re-read, holds |
| P97 | The body's citation `tests/options/test_expiry_walltime.py:98` for "GC keeps 12:30 CT and the UNADJUSTED third Friday" | measured | `Grep -i UNADJUSTED tests/`: the sentence is at `tests/options/test_equity_expiry_resolution.py:98`, inside `test_gc_resolver_unchanged` (`:97-110`), which asserts OGM6 resolves to 2026-06-19 17:30 UTC. `test_expiry_walltime.py:98` is a timestamp literal inside another test | **Wrong file in the body.** See section 3.5 |
| P98 | Four assertions in three files pin the third-Friday value for a GC monthly, not one | measured | `Grep 'get_third_friday|resolve_option_expiration\(' tests/options -C 2`: `test_equity_expiry_resolution.py:110`; `test_expiry_walltime.py:68-69`; `test_rithmic_feed.py:212-214`; `test_gc_monthly_candidates.py:77-79` (which pins 10-16 two lines under `:76` pinning `calculate_option_expiry("Z") == 11-24`). `test_rithmic_feed.py:513-515` compares the feed to the same function and stays consistent under any change | **Body's "one existing test changes" is an undercount.** See section 3.5 |
| P99 | On GC 4385 the third Friday 09-18 carries a 32-row weekly with 7,177 OI | measured | C4b | Holds |
| P100 | `MarketHoursSpec` carries `tz`, `open`, `close`, `daily_break`, `holidays`, `holiday_names`, `extra_breaks` and no cash-session field | mechanism | `products/base.py:20-41` | Re-read, holds |
| P101 | `signal_capture.py` hardcodes `CASH_OPEN` 09:30 and `CASH_CLOSE` 16:00 | mechanism | `research/signal_capture.py:34-35` | Re-read, holds |
| P102 | `cboe_feed.py` hardcodes 09:30 to 16:15 and uses it inside the poll gate | mechanism | `options/feeds/cboe_feed.py:62-64`, `:181` | Re-read, holds |
| P103 | The code's own statement is that 16:15 is the index-options session close, distinct from the equity cash close | mechanism | `options/feeds/cboe_feed.py:62` comment: "Index options: 09:30–16:15 ET"; `:65` says the poll window widens it by 15 minutes | Re-read, holds. The exchange fact itself (CBOE SPX and NDX regular session ends 16:15 ET) is convention and not measured here |
| P104 | The tape study's RTH band is 09:30 to 15:59 ET for all three products | hypothesis recorded | `docs/mech-calendar/2026-09-07/tape-calendar-effects.md:383-384`, `:429-430` (opened this run; the label stays recorded because the band is that report's definition, not a measurement of the exchange) | Re-read, holds |
| P105 | The prompt prose says the US cash session is 09:30 to 16:00 ET | mechanism | `ai/prompt_builder.py:134`, `:142` | Re-read, holds |
| P106 | The two GC monthlies in the research fell on a Tuesday and a Thursday | hypothesis recorded | brief:88-90; 2026-09-24 (P48) is a Thursday by the calendar | Not checked beyond the calendar |

### Commands

C1, the intraday pairing (output has 14 rows: 12 weekdays and two weekend dates with NULL 0DTE columns):

```sql
with snaps as (
  select id, fetched_at, fetched_at::date as d,
    abs(extract(epoch from (fetched_at - (fetched_at::date + time '14:30')))) as d1430,
    abs(extract(epoch from (fetched_at - (fetched_at::date + time '19:00')))) as d1900
  from booksmart_data.options_snapshots
  where symbol = 'ES' and fetched_at >= '2026-08-20' and fetched_at < '2026-09-05'),
pick as (
  select s.d,
    (select id from snaps s2 where s2.d = s.d order by d1430 limit 1) as id1430,
    (select id from snaps s2 where s2.d = s.d order by d1900 limit 1) as id1900
  from snaps s group by s.d),
agg as (
  select sd.snapshot_id, substring(sd.expiration,1,10)::date as exp, sum(open_interest) as oi, count(*) as n
  from booksmart_data.options_strike_data sd
  where sd.snapshot_id in (select id1430 from pick union select id1900 from pick)
  group by 1,2)
select p.d, p.id1430, p.id1900,
  a0.oi as oi0_1430, b0.oi as oi0_1900, round(100.0*(b0.oi-a0.oi)/nullif(a0.oi,0),1) as pct0,
  a0.n as n0_1430, b0.n as n0_1900,
  aq.oi as oiq_1430, bq.oi as oiq_1900, round(100.0*(bq.oi-aq.oi)/nullif(aq.oi,0),1) as pctq
from pick p
left join agg a0 on a0.snapshot_id = p.id1430 and a0.exp = p.d
left join agg b0 on b0.snapshot_id = p.id1900 and b0.exp = p.d
left join agg aq on aq.snapshot_id = p.id1430 and aq.exp = date '2026-09-18'
left join agg bq on bq.snapshot_id = p.id1900 and bq.exp = date '2026-09-18'
order by p.d;
```

C1 output, weekdays only (d, id1430, id1900, pct0, n0_1430, n0_1900, pctq): 08-20 3134 3142 -32.7 215 178 2.3; 08-21 3228 3229 -7.9 206 201 0.0; 08-24 3325 3333 -84.1 209 123 1.2; 08-25 3419 3449 -46.4 204 155 0.0; 08-26 3539 3555 -58.4 191 138 -0.7; 08-27 3672 3690 -77.6 208 114 21.7; 08-28 3772 3789 -82.9 215 125 1.9; 08-31 3874 3909 -41.5 211 167 -0.1; 09-01 4008 4037 -81.1 206 123 -0.6; 09-02 4127 4158 -54.3 206 155 0.1; 09-03 4251 4282 -28.5 207 170 -2.9; 09-04 4364 4381 -65.7 210 147 2.2.

C2, the per-expiration GROUP BY on 4381, and C2b, its absolute-value form:

```sql
select substring(expiration,1,10)::date as exp, count(*) as n, sum(open_interest) as oi, sum(volume) as vol,
       round(sum(gex_oi)::numeric,0) as gex_oi, round(sum(gex_vol)::numeric,0) as gex_vol
from booksmart_data.options_strike_data where snapshot_id = 4381 group by 1 order by 1;
-- C2b
select substring(expiration,1,10)::date as exp, round(sum(abs(gex_vol))::numeric/1e9,1) as abs_gex_vol_bn,
       round(sum(gex_vol)::numeric/1e9,1) as net_gex_vol_bn
from booksmart_data.options_strike_data where snapshot_id = 4381 group by 1 order by 1 limit 3;
```

C3 and C3c, the doubled pairs:

```sql
select snapshot_id, substring(expiration,1,10) as exp, count(*) as n_rows,
       count(distinct (strike, option_type)) as n_pairs, count(*) - count(distinct (strike, option_type)) as dups
from booksmart_data.options_strike_data where snapshot_id in (4376,4381,4385)
group by 1,2 having count(*) <> count(distinct (strike, option_type)) order by 1,2;
-- C3c
select count(*) as doubled_pairs, sum(case when nd = n then 1 else 0 end) as all_distinct_tuples
from (select strike, option_type, count(*) n, count(distinct (open_interest, volume, bid, ask)) nd
      from booksmart_data.options_strike_data where snapshot_id = 4381 and expiration like '2026-09-18%'
      group by 1,2 having count(*) > 1) t;
```

C4, snapshot cadence, and C4b, GC 4385 per expiration:

```sql
select symbol, fetched_at::date as d, count(*) as n, min(fetched_at)::time(0) as first_t, max(fetched_at)::time(0) as last_t
from booksmart_data.options_snapshots where fetched_at >= '2026-08-31' and fetched_at < '2026-09-05' group by 1,2 order by 1,2;
-- C4b
select substring(expiration,1,10)::date as exp, count(*) as n, sum(open_interest) as oi, sum(volume) as vol
from booksmart_data.options_strike_data where snapshot_id = 4385 group by 1 order by 1;
```

C5, the 0DTE volume share at the ES snapshot nearest 19:00 UTC on each weekday:

```sql
with snaps as (
  select id, fetched_at, fetched_at::date as d,
    abs(extract(epoch from (fetched_at - (fetched_at::date + time '19:00')))) as d1900
  from booksmart_data.options_snapshots
  where symbol = 'ES' and fetched_at >= '2026-08-20' and fetched_at < '2026-09-05' and extract(dow from fetched_at) between 1 and 5),
pick as (select s.d, (select id from snaps s2 where s2.d = s.d order by d1900 limit 1) as id1900 from snaps s group by s.d),
agg as (
  select p.d, p.id1900, sn.fetched_at::time(0) as t,
    sum(sd.volume) filter (where substring(sd.expiration,1,10)::date = p.d) as vol0,
    sum(sd.volume) as vol_chain,
    round((sum(abs(sd.gex_vol)) filter (where substring(sd.expiration,1,10)::date = p.d))::numeric / 1e9, 1) as absgexvol0_bn
  from pick p join booksmart_data.options_snapshots sn on sn.id = p.id1900
  join booksmart_data.options_strike_data sd on sd.snapshot_id = p.id1900
  group by p.d, p.id1900, sn.fetched_at)
select d, id1900, t, vol0, vol_chain, round(100.0 * vol0 / nullif(vol_chain,0), 1) as vol0_share_pct, absgexvol0_bn from agg order by d;
```

C5 output (d, t, vol0, share, abs gex_vol bn): 08-20 18:26 1,860,292 72.3 478.8; 08-21 14:49 532,338 71.2 134.1; 08-24 22:17 662,355 48.0 379.0; 08-25 18:54 1,777,734 80.5 1,066.5; 08-26 19:45 2,300,487 83.1 1,325.4; 08-27 20:54 1,008,835 53.0 0.0; 08-28 20:42 1,007,530 50.5 4,740.8; 08-31 18:56 1,949,280 77.5 834.8; 09-01 20:16 983,597 52.8 2,181.8; 09-02 19:15 2,370,023 81.6 1,182.6; 09-03 18:55 2,899,448 76.8 1,063.4; 09-04 19:08 2,167,037 76.8 1,222.4.

C6, the 2026-08-28 close:

```sql
select sn.id, sn.fetched_at::time(0) as t,
  sum(sd.volume) filter (where substring(sd.expiration,1,10) = '2026-08-28') as vol0,
  count(*) filter (where substring(sd.expiration,1,10) = '2026-08-28') as rows0,
  round((coalesce(sum(abs(sd.gex_vol)) filter (where substring(sd.expiration,1,10) = '2026-08-28'),0))::numeric / 1e9, 1) as absgexvol0_bn,
  round((max(sd.gamma) filter (where substring(sd.expiration,1,10) = '2026-08-28'))::numeric, 4) as max_gamma0
from booksmart_data.options_snapshots sn join booksmart_data.options_strike_data sd on sd.snapshot_id = sn.id
where sn.symbol = 'ES' and sn.fetched_at >= '2026-08-28 17:30' and sn.fetched_at < '2026-08-29'
group by sn.id, sn.fetched_at order by sn.fetched_at;
```

C6 output: 3789 20:42:50 1,007,530 125 4,740.8 0.9321; 3791 21:02:50 1,007,530 125 4,742.9 0.9321. Only two ES snapshots exist after 17:30 UTC that day.

C7, the minute bars:

```sql
select instrument, source, timestamp::date as d, count(*) as bars, sum(volume) as vol, min(timestamp) as first_bar, max(timestamp) as last_bar
from public.minute_bars
where timestamp >= '2026-05-25' and timestamp < '2026-05-26' or timestamp >= '2026-06-18' and timestamp < '2026-06-20'
   or timestamp >= '2026-07-03' and timestamp < '2026-07-04' or timestamp >= '2026-09-04' and timestamp < '2026-09-05'
group by 1,2,3 order by 3,1,2;
```

## 3. Disagreements with the brief

Settled points are settled against the caller's measurement, so each item here carries the command or the `file:line` that would overturn it, and where nothing mechanical settles it the item says so.

### 3.1 B3 describes two facts as one drifting hardcode

The brief says three RTH hardcodes exist and "two of them disagree by fifteen minutes". Two of the three are the equity cash session and agree with each other and with the tape study: `research/signal_capture.py:34-35` (09:30 to 16:00, P101), `ai/prompt_builder.py:134` and `:142` (09:30 to 16:00, P105), `tape-calendar-effects.md:383` (09:30 to 15:59, P104). The third, `options/feeds/cboe_feed.py:62-64`, is 09:30 to 16:15, its own comment says "Index options: 09:30–16:15 ET" (P103), and it is read only inside the options poll gate at `:181` (P102), which `:65` then widens by 15 minutes. That is the CBOE index-options session, which closes 15 minutes after the cash close, and it is the right number for a poll gate on that feed. Migrating it to 16:00 would stop polling while `_NDX` and `_SPX` are still trading. So B3's blocker is real (there is no authoritative cash-session source, P100) but its evidence is misread: nothing has drifted, and only two of the three named sites are candidates for the new field.

### 3.2 B1 is narrower than stated for expiry math and wider than stated for market hours

The brief says "the holiday table covers 2026 only" and frames the defect as a silent rollover. Two things the brief does not say:

1. The repo already has a second holiday source that rolls over. `core/contract_calendar.py:170-232` is a per-year generator (P81), and both expiry rules already walk through it (P82). The static 2026 list (P79) does not feed expiry math. So for the exchange-rule facts in Q2 the rollover blocker does not exist today; what exists is that the two sources disagree, on Juneteenth (P79 against P81), and the generator is the correct one for expirations (P83).
2. The static list is applied as a closure list (`MarketHoursSpec.is_open` returns False on any listed date, P89) and the tape refutes that reading on three of its nine dates: Globex traded 1,020 one-minute bars to 16:59 UTC on 2026-07-03 and a full day on 2026-05-25, and traded the same shortened session on 2026-06-19, which is not on the list at all (P84 to P88). So the larger defect is semantic, not calendrical: a design that reads `holiday_today` off `MarketHoursSpec.holidays` and treats it as "closed" is wrong on about six days a year, in the direction of telling the trader a market is shut while it prints bars. That is why Q6 B1 keys a schedule by holiday name rather than adding 2027 dates to a closure list.

The overturning command for anyone who wants to re-check the tape half is C7; the healthy case (a full trading day) returns 1,380 bars per product, as 2026-06-18 does.

### 3.3 The brief's Q4 instruction on where the narrative branch lives

The brief says the narrative mode "must not reuse the `mech_override` short-circuit" and that "a parallel branch is needed" at the two specialist-cycle call sites. I disagree with the location and agree with every property the instruction is protecting. The properties: the LLM is actually called, the result's provider is a real provider name, `mech` and `mech_shadow` keep skipping the LLM. Q4 satisfies all three. The reason to disagree on location is measured: ten sites already branch on the mode string (P62), five of them as membership tests whose meaning is "the directive is canonical", and the override block at `orchestrator.py:2172-2205` (P64) is the one place that holds the mech directive and knows it is mech-authored. A parallel branch at `:2623-2639` and `:2955-2969` would be an eleventh and twelfth mode test, and the narrative would have to re-derive the directive that the override block already has in hand. This is a design disagreement and no command settles it; it is for the adjudicator. If the operator rules for a parallel branch, the parser contract, the byte-equal producer test and the fallback-to-mech behaviour in Q4 are unchanged; only the call site moves.

### 3.4 Settled point 9's second sentence: the volume share is safe but is not informative

Point 9 says the volume share of the 0DTE block is "the safe input". Safe, yes, because volume is updated through the day. Informative day to day, no, unless it is clock-matched: measured this run (P36, C5), the share reads 71 to 83 percent on the eight sessions whose comparison snapshot fell between 14:49 and 19:45 UTC and 48 to 53 percent on the four whose snapshot fell after 20:16 UTC. Its dispersion is set by the clock, not by the day. That is why Q1 compares the front block's volume against its own clock-matched history rather than reporting a share. This is a refinement of point 9, not a contradiction of it.

### 3.5 Numbers and citations in my own body that did not reproduce

The dispatch asks for every measured figure that fails to reproduce. These are corrections to Q1 to Q6 as written; the body is not edited.

| Body says | Re-run says | Consequence |
|---|---|---|
| The 0DTE OI "fell 28.5 to 84.1 percent over the same window on every one of the 12 days" (Q1) | Fell on all 12, but the range is 7.9 to 84.1 (P5). 2026-08-21's comparison snapshot is 14:49:37 UTC, not 19:00, because the ES feed produced nothing after that time that day; 11 of 12 lie in 28.5 to 84.1 | The design does not change. The sentence overstates the floor, and the method it describes ("nearest snapshot") needs the tolerance Q1 already states for the baseline ("within one poll interval") applied to the measurement too; under that tolerance 08-21 has no pair and the population is 11, not 12. The same tolerance would also have excluded 09-04's 13:36 snapshot from a "14:30" pairing (P37) |
| "front block on a `gex_vol` basis is 1,222 bn against the next expiration's 26 bn" (Q1) | True for `sum(abs(gex_vol))`; the net sums are minus 29.8 bn and plus 0.9 bn (P11) | The body should have said "absolute". `front.abs_gex_vol` in Q2 is named correctly; the Q1 sentence is not |
| Mech rows "582 ESU6, 586 GCZ6, 585 NQU6 from 2026-08-05 to 2026-09-04 20:00 UTC" (Q3, Q5) | 582, 586, 585 with the 20:00 UTC cycle row included (`< 20:01`); 581, 585, 584 with a strict `<= 20:00:00` (P59) | Off by one per product under the literal reading of "to 20:00 UTC". Nothing in the design depends on the exact count |
| "53 ms" for the per-snapshot GROUP BY (Q1) | 57 ms (P13) | Within noise |
| "`tests/options/test_expiry_walltime.py:98` reads 'GC keeps 12:30 CT and the UNADJUSTED third Friday'" (Q6 B2) | That sentence is at `tests/options/test_equity_expiry_resolution.py:98`, in `test_gc_resolver_unchanged` (P97). `test_expiry_walltime.py:98` is a timestamp literal | Wrong file. The substantive claim (a test pins the third Friday for GC and turns red with the fix) holds, at the corrected citation |
| "One existing test changes" (Q6 B2 cost) | Four assertions in three files pin the third-Friday value for a GC monthly: `test_equity_expiry_resolution.py:110`, `test_expiry_walltime.py:68-69`, `test_rithmic_feed.py:213-214`, `test_gc_monthly_candidates.py:77-79` (P98) | Undercount by three. The B2 decision is unchanged; its cost line is wrong, and the last of the four is the interesting one, because it pins the wrong date two lines under an assertion of the right rule |

Everything else the body labels measured reproduced exactly: P3, P4, P6, P7, P9, P10, P12, P14 to P20, P28, P38, P48, P62, P72, P84 to P87, P90, P99.

## 4. What would change my answer

One line per decision, including the four blockers. Where a condition has already fired, it says so.

- **Q1, ledger computed in the engine and persisted as a JSON column beside `bucket_metrics`.** Changes to a separate table if the plan decides the 20-session baseline must be queryable by research across products in SQL rather than read back per product by the engine; nothing measured pushes that way (P14: 3,362 bytes per snapshot for the precedent column).
- **Q1, front block measured on volume against its own clock-matched history.** Changes if the clock-matched volume ratio shows no dispersion across sessions; C5 shows 1.78 M to 2.90 M contracts across the six sessions sampled between 18:26 and 19:45 UTC, so there is dispersion to report. Would not change back to a chain share (P36).
- **Q1 and Q3 EXPIRY, the traded-gamma comparator `abs_gex_vol_ratio`. A change condition has already fired.** P35 measured 4,740.8 bn at 16:42 ET on 08-28 against 1,222.4 bn at 15:08 ET on 09-04, with a maximum 0DTE gamma of 0.9321, and 0.0 at 16:54 ET on 08-27. So after the front block settles the quantity is either a singularity or zero, and in the last hour before settlement it is dominated by the ATM strike's gamma rather than by traded size. Two things follow now, without waiting for the plan: the front-block ratios must read None once the clock passes `front.settles_utc`, which Q2 already carries as a field but the body does not name as a gate; and if the design's own 20-session baseline shows the gamma ratio's dispersion in the 15:00 to 16:00 ET band is set by moneyness rather than by session, `abs_gex_vol_ratio` is dropped and EXPIRY reads volume only. The volume ratio is unaffected by either (volume freezes at settlement, P35: 1,007,530 at both post-close snapshots).
- **Q1, far blocks ranked by OI over DTE 1+.** Changes if an ES or NQ snapshot ever shows the largest DTE 1+ block moving more than the 21.7 percent outlier between two intraday snapshots on a day with no overnight update (P6). One further note the body omits: as the GC monthly nears termination and the next monthly accrues OI (10-27 held 0 on 4385, P48), `largest` will legitimately flip from one date to the other some days before 09-24. The rule is well defined either way; if the operator wants both named, `second_largest` is one more block of the same shape.
- **Q1, key includes the root.** Changes only if the 09-18 capture shows the payload carries one root on the third Friday itself; the key is still free and still harmless.
- **Q2, the field list.** Adds pinning distance only after the month of `inputs_json` plus the review's outcome show a measurable pin; adds a month-end flag only if the same instrument shows anything, never from a tape proxy (P54, P55).
- **Q2, DTE derived at bind time, never stored.** Would not change.
- **Q2, `holiday_today` as a name rather than a boolean.** Would not change while P84 to P88 stand.
- **Q3, zero directive mutation.** Changes when the weekly review, joined on `inputs_json`, shows signal outcomes differ by `front.rank` quintile over a sample the review itself accepts; it is the only instrument that measures outcome rather than activity.
- **Q3, GC FRIDAY as a prior in the New York morning.** Changes if a re-measure over more Fridays loses the effect, or if the operator rules that activity priors do not belong in the digest at all (P52 is 17 Fridays).
- **Q3, AM SETTLED deferred.** Written or dropped by the 2026-09-18 capture between 13:30 and 14:30 UTC.
- **Q3, no CAUTION at settlement.** Changes if the futures tape around 16:00 ET on ES and NQ, or 12:30 CT on GC, shows a measured range or volume step distinct from the ordinary close.
- **Q4, a flag on `mech` plus a parameter, inside the override block.** Changes to a new mode value if any of the ten branch sites (P62) is found to test membership in `{mech, mech_shadow}` for a reason other than "the directive is canonical", so that narrative must be distinguishable there. None was found. Changes location, not contract, if the operator rules for the brief's parallel branch (section 3.3).
- **Q4, the number check over a small prompt.** Weakens by design if the operator wants the narrative to draw on prompt sections the mech did not use; that is a product call, and the honest statement is that the check is only as strong as the allowed set is small.
- **Q4, fallback is today's mech output.** Would not change.
- **Q5, five nullable columns on the diff row.** Changes to a separate table if a proposal ever needs to be more than one bounded object per row, or if the dashboard's byte budget objects; `history_api.py:786-791` serialises a lean subset today, so it does not (P77).
- **Q5, rejected prose not stored.** Changes if the rejection rate is high enough that the reason string is not enough to diagnose; the count is in `narrative_status`, so the trigger is measurable.
- **B1, per-year generator plus a name-keyed schedule map, warning at 60 days.** Changes to a maintained library if the CME publishes schedules the name-keyed map cannot express, such as a holiday whose early-close time differs between GC and ES; on 06-19 and 07-03 all three ended 16:59 UTC (P84, P85), so it does not today. Changes from a warning to a hard failure if the operator prefers a test that fails on the calendar day.
- **B2, fix `resolve_option_expiration` in this task.** Changes to a handoff only if one of the four pinned tests (P98) turns out to guard a live consumer that needs its own migration; the ledger's `matches_rule` would still make the defect visible in the meantime.
- **B3, `cash_session` on the spec at 09:30 to 16:00 ET for all three, `cboe_feed` untouched.** Changes if the operator wants GC's pit session; nothing in the repo measures against it (P101, P104, P105). The `cboe_feed` half changes only if its 16:15 is shown to be something other than the index-options close (P103).
- **B4, monthly by size with the rule as cross-check.** Changes if a GC chain ever shows two DTE 1+ blocks within a factor of two of each other on a date when neither is the near monthly; the ratio today is 8.0 (P48).

## 5. What I would not build, and why

Held to the same bar as what I would. Each reason is a claim and carries its label.

- **A calendar or holiday library.** It needs an image rebuild (the brief says so at brief:260-262; hypothesis recorded), it does not know the OG termination rule that `core/contract_calendar.py:547-586` already gets right (P47), and its CME schedule would need the same per-year pin as the generator. The generator plus a name-keyed map is smaller and already half built.
- **A per-expiration table.** Cadence is 41 to 65 ES snapshots a day (P28) times about 29 expirations (P9), so about 1,500 rows a day for ES alone and around 4,000 across products, for a live path that reads one snapshot and a 20-row baseline. The JSON column follows the `bucket_metrics` precedent at 3,362 bytes (P14).
- **Any directive-mutating calendar rule now.** The research found no calendar effect on direction, conviction or probability (P50, P53, P54, P55, P56), and the one positive finding is an activity prior on 17 Fridays (P52). The month of `inputs_json` is the instrument that could earn one; writing one first would be a rule from a tape ratio.
- **A new `brief_mode` value.** Ten branch sites (P62), five of which would each need the new value added, and the failure mode is the one that is missed.
- **Vocabulary regexes over the narrative prose.** "Pin", "volatile" and "quarter end" occur in the sentences that deny them; a pattern rejects the denial and teaches paraphrase. Analytic, traced against the suppressions list in Q3; the audit is the stored prose.
- **Storing rejected prose.** The table is read by the dashboard (P77); a corpus of text nobody may read as a brief in a served table is a liability, and the reason string carries the diagnostic value.
- **A holiday boolean or an "expiring today" boolean.** The tape refutes "holiday means closed" on three of nine listed dates (P84 to P88), and "expiring today" is true on nearly every weekday for all three products (P57 and the ES and NQ daily listings in P9).
- **The 0DTE OI share, anywhere.** It fell 7.9 to 84.1 percent between mid-morning and mid-afternoon on 12 of 12 ES sessions while the far block moved within 3 percent on 11 of 12 (P4 to P6). The type in Q2 has no such field, so a future rule cannot read it by accident.
- **A DTE-weighted gamma total.** `total_gex_weighted` is already a copy (P32) and tenor weighting does not rank days (brief:70-76; hypothesis recorded). A second differently scaled gamma number in the prompt has no consumer.
- **Whole-chain ratios for the expiring block.** The chain OI is 57.5 percent one block on ES (P9), and the volume share's dispersion is set by the clock, not the day (P36).
- **Querying the strike table at mech-cycle time.** One snapshot is 57 ms (P13) but the 20-session baseline is not, and no query can be fresher than the last snapshot, which arrives every 10 minutes on ES and only between 13:25 and 20:11 UTC on NQ (P28), with the payload itself 15 minutes delayed (P29).
- **Migrating `cboe_feed.py`'s 16:15.** It is the index-options session close read inside a poll gate (P102, P103); moving it to 16:00 would stop polling while the index options still trade.
- **A test that fails when the holiday calendar runs out.** It fails for whoever runs the suite that day, on a tree they did not change, and the first response to that is a skip marker. A monitoring warning 60 days out reaches the operator instead. Analytic, traced against how the `len == 9` pin (P80) already behaves: it protects the count, not the rollover.
- **Applying the model's proposed adjustment in a shadow directive.** That is a second directive path, which the operator's settled point 2 forbids in a different shape; `proposed_json` records the counterfactual without executing it.

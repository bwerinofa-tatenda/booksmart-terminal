# Mech calendar, expiration and DTE awareness, plus the narrative brief layer: implementation plan

Revision 2, 2026-09-08. Cites `file.py:NNN` against `df7beb31` on `main`.

Revision 1 cited against `1328588c` and its two working-notes sections (0.1, 0.2) are kept
unchanged below. Revision 2 supersedes nothing in them; it adds the premises, decisions and steps
that revision 1 never reached, and re-anchors every citation on an identifier plus its exact text,
because revision 1's line anchors were taken against the earlier commit.

```
STATUS: revision 3 REJECTED by review. Revision 4 in progress. NO CODE WRITTEN. The operator's stop still holds at the first code commit.
LAST UPDATED: 2026-09-08, on accepting the plan review in full
AUTHOR: revision 3 is the main session's, not a planner subagent's. Reason in 0.3 below, and it is a finding rather than a convenience. Revision 4 is the main session's for the same reason.
TOOLS: shell available and exercised this revision (ls, grep, git, psql through the sanctioned PowerShell docker exec path). Revision 2's "NO SHELL" line was true of that run only; it is kept in 0.3 because the CAUSE turned out to be structural.
DONE:
  - revision 1 (fable-planner, killed): sections 0.1 and 0.2, unchanged and inherited
  - revision 2 (opus-planner, died on the session rate limit): the revision header and the two working-notes sections re-anchored
  - revision 3 (this session): sections 0.3, 1, 2, 3, 4 and 5, written against the source read this session. Committed 7f4f7466. REVIEWED AND REJECTED.
  - plan review received, saved 54d82d17, adjudicated and accepted IN FULL at 3ba505d2. tasks/mech-calendar-plan-review-2026-09-08.md, 295 lines. 9 blockers, 10 majors, 10 minors accepted; 6 refutations accepted as refuted; nothing overturned. Three findings re-verified here first: B9 (engine.py:311-340 is a dict literal), B6 (engine.py:492-497 gates the DTE>=2 subset), B2 (products/cme_holidays.py:24 already exists).
NEXT: WRITE REVISION 4, in this session, no subagent running. The work list is the review's own "What must change for this to pass", items 1 to 10, plus the four decisions recorded in the review's Adjudication section. Order matters and it is NOT the step order: B3 first, because it adds a step and renumbers everything after it; then B8's criteria, because they gate what the steps must deliver; then steps 1 to 11 in order; then the premises table last, because the rewrites change which rows are load-bearing. Nothing here is implementation. THEN PAUSE.
DECIDED: sections 3 and 4 of this file, plus four calls taken on the review: the early-close TIME stays UNKNOWN with a reason rather than guessed; the baseline read lives in the engine, which already holds the repository; step 10 ships BEFORE step 9; the model returns an enumerated state and lean with named placeholders in otherwise free prose. Reasoning in the review file's Adjudication section. Nothing reopens the adjudication's sections 2, 3 or 4.
OPEN: B2's early-close TIME is unsourced and is now deliberately shipped as UNKNOWN, so a follow-up owns sourcing it. P30 (the 120 s timeout) was not re-run by the reviewer and stays UNVERIFIED rather than being promoted. H's gate is no longer blocked on the GC open-interest diagnosis: the fault recovered at 14:00 UTC on 2026-09-08 and the 30-day frequency now separates a benign 22:00 UTC settlement population from two real morning episodes, which is enough to ship the gate with a stated default. See 3.9, step 6, and opex-2026-09-07.md.
```

## Working notes

(Findings with `file:line`, and what was ruled out with the reason. Nothing deleted; a wrong note is marked wrong and replaced beside it.)

### 0.1 Inherited spine, not re-litigated here

From `docs/mech-calendar/2026-09-07/adjudication.md` §2 (both legs independently), §3 (adjudicator, coding), §4 (operator, 2026-09-08). The plan turns these into steps and does not reopen them.

- Ledger: computed in the options engine off enriched quotes; one nullable versioned JSON column on the options snapshot row; keyed (expiration date, root); front expiration is what is ranked; 20-session clock-matched baseline, one snapshot per session, minimum 12 eligible with a positive median, actual count always shown; volume ratio is the headline; gamma ratio None past `front.settles_utc` and provisional; leg A's unit convention (no ES/NQ proxy dollars, no cross-product comparison, versioned unit label); never the 0DTE OI share; no tenor weighting.
- CalendarFacts: frozen dataclass, pure, bound in `build_synth_inputs`, None means unknown with a reason; no generic `rth_close`; cash close and index-options close are different facts.
- Display: three fact lines (EXPIRY, BLOCK, GC FRIDAY) plus AM SETTLED held disabled pending 2026-09-18; zero directive mutation; suppressions as prompt clauses and digest absences, never regex over prose.
- Narrative: four categories (values bound by code, state claims checked against the directive, interpretation free, contradiction blocked); inside the override block `orchestrator.py:2172-2205`, flag on `mech`, not a fourth mode; provenance off the artefact not the provider string; on any rejection deliver today's mech output.
- Shadow: leg A's single versioned nullable JSONB envelope on `staging_mech_directives`, values not references, rejections and provider failures in the denominator, pre-declared target (mid-price direction at 30 and 60 minutes from first valid reference; ties separate; neutral primaries separate stratum). Never applied, never shown.
- B1: generator (`contract_calendar._get_us_holidays`) supplies dates and names; name-keyed map supplies semantics (full closure / early close with time / unknown); unknown is legal and makes clock facts None; coverage validated over the range a calculation touches; warn 60 days before horizon end; never certify an unverified exception as ordinary. No calendar package. No test that fails on a calendar day.
- B2: `resolve_option_expiration` delegates to `calculate_option_expiry`; four pinned assertions in three files; `test_gc_monthly_candidates.py:77-79` is a scope decision.
- B3: `cash_session` on `MarketHoursSpec` (09:30 to 16:00 ET); `signal_capture.py` migrates; `cboe_feed.py` 16:15 untouched (different fact); prompt prose untouched (forward-only).
- Out of scope, own task: `MarketHoursSpec.is_open` closed-all-day defect (leg B P84 to P89).

### 0.2 Things the legs disagreed on that the adjudication settled, kept so nobody re-proposes them

- Leg A `mech_narrative` mode value: rejected (§4.2, `config.py:362` cross-validator).
- Leg A constrained-composition grammar for all prose: rejected for category 3 (§4.1); its value binding survives as category 1.
- Leg B numeric allowlist over free prose: rejected as the value mechanism (passes "Delay is 20 minutes"); its free prose survives as category 3, its tag and directive-block checks survive.
- Leg B five typed columns for the shadow: rejected (§4.3) for leg A's envelope.
- Leg B's `abs_gex_vol_ratio` as co-headline: demoted by its own P35 (§3.2).
- Leg A settlement class `unknown` everywhere: kept as the value until the 09-18 capture, but keyed by root (§3.1).

### 0.3 Why revision 3 is the main session's, and the tooling finding behind it

Revision 2 recorded `NO SHELL THIS SESSION` and treated it as an instance of the intermittent Bash
fault that `AGENTS.md` documents. It is not that. Measured 2026-09-08:

`.claude/agents/opus-planner.md:6` reads `tools: Glob, Grep, Read, Write, Edit, WebFetch, WebSearch`.
There is no `Bash` and no `PowerShell` in it. The agent had no shell because its definition gives it
none, so the absence is permanent rather than intermittent, and re-dispatching would reproduce it
exactly.

🔑 **That makes `opus-planner` structurally unable to satisfy the plan rule this project imposes on
every plan.** `AGENTS.md` requires a `## Premises` table whose evidence column is "the command or
`file:line` that established it, and the date it was run", both plan reviewers audit that table, and
a load-bearing claim absent from it is a blocker. An agent with no shell can only ever supply
`file:line`. It cannot run `pytest`, `ruff`, `git` or `psql`, so it can never label a row
**measured**, and its every premise is capped at **mechanism**. Compare `fable-planner`, the same
role, whose line 6 carries both shells.

The one-line fix is `tools: Glob, Grep, Read, Write, Edit, Bash, PowerShell, WebFetch, WebSearch`, in
that file, matching `fable-planner`. It is the same shape as D484, which added `PowerShell` to five
Bash-carrying definitions for this class of problem.

⛔ **It is NOT applied. The edit was refused by the permission classifier**, so it sits in bin 2 as
finished but unapplied: the file, the exact replacement line and the reason are all above, and
applying it is one edit whenever the operator wants it. Until then, route planning that needs
measured premises to `fable-planner`, or write it in the main session as this revision does.

Three further reasons revision 3 is written here rather than re-dispatched, so nobody re-argues it:
`opus-planner` is rate-limited until 17:00 Africa/Harare; the operator ruled a second `fable-planner`
unnecessary on this tree; and this session adjudicated the council and found the GC open-interest
defect, so it holds the deepest context on the subject.

## 1. Goal and success criteria

### 1.1 What this task delivers

Gold and the index products get **calendar and expiration awareness in the mechanical pipeline**, and
a **narrative layer** that turns those mechanical facts into prose without being allowed to invent
them or to contradict them.

The operator's framing is the specification: the signal path stays mech so it stays consistent and
does not depend on variable AI prose; the model's job is stringing facts into prose and interpreting
them. Expiring gamma is in scope because it drives hedging pressure, which makes DTE a first-class
input rather than a decoration.

Eight deliverables, A to H. Each is a numbered step in section 4 and each ships independently green.

| id | deliverable | ships in step |
|---|---|---|
| A | per-expiration ledger on the options snapshot | 3, 4, 5 |
| B | frozen `CalendarFacts` bound into `build_synth_inputs` | 7 |
| C | three display fact lines in the digest | 8 |
| D | the narrative layer and its four categories | 9, 10 |
| E | the shadow record envelope | 11 |
| F | holiday calendar with names and semantics (B1) | 2 |
| G | `resolve_option_expiration` corrected (B2) | 1 |
| H | the open-interest availability gate | 6 |

### 1.2 Success criteria, checkable and binary

The task is done when every line below is true. This list is the close. A narrative close is not.

1. `PYTHONPATH=src python -m pytest tests -q` passes, and the pass count is higher than at
   `df7beb31` by at least the number of tests this plan adds.
2. `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`. The `--no-cache`
   is load-bearing; without it this gate reports clean on a tree that is not.
3. Every step in section 4 has its red commit and its green commit, in that order, in `git log`.
4. `alembic upgrade head` reaches `0046`, and `alembic downgrade 0045` then `alembic upgrade head`
   round-trips without error.
5. A brief generated with the narrative flag off is byte-identical to the same brief at `df7beb31`.
   This is the anti-goal check: the mech directive must not move.
6. A brief generated with the narrative flag on carries prose whose every numeral was rendered by
   code, and whose state claims match the directive.
7. No step deleted logic it did not add.

### 1.3 Anti-goals, stated once here and repeated in the steps that risk them

- **The directive is never mutated by any of this.** Not by the ledger, not by the calendar facts,
  not by the narrative layer. Display and narration read the directive; they do not write it.
- **No fourth `brief_mode` value.** See 3.6.
- **No regex over generated prose** as a suppression or validation mechanism. See 3.7.
- **No calendar package added.** See 3.2.
- **No 0DTE open-interest share is ever read.** It is structurally stale, and the adjudication ruled
  it out on both legs independently.
- **No cross-product comparison of ledger units**, and no ES/NQ proxy dollars.

## 2. Premises

Every load-bearing factual claim this plan rests on, one claim per row, one label per row. **measured**
means a command was run this session and its output read. **mechanism** means the code was read and
says so. **observed** means it was seen in output that was not a controlled measurement.

An inference drawn from a measurement is a separate row and does not inherit the measurement's label.

| # | claim | label | evidence | date |
|---|---|---|---|---|
| P1 | The alembic head is `0045`, so this task's migration is `0046` with `down_revision = "0045"` | measured | `ls alembic/versions/` plus `grep "^revision\|^down_revision" alembic/versions/*.py` | 2026-09-08 |
| P2 | `resolve_option_expiration(month, year_digit, as_of)` returns the third Friday of the CONTRACT month | mechanism | `options/feeds/config.py:128-135` | 2026-09-08 |
| P3 | `GCContractCalendar.calculate_option_expiry(month_code, year)` implements the OG rule: 4th-to-last business day of the month PRIOR to the contract month, walking back one business day off a Friday or the day before a holiday | mechanism | `core/contract_calendar.py:547-587` | 2026-09-08 |
| P4 | That function's docstring claims it reproduces both monthly chains the system has ingested, OGQ6 on 2026-07-28 and OGV6 on 2026-09-24 | mechanism (a PRIOR measurement recorded in code, NOT re-run by me) | `core/contract_calendar.py:561-564` | 2026-09-08 |
| P5 | The two functions disagree for OGV6: P2 gives 2026-10-16, P3 gives 2026-09-24, a 22-day gap | mechanism | the two cited blocks, and `tests/options/test_gc_monthly_candidates.py:77-80` asserts both values | 2026-09-08 |
| P6 | `tests/options/test_gc_monthly_candidates.py:77-79` asserts the WRONG value as a deliberate contrast, so fixing P2 breaks this assertion | mechanism | `tests/options/test_gc_monthly_candidates.py:65-80` | 2026-09-08 |
| P7 | The signature shapes differ: P2 takes `(month:int, year_digit:int)`, P3 takes `(month_code:str, year:int)`, so delegation needs a number-to-code map and `resolve_option_year` | mechanism | the two signatures | 2026-09-08 |
| P8 | `options/feeds/config.py` is the GC/Rithmic options module, not a product-generic one, so delegating it to a GC calendar is coherent | mechanism | `_gc_options_spec()` at `options/feeds/config.py:210-214` imports `products.gc.GC` | 2026-09-08 |
| P9 | `resolve_option_expiration` has three callers: `products/base.py:241`, `options/uoa/adv_fetcher.py:458`, and `options/feeds/config.py:204` | measured | `Grep resolve_option_expiration` over the repo | 2026-09-08 |
| P10 | `_get_us_holidays(year)` returns a bare `set[date]`. It carries no names, no early closes, and no notion of an unknown day | mechanism | `core/contract_calendar.py:170-232` | 2026-09-08 |
| P11 | Its own docstrings twice say it is simplified and that production should use `pandas_market_calendars` | mechanism | `core/contract_calendar.py:158-159` and `:173` | 2026-09-08 |
| P12 | The options engine pass 1 already has, per quote, `q.expiration`, `oi`, `volume`, `gamma` and `dte`, in one loop | mechanism | `options/engine.py:458-490` | 2026-09-08 |
| P13 | `oi_coverage = oi_weight_total / all_weight_total`, where the weight is OI when positive else session volume | mechanism | `options/engine.py:476-483` and `:542` | 2026-09-08 |
| P14 | The engine already carries a DTE-conditional weight rule: DTE<=1 prefers volume, DTE>=2 is OI-strict unless the structural valve fired | mechanism | `options/engine.py:500-510` | 2026-09-08 |
| P15 | `options_snapshots` has no per-expiration column. Its columns are id, symbol, provider, fetched_at, spot_price, total_gex_oi, total_gex_vol, zero_gamma_strike, call_wall_strike, call_wall_gex, put_wall_strike, put_wall_gex, pc_ratio, top_5_gex, bucket_metrics, created_at, total_gex_weighted, gross_gex, gex_basis, oi_coverage, spot_source | mechanism | `core/booksmart_data_models.py:414-447` | 2026-09-08 |
| P16 | `options_strike_data` has NO root column, so a per-expiration key cannot be recovered from stored rows by root | measured | `information_schema.columns` over `booksmart_data.options_strike_data` | 2026-09-08 |
| P17 | GC `oi_coverage` read 0.000 across all 16 snapshots in the 04:00-11:00 UTC window today, with 0 of 1,312 strikes carrying positive OI | measured | psql over `booksmart_data.options_snapshots` and `options_strike_data` | 2026-09-08 |
| P18 | ES over the same window read 4,499 of 5,396 strikes with positive OI, so the fault is not stack-wide | measured | same query, ES | 2026-09-08 |
| P19 | GC is not structurally OI-free: 97,623 positive-OI rows over the preceding 7 days | measured | psql, 7-day bounded count | 2026-09-08 |
| P20 | The healthy case for P17's own query reads 0.985 to 1.000 on all 13 ordinary weekdays in the window, including the Monday after a normal weekend | measured | the absence-rule control, same query, 13 days | 2026-09-08 |
| P21 | The cause of P17 is UNRESOLVED. A provider split fits (GC is Rithmic, ES is CBOE) but a roll or a subscription fault looks identical from here | observed | P17 to P20 together; no probe has separated them | 2026-09-08 |
| P22 | `config.py:362` refuses to start when `AI_MECH_CANDIDATE_ENABLED` is set and `brief_mode` is not in `{mech, mech_shadow}` | mechanism | `src/booksmart/config.py:362-365` | 2026-09-08 |
| P23 | The orchestrator's mech override block builds content, parses it, and RETURNS EARLY with `provider="mech"` and `model="mech-directive-v1"` | mechanism | `ai/orchestrator.py:2166-2205`, early return at `:2196-2205` | 2026-09-08 |
| P24 | `brief_producer` is derived from the text provider, so a real LLM in the narrative path would stamp a non-mech provider on a mech-authored directive | mechanism | P23's `provider="mech"` literal, read against the derivation | 2026-09-08 |
| P25 | `staging_mech_directives` already carries a nullable `inputs_json` added by migration 0044, and nothing may require it because every pre-0044 row is NULL | mechanism | `core/booksmart_data_models.py:321-325` | 2026-09-08 |
| P26 | `SynthInputs` is a frozen dataclass built in `build_synth_inputs` and returned at `mech_inputs.py:326` | mechanism | `ai/mech_directive.py:245-283`, `ai/mech_inputs.py:326-334` | 2026-09-08 |
| P27 | `build_synth_inputs` already selects a calendar event by minimum `minutes_until` rather than feed order, and degrades to None when no entry carries a numeric value | mechanism | `ai/mech_inputs.py:299-320` | 2026-09-08 |
| P28 | GC's monthly terminations in view are 2026-09-24 (a Thursday) and 2026-10-27 (a Tuesday), carrying 160 strikes each against 32 for the surrounding weeklies | measured | live chain query | 2026-09-08 |
| P29 | A GC monthly is therefore identifiable by listing size or by the calendar rule, and NEVER by weekday | mechanism (inference from P28, and a separate claim from it) | P28 plus P3's rule, which produces a Thursday whenever the 4th-last business day is a Friday | 2026-09-08 |
| P30 | A join across a wide window on `options_strike_data` times out at 120 s; bound it, or read `oi_coverage` off the snapshot, which answers availability with no join | measured | the timed-out query and its bounded replacement | 2026-09-08 |
| P31 | `.claude/agents/opus-planner.md:6` gives that agent no shell | measured | `Grep "^tools:" .claude/agents/` | 2026-09-08 |
| P32 | `NUM_TO_MONTH_CODE` already exists, at `core/contract_calendar.py:38` module-level and `:495` as a `GCContractCalendar` ClassVar, and is already used at `:337`, `:410` and `:675` | measured | `grep -n "MONTH_CODE_TO_NUM\|NUM_TO_MONTH_CODE" src/booksmart/core/contract_calendar.py` | 2026-09-08 |
| P33 | The `brief_mode` allowed set is exactly `{"llm", "shadow", "mech_shadow", "mech"}` | measured | `grep -n "allowed" src/booksmart/config.py`, line 338 | 2026-09-08 |

### 2.1 Premises this plan does NOT have, recorded as such

- ⛔ **Whether `resolve_option_expiration`'s wrong fallback is reached on a live path that feeds a
  brief has NOT been measured.** Both council legs raised it and neither settled it. The fix in step 1
  is correct regardless, because the function is wrong on its own terms; but nobody may claim this
  task fixed a live brief defect until that path is traced. Treat it as an open question, not as a
  justification.
- ⛔ **The holiday table's coverage past 2026 has not been validated.** Step 2 builds the validator
  that would answer it and runs it; the answer is not a premise going in.
- ⛔ **The AM/PM settlement rule for the index products is unsettled** and waits on a payload capture
  on 2026-09-18 between 13:30 and 14:30 UTC. The `AM SETTLED` display line ships disabled for exactly
  this reason. Do not enable it in this task on a guess.

## 3. Decisions

Every choice the implementer would otherwise have to make. These are taken. Do not re-derive them.

**3.1 The ledger is keyed by `(expiration_date, root)` and the root comes off the quote symbol.**
P16 says the stored strike rows carry no root, so the key must be built where the symbol is still in
hand, which is the engine's pass 1 (P12). Do not try to recover it downstream.

**3.2 No calendar package is added.** The generator at `contract_calendar._get_us_holidays` keeps
producing dates; a new name-keyed map supplies the semantics. Adding `pandas_market_calendars`, which
both docstrings suggest (P11), pulls pandas into the runtime image for a table of about twelve rows a
year. The docstrings are advice from before the constraint existed, not a requirement.

**3.3 An unknown day is legal and makes clock facts `None`.** The map answers full closure, early
close with a time, or unknown. Unknown is a valid answer and must not be silently treated as an
ordinary trading day. This is the whole point of the B1 work: the current set cannot represent it.

**3.4 The front expiration is what gets ranked, and volume ratio is the headline.** Gamma ratio is
`None` past `front.settles_utc` and is marked provisional before it. Both legs converged on this
independently.

**3.5 The baseline is 20 sessions, clock-matched, one snapshot per session, minimum 12 eligible with
a positive median.** The actual count is always shown alongside the ratio. Below 12, the ratio is
`None` and the display says why.

**3.6 There is no fourth `brief_mode`.** The narrative layer is a flag on `mech`, inside the existing
override block. P22 is the reason and it is concrete: a fourth mode value that misses the
`config.py:362` cross-validator switches the mech candidate OFF exactly when the narrative is switched
ON, which silently inverts the operator's own mech ruling. A flag cannot do that.

**3.7 Suppression is a prompt clause and a digest absence, never a regex over generated prose.** If a
fact must not be narrated, it does not reach the model. Filtering prose after generation is
unreliable in both directions and cannot be tested honestly.

**3.8 Provenance comes off the artefact, not off the provider string.** P24 is why: in narrative mode
the provider is a real LLM, so a provider-string check would decline a mech-authored directive. Carry
the directive's own identity forward.

**3.9 The open-interest availability gate ships with a default of `oi_coverage >= 0.20` and a named
recalibration trigger.** ⚠️ **This value is NOT calibrated and the plan says so rather than implying
it is.** The design ranks far expiration blocks by OI share (3.4), and P17 to P21 show that rule can
have nothing to read for a whole session with the cause unknown. The gate's job is to make that state
explicit rather than to produce a confident zero. 0.20 is chosen to match the engine's own existing
`OI_COVERAGE_FALLBACK_THRESHOLD` (P14), so the codebase carries one number rather than two. **The
recalibration trigger is the close of the GC open-interest diagnosis**: when that lands, revisit this
constant with real distribution data, and record the outcome as a `Dnnn` row.

**3.10 On any rejection by the narrative validator, deliver today's mech output.** Never an error,
never a partial brief, never a retry loop. The mech directive is always available by construction, so
the fallback is free.

**3.11 The four narrative categories, and their uneven enforceability, ruled by the operator
2026-09-08.** Categories 1 and 2 are mechanical. Category 4 is mechanical only where the prose
declares a lean; it cannot catch vagueness like "positioning is building". **Category 3 is not
enforceable at all, ever, and the plan states that rather than implying a uniform guarantee.**

| # | category | rule | enforceable |
|---|---|---|---|
| 1 | Values | rendered by code, bound to their subject; the model never types a digit | yes, mechanically |
| 2 | State claims | must match the directive; checkable with no numeral present | yes, mechanically |
| 3 | Interpretation | free, and it is the product | no, and never will be |
| 4 | Contradiction of the directive | blocked, because the signal path stays mech | only where a lean is declared |

⚠️ **The correction that produced this table matters more than the table.** "Does not invent numbers
or facts" governs where INPUTS come from. It does not govern conclusions. A design that forbids
interpretation satisfies the prohibition perfectly and delivers none of the purpose, which is what I
nearly shipped. Movement words are analysis, not fact: "rally", "loading", "imminent", "pointing
toward bullishness" are all category 3 and all legal.

**3.12 The shadow record is one versioned nullable JSONB envelope on `staging_mech_directives`,
holding values and not references.** Rejections and provider failures are in the denominator. The
target is pre-declared: mid-price direction at 30 and 60 minutes from the first valid reference, ties
kept separate, neutral primaries as their own stratum. It is never applied and never shown.

**3.13 Scope boundary on step 1's test edit, and it is NOT evidence of a change detector.**
`pin-the-defect` reads an assert edit as evidence of coupling only once the change is shown to be
behaviour-preserving. Step 1 is a bug fix and is deliberately NOT behaviour-preserving, so the edit at
`test_gc_monthly_candidates.py:77-79` is the test correctly objecting to a behaviour change. That is
the second cause, and the implementer must not record it as a change-detector finding.

**3.14 Out of scope, with its own task:** the `MarketHoursSpec.is_open` closed-all-day defect. Do not
fix it here even though step 2 will pass near it.

## 4. Steps

### How to read this section

Eleven steps. Each one is **two commits**: the failing test alone, then the code that turns it green.
That order is binding for every behaviour change here, and the red commit is the evidence, so it goes
in on its own.

Each step gives you the anchor as **an identifier plus the exact text to find**, not a line number.
Line numbers in this repo drift unevenly and some of the ones in `AGENTS.md` are off by hundreds.
Search for the quoted text.

**Before you start, run both halves of the shell preflight**, because a silent no-op makes every gate
below report false-clean:

1. Side effect: write a file through Bash, then confirm it exists through PowerShell.
2. Stdout: run `wc -l` on a file you know exists. An empty answer is a FAILED probe even if the
   side-effect file landed. Both halves are needed; they test different things.

If either half fails, run everything through PowerShell instead.

**Standing gates, run at the end of every step:**

```
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

The `--no-cache` is not tidiness. Without it, ruff returns a cached verdict keyed on mtime and reports
clean on a tree that is not.

---

### Step 1 (G, B2). Correct `resolve_option_expiration` to the real OG termination rule

**Goal.** The function returns the actual gold option termination date instead of the third Friday of
the contract month.

**Why it is wrong.** P2 and P3. For OGV6 it returns 2026-10-16 where the true termination is
2026-09-24, a 22-day error. The correct rule already exists and is already tested.

**Files.**
- `src/booksmart/options/feeds/config.py`
- `tests/options/test_rithmic_feed.py`
- `tests/options/test_gc_monthly_candidates.py`

**Anchor.** In `options/feeds/config.py`, find `def resolve_option_expiration(` and the body line
`return get_third_friday(year, month)`.

**Red commit.** Add to `tests/options/test_rithmic_feed.py`:

```python
@pytest.mark.small
def test_resolve_option_expiration_uses_the_og_termination_rule_not_third_friday():
    """OGV6 terminates 2026-09-24, not the third Friday of October."""
    assert resolve_option_expiration(10, 6, as_of=date(2026, 8, 24)) == date(2026, 9, 24)
```

It fails with `date(2026, 10, 16) != date(2026, 9, 24)`. Commit this alone.

**Green commit.** Rewrite the body to delegate:

```python
def resolve_option_expiration(
    month: int,
    year_digit: int,
    as_of: date | None = None,
) -> date:
    """Resolve the monthly OG termination date from month + year digit.

    Delegates to the GC calendar's OG rule (4th-to-last business day of the
    prior month, walking back off a Friday or a pre-holiday). The third-Friday
    heuristic this used to apply is 22 days out for OGV6.
    """
    from ...core.contract_calendar import GCContractCalendar

    year = resolve_option_year(year_digit, as_of=as_of)
    month_code = GCContractCalendar.NUM_TO_MONTH_CODE[month]
    return GCContractCalendar().calculate_option_expiry(month_code, year)
```

✅ **`NUM_TO_MONTH_CODE` already exists. Use it and build nothing.** P32. It is defined at module
level in `core/contract_calendar.py` as `{v: k for k, v in MONTH_CODE_TO_NUM.items()}` and re-exported
as a `ClassVar` on `GCContractCalendar`, so both `GCContractCalendar.NUM_TO_MONTH_CODE[month]` and the
module-level name work. `contract_calendar.py` itself already uses it this way in three places. **Do
not write a second month-code table.**

⚠️ **The import is lazy, inside the function.** `options/feeds/config.py` is imported by
`products/base.py` through a lazy import specifically to keep `products` free of an `options`
top-level dependency. A module-level import here risks a cycle.

**Then fix the two assertions this breaks.** P6. In
`tests/options/test_gc_monthly_candidates.py`, `test_og_termination_is_not_the_futures_last_trade_date`:

- The assertion at `assert resolve_option_expiration(10, 6, as_of=date(2026, 8, 24)) == date(` now
  yields `2026-09-24`. Update the expected value.
- Its docstring says reusing `resolve_option_expiration` "would be wrong by 22 days for OGV6". That is
  no longer true. Rewrite that clause to say the two now agree by delegation, and keep the
  futures-versus-options contrast at `calculate_expiry("Z", 2026)` versus
  `calculate_option_expiry("Z", 2026)`, which is untouched and is the test's surviving point.

🔑 **Record in the commit body that this assert edit is NOT change-detector evidence**, per 3.13: the
change is deliberately not behaviour-preserving, so the test is correctly objecting to a behaviour
change. Do not file it as a `pin-the-defect` finding.

**Verify.**
```
PYTHONPATH=src python -m pytest tests/options -q
```
Passing looks like: the new test passes, `test_og_termination_is_not_the_futures_last_trade_date`
passes with its updated value, and no other test in `tests/options` changed state.

**Mutation.** Revert the delegation to `return get_third_friday(year, month)` and confirm the new
test is what fails. Restore.

**Anti-goals.** Do not touch `weekly_expiry_date`. Do not touch `calculate_option_expiry`. Do not
change any of the three callers at P9; they call the same signature and get a corrected answer for
free.

---

### Step 2 (F, B1). Holiday names and semantics

**Goal.** The system can say whether a given date is a full closure, an early close with a time, or
unknown, and can say which holiday it is.

**Why.** P10: the current set is bare dates. A calendar fact layer cannot distinguish "the market is
shut" from "the market closes at 13:00" from "I do not know about this day", and the third is the one
that must never be silently rendered as an ordinary trading day (3.3).

**Files.**
- new: `src/booksmart/core/market_holidays.py`
- `src/booksmart/core/contract_calendar.py` (generator gains names, nothing else changes)
- new: `tests/core/test_market_holidays.py`

**Design, taken (3.2, 3.3).** The generator supplies dates and names. A separate name-keyed map
supplies semantics. Three outcomes only:

```python
class HolidaySemantics(Enum):
    FULL_CLOSURE = "full_closure"
    EARLY_CLOSE = "early_close"
    UNKNOWN = "unknown"
```

`EARLY_CLOSE` carries a local close time; the other two carry `None`.

**Red commit.** `tests/core/test_market_holidays.py`, all `@pytest.mark.small`:

1. `test_named_full_closure_resolves` - Christmas Day 2026 resolves `FULL_CLOSURE`.
2. `test_named_early_close_carries_a_time` - the day after Thanksgiving 2026 resolves `EARLY_CLOSE`
   with a non-`None` local time.
3. `test_unnamed_date_is_unknown_not_ordinary` - a date the generator does not produce and the map
   does not name resolves `UNKNOWN`, and specifically **not** `FULL_CLOSURE` and not an ordinary
   trading day. This is the assertion that carries 3.3; write it explicitly rather than relying on
   the first two.
4. `test_coverage_validation_reports_the_horizon_end` - the validator returns the last date it can
   answer for.

**Green commit.** Build the module. Requirements:

- `_get_us_holidays` gains names. Change its return to `dict[date, str]` and update its two callers:
  `_is_business_day` at `contract_calendar.py` (find `holidays = self._get_us_holidays(d.year)` and
  `return d not in holidays`, which still works against a dict) and any other. Grep
  `_get_us_holidays` before editing to find every one.
- The semantics map is keyed by the NAME, not the date, so it survives the date moving year to year.
- A coverage validator that, given a date range, returns whether every date in it can be answered and
  what the horizon end is.
- **Warn 60 days before the horizon end.** Use `structlog` with a stable event key, for example
  `logger.warning("calendar.horizon_near", days_remaining=...)`. Not an f-string.

⚠️ **Never certify an unverified exception as ordinary.** If the map has no entry for a name the
generator produced, that is `UNKNOWN`, not a trading day.

⚠️ **No test may fail on a calendar day.** Every test above pins an explicit date. Do not write a test
whose result depends on `date.today()`, and do not write one that starts failing when the horizon is
crossed. The horizon warning is a log line, not a test failure.

**Verify.**
```
PYTHONPATH=src python -m pytest tests/core -q
```

**Mutation.** Make the unknown branch return `FULL_CLOSURE`. Test 3 must fail. Restore.

**Anti-goals.** No new dependency (3.2). Do not touch `MarketHoursSpec.is_open` (3.14). Do not change
what dates the generator produces; this step adds names to the same set.

---

### Step 3 (A). The per-expiration ledger, as a pure function

**Goal.** One pure function that takes the quote records the engine already builds and returns the
per-expiration ledger. No persistence, no engine wiring. Just the computation and its tests.

**Why a separate step.** It is the only part of A with real logic in it, and it is fully testable with
no database, no engine and no chain. Getting it right alone is much cheaper than getting it right
inside three other changes.

**Files.**
- new: `src/booksmart/options/expiration_ledger.py`
- new: `tests/options/test_expiration_ledger.py`

**The input.** A sequence of records shaped like the engine's pass 1 (P12): each carries an
expiration, a root, a call/put flag, a strike, gamma, open interest and volume. Define a small frozen
input dataclass in the new module; do not import the engine's internals.

**The output.** A frozen dataclass carrying, per `(expiration_date, root)` block (3.1):

- the expiration date and the root
- total volume in the block
- total open interest in the block
- the block's share of total volume across all blocks
- the block's share of total open interest across all blocks
- a `unit` label, versioned (3.4's convention: no proxy dollars, no cross-product comparison)

plus, at the top level, which block is the FRONT expiration, and the ledger's schema version.

**Decisions already taken, do not re-derive.**
- Ranking is over the front expiration (3.4).
- Volume ratio is the headline; gamma ratio is `None` past `front.settles_utc` and provisional before
  it (3.4).
- Never compute or expose the 0DTE open-interest share (1.3). It is structurally stale. This is not a
  performance choice, it is a correctness one.
- Null handling: a block with zero total volume has a volume share of `None`, not `0.0`. Zero and
  unknown are different answers and the display in step 8 renders them differently.

**Red commit.** `tests/options/test_expiration_ledger.py`, all `@pytest.mark.small`:

1. `test_blocks_are_keyed_by_expiration_and_root` - two records with the same expiration and different
   roots produce two blocks.
2. `test_front_expiration_is_the_earliest_block` - given three expirations, the front is the earliest.
3. `test_volume_share_sums_to_one_across_blocks` - shares are a partition.
4. `test_zero_volume_block_has_none_share_not_zero` - the null-handling rule above. Assert
   `block.volume_share is None`.
5. `test_zero_dte_open_interest_is_never_exposed` - build a 0DTE block with positive OI and assert the
   returned structure exposes no 0DTE OI share field at all.
6. `test_empty_input_returns_an_empty_ledger_not_an_error` - no quotes is a legal state, not a crash.

**Verify.**
```
PYTHONPATH=src python -m pytest tests/options/test_expiration_ledger.py -q
```

**Mutation.** Four, applied one at a time, each reverted:
- Make the front expiration the LATEST block. Test 2 fails.
- Make the zero-volume share `0.0`. Test 4 fails.
- Key blocks by expiration only, dropping the root. Test 1 fails.
- Expose the 0DTE OI share. Test 5 fails.

🔑 **Mutate at the seam the caller observes, which is the returned ledger, not at the line a test
names.** Aiming a mutant at the line the test points to lets the test choose its own mutant, which is
circular.

**Anti-goals.** No database. No engine import. No I/O. This module must be importable with nothing
running.

---

### Step 4 (A). Migration 0046 and the snapshot column

**Goal.** `options_snapshots` gains one nullable JSONB column holding the versioned ledger.

**Why one column.** Both council legs converged on it independently, and it is in the inherited spine.
Five typed columns were rejected (0.2).

**Files.**
- new: `alembic/versions/0046_options_expiration_ledger.py`
- `src/booksmart/core/booksmart_data_models.py`
- `src/booksmart/options/repository.py`
- `tests/options/test_options_repository.py` or the nearest existing repository test file

**The migration.** P1: `revision = "0046"`, `down_revision = "0045"`. One column,
`expiration_ledger`, `JSONB`, `nullable=True`, on `booksmart_data.options_snapshots`. The downgrade
drops it. Nothing else.

⚠️ **Nullable is not optional.** Every row written before this migration has no ledger, so nothing
downstream may require the column to be present. This is the same constraint `inputs_json` carries
from migration 0044 (P25), and it is recorded there in a comment for the same reason.

**The model.** In `core/booksmart_data_models.py`, find `class OptionsSnapshotModel` and the line
`spot_source = Column(Text, nullable=True)`. Add after it:

```python
    expiration_ledger = Column(JSONB, nullable=True)
```

One line and a short comment naming the schema version and this plan. Per the comment rule, the
record goes to the record: cite the identifier, do not transcribe the derivation.

**The repository.** In `options/repository.py`, find `oi_coverage=snapshot_data.get("oi_coverage"),`
in the insert. Add `expiration_ledger=snapshot_data.get("expiration_ledger") or None,` beside it. Note
the existing `or None` idiom on `bucket_metrics` two lines down and match it: an empty dict must
persist as NULL, not as `{}`.

**Red commit.** One test: write a snapshot carrying a ledger, read it back, assert the ledger
round-trips. A second: write a snapshot with no ledger and assert the column reads back `None` rather
than raising. Mark both `@pytest.mark.medium` if they need a database; check how the neighbouring
repository tests are marked and match them.

**Verify.**
```
alembic upgrade head
alembic downgrade 0045
alembic upgrade head
PYTHONPATH=src python -m pytest tests/options -q
```
Passing looks like: `alembic current` reports `0046`, and the round-trip runs both ways with no error.

**Anti-goals.** Do not backfill. Do not add an index. Do not touch any other column.

---

### Step 5 (A). Wire the ledger into the engine snapshot

**Goal.** The engine computes the ledger from the records it already has and puts it in the snapshot
dict.

**Files.**
- `src/booksmart/options/engine.py`
- `tests/options/test_options_engine.py` or the nearest existing engine test

**Anchor.** In `options/engine.py`, find the pass 1 comment
`# ── Pass 1: classify quotes, accumulate availability (oi_coverage's basis)` and the loop that ends
`records.append((q, gamma, dte, oi, volume))`. That tuple is your ledger input; it already carries
everything step 3's function needs except the root, which comes off `q`'s symbol.

Then find the result dict and the line `"oi_coverage": oi_coverage,`. Add `"expiration_ledger":` to
that dict.

**The change.** Call step 3's function once, after pass 1 and before the result dict is built. Do not
put the ledger computation inside the pass 1 loop; it is an aggregation over the finished records.

⚠️ **Do not alter the existing weight rule, `oi_coverage`, `gex_basis`, or the safety valve.** P13 and
P14 describe machinery that three other surfaces read. The ledger is a new reader of the same records
and changes none of them. If a test outside `test_expiration_ledger.py` changes state in this step,
stop: you have moved something you were not asked to move.

**Red commit.** One test asserting the engine's returned snapshot dict carries `expiration_ledger`
with the expected front expiration for a small hand-built chain.

**Verify.**
```
PYTHONPATH=src python -m pytest tests/options -q
```
Passing looks like: the new test passes and **the pass/fail counts for every other test in
`tests/options` are unchanged from before this step**. Record both counts in the commit body.

**Mutation.** Move the ledger call inside the pass 1 loop so it sees partial records. The new test
must fail. Restore.

---

### Step 6 (H). The open-interest availability gate

**Goal.** When open-interest coverage is too low to rank by, the ledger says so instead of returning a
confident zero.

**Why this exists, and why it is not optional.** P17 to P21. Today GC served `oi_coverage` of 0.000
for a full session across 16 snapshots while ES was fine, the cause is unresolved, and the design in
3.4 ranks far blocks by OI share. That rule has nothing to read whenever coverage is zero. **The gate
is required under either resolution of that defect**: if it is a bug it will recur, and if it is
expected behaviour for some chain state then the ranking needs to degrade honestly.

**Files.**
- `src/booksmart/options/expiration_ledger.py`
- `tests/options/test_expiration_ledger.py`

**The rule (3.9).** When the ledger's overall open-interest coverage is below the threshold, every
open-interest share is `None` and the ledger carries a reason string naming the coverage it saw.
Volume shares are unaffected, because volume was never the thing missing.

**The threshold.** `0.20`, taken from the engine's existing `OI_COVERAGE_FALLBACK_THRESHOLD` so the
codebase carries one number (3.9). Reference that constant rather than typing `0.20`. If it is not
importable without dragging the engine in, define it in the ledger module with a one-line comment
citing this plan and the engine constant it mirrors.

⚠️ **This value is not calibrated.** Say so in the code comment, in one line, and name the
recalibration trigger: the close of the GC open-interest diagnosis.

**Red commit.** Three tests, `@pytest.mark.small`:

1. `test_low_oi_coverage_nulls_the_oi_shares` - a ledger built from records where OI coverage is below
   threshold has `oi_share is None` on every block.
2. `test_low_oi_coverage_leaves_volume_shares_intact` - the same ledger still has real volume shares.
   This is the assertion that stops an over-broad fix.
3. `test_low_oi_coverage_records_the_reason` - the ledger carries a reason naming the observed
   coverage, so a reader can tell "no open interest" from "no data at all".

**Verify.**
```
PYTHONPATH=src python -m pytest tests/options/test_expiration_ledger.py -q
```

**Mutation.** Two: null the volume shares as well (test 2 fails), and drop the reason string (test 3
fails). Restore each.

🔑 **Re-run step 3's four mutants after this step.** A guard added in front of existing logic can
revive a mutant that was previously killed, because the new gate may now short-circuit the path the
old test exercised. Re-run the whole set, not just the new ones.

---

### Step 7 (B). `CalendarFacts`, frozen and bound

**Goal.** A pure frozen dataclass of calendar facts, built from step 2's holiday module and step 3's
ledger, bound into `SynthInputs`.

**Files.**
- `src/booksmart/ai/mech_directive.py` (the dataclass)
- `src/booksmart/ai/mech_inputs.py` (the binding)
- `tests/ai/test_mech_inputs.py` or the nearest existing file

**Anchor.** In `mech_directive.py`, find `class SynthInputs:` and the field
`calendar_next: CalendarNext | None = None`. The new field goes beside it, same style, defaulting to
`None`.

In `mech_inputs.py`, find the comment
`# ── ctx: calendar (NEAREST event by minutes_until, not feed order) ──` and the `return SynthInputs(`
that follows. Build the facts before that return and pass them in.

**Design, taken.**
- Frozen dataclass, pure, no I/O in its construction.
- **`None` means unknown, and it carries a reason.** Do not use `None` to mean zero and do not use a
  sentinel date.
- **There is no generic `rth_close`.** Cash close and index-options close are different facts and get
  different fields. Both legs rejected collapsing them, and `cboe_feed.py`'s 16:15 is a third fact
  again. This is the single most likely thing to get wrong in this step.
- Fields: the front expiration date and its root, DTE to it, whether today is a full closure, an early
  close with its time, or unknown (step 2's three outcomes), and the cash-session close. Nothing else.

**Red commit.** Four tests, `@pytest.mark.small`:

1. `test_calendar_facts_are_bound_into_synth_inputs` - `build_synth_inputs` returns a `SynthInputs`
   whose calendar facts are populated for an ordinary day.
2. `test_unknown_holiday_makes_clock_facts_none` - on an unknown day the clock facts are `None` and
   the reason is present (3.3).
3. `test_cash_close_and_options_close_are_separate_fields` - assert both exist and that setting one
   does not set the other.
4. `test_missing_ledger_degrades_to_none_not_an_error` - P25's constraint applied here: a context with
   no ledger yields `None` facts, never a raise.

**Verify.**
```
PYTHONPATH=src python -m pytest tests/ai -q
```

**Mutation.** Collapse the two close fields into one. Test 3 fails. Restore.

**Anti-goals.** `SynthInputs` is frozen; keep it frozen. Do not give the dataclass a method that
reads the clock. Do not touch the existing `calendar_next` selection logic (P27); it is correct and
this is a different fact.

---

### Step 8 (C). The three display fact lines

**Goal.** The digest carries three new fact lines, rendered by code from step 7's facts.

**The three lines.** `EXPIRY`, `BLOCK`, `GC FRIDAY`. A fourth, `AM SETTLED`, is **written but shipped
disabled** pending the 2026-09-18 capture (2.1). Ship the code path behind a flag defaulting to off,
and a test that asserts it is off.

**Files.**
- `src/booksmart/ai/mech_directive.py` (digest rendering)
- the nearest existing digest test

**Design, taken.**
- **Zero directive mutation.** These lines are added to the digest text. They do not change `regime`,
  `bias`, `conviction`, `primary_p`, `dimensions_aligned`, `invalidation` or `squeeze_watch`. This is
  the anti-goal that matters most in the whole plan.
- **Suppression is an absence, never a regex** (3.7). A fact that should not be shown is not rendered.
  Do not render it and then strip it.
- A `None` fact renders as an explicit unknown marker, not as a blank and not as a zero.

⚠️ **`GC FRIDAY` is a trap and P29 is why.** A GC monthly termination is NOT reliably a Friday: the two
in view are a Thursday (2026-09-24) and a Tuesday (2026-10-27). The line's name is about the
convention it reports on, not a weekday test. **Never infer that a date is a monthly termination from
its weekday.** Derive it from step 1's corrected `calculate_option_expiry`, or from the listing size
(P28: 160 strikes against 32), and never from `weekday() == 4`.

**Red commit.** Five tests, `@pytest.mark.small`:

1. `test_digest_carries_the_three_fact_lines`.
2. `test_am_settled_line_is_disabled_by_default` - assert the line is absent with default config.
3. `test_none_fact_renders_an_explicit_unknown` - not blank, not zero.
4. `test_fact_lines_do_not_change_the_directive_block` - build a directive with the facts and without,
   and assert the seven directive fields are identical. **This is the anti-goal test and it is the
   most important assertion in this step.**
5. `test_monthly_termination_is_not_inferred_from_weekday` - feed a Thursday termination and assert it
   is still identified as a monthly.

**Verify.**
```
PYTHONPATH=src python -m pytest tests/ai -q
```

**Mutation.** Make a fact line write into `invalidation`. Test 4 fails. Restore. Then make the monthly
check `weekday() == 4`. Test 5 fails. Restore.

---

### Step 9 (D). The narrative branch

**Goal.** A flag on `mech` mode that routes brief text through an LLM which narrates the mech facts,
inside the existing override block.

**Files.**
- `src/booksmart/config.py`
- `src/booksmart/ai/orchestrator.py`
- the nearest existing orchestrator test

**Anchor.** In `orchestrator.py`, find `if mech_override is not None:` and the early return that
follows it, the block that sets `provider="mech"` and `model="mech-directive-v1"` (P23). The narrative
branch goes **inside** that `if`, **before** the early return.

**The config.** A new boolean, defaulting to `False`, on the existing settings object.

⛔ **DO NOT add a fourth `brief_mode` value.** P22 and 3.6. In `config.py`, find
`if self.brief_mode not in {"mech", "mech_shadow"}:` at the `AI_MECH_CANDIDATE_ENABLED` cross-validator.
A fourth mode that misses this line switches the mech candidate OFF exactly when the narrative is
switched ON. A flag on `mech` cannot do that, which is the entire reason for this decision.

**Provenance (3.8).** The result must keep the mech artefact's identity. Do not derive provenance from
the text provider, because in this branch the provider is a real LLM (P24) and a provider-string check
would decline a mech-authored directive. Carry the directive forward explicitly.

**The fallback (3.10).** On any failure, any rejection, any provider error: return the existing mech
result unchanged. Never raise, never retry in a loop, never return a partial brief. The mech output is
always available by construction, so this costs nothing.

**Red commit.** Five tests, `@pytest.mark.small`, using a fake provider:

1. `test_narrative_flag_off_returns_the_mech_result_unchanged` - byte-identical to today's output.
   This is success criterion 5 and it is the regression guard for the whole task.
2. `test_narrative_flag_on_routes_through_the_provider`.
3. `test_provider_failure_falls_back_to_mech_output` - the provider raises; the mech brief is returned.
4. `test_narrative_result_keeps_mech_provenance` - provenance is off the artefact, not the provider.
5. `test_no_fourth_brief_mode_value_exists` - assert the allowed set is exactly
   `{"mech", "mech_shadow", "shadow", "llm"}` as it is at `df7beb31`. Read the current set from
   `config.py`'s `brief_mode` validator and pin it; do not type a set from memory.

⚠️ **Do not mock the LLM client type you do not own.** Use a fake that satisfies the same interface,
and if a fake already exists in `tests/fakes/`, use that one rather than writing a second.

**Verify.**
```
PYTHONPATH=src python -m pytest tests/ai -q
PYTHONPATH=src python -m pytest tests -q
```

**Mutation.** Make the fallback re-raise instead of returning the mech result. Test 3 fails. Restore.

---

### Step 10 (D). The four-category validator

**Goal.** Enforce categories 1, 2 and 4 from 3.11, and do not pretend to enforce 3.

**Files.**
- new: `src/booksmart/ai/narrative_validator.py`
- new: `tests/ai/test_narrative_validator.py`

**What each category needs.**

| # | category | mechanism |
|---|---|---|
| 1 | Values | the model never types a digit. Values are rendered by code and substituted into the prose by the code, bound to their subject. Reject prose containing a numeral the code did not place. |
| 2 | State claims | extract the claimed state and compare it to the directive. Checkable with no numeral present. |
| 3 | Interpretation | nothing. It is free and it is the product. |
| 4 | Contradiction | reject prose that declares a lean opposite to the directive's bias. |

⚠️ **State the uneven enforceability in the module docstring, in two lines**, per 3.11. Category 4 is
mechanical only where a lean is declared; it cannot catch "positioning is building". **Category 3 is
not enforceable at all, ever.** A reader who assumes uniform enforcement will trust this validator for
something it does not do.

⚠️ **A numeric allowlist over free prose was REJECTED as the value mechanism** (0.2), because it passes
"Delay is 20 minutes". Bind values to their subject; do not scan for numbers you recognise.

⚠️ **No regex over prose as a suppression mechanism** (3.7). The validator REJECTS or ACCEPTS. It never
edits, strips or rewrites generated prose.

**Red commit.** Seven tests, `@pytest.mark.small`:

1. `test_model_typed_numeral_is_rejected`.
2. `test_code_rendered_value_is_accepted`.
3. `test_value_bound_to_the_wrong_subject_is_rejected` - the allowlist failure this exists to prevent:
   a correct number attached to the wrong thing.
4. `test_state_claim_matching_the_directive_is_accepted`.
5. `test_state_claim_contradicting_the_directive_is_rejected`.
6. `test_interpretation_is_accepted` - feed "flow is loading and a move looks imminent" with no
   numerals and assert it passes. **This test carries 3.11's correction and is the reason the layer
   is worth building.** Movement and analysis words are legal.
7. `test_vague_lean_is_accepted_and_the_docstring_says_so` - "positioning is building" passes. Assert
   the documented limit rather than pretending to catch it.

**Verify.**
```
PYTHONPATH=src python -m pytest tests/ai/test_narrative_validator.py -q
```

**Mutation.** Four: accept a model-typed numeral (1 fails); accept a contradicting state claim (5
fails); reject interpretation (6 fails); accept a value bound to the wrong subject (3 fails). Restore
each.

🔑 **Test 6 is a positive-control arm and mutation will never touch it.** Mutants exercise the
rejecting paths. If the validator became reject-everything, tests 1, 3 and 5 would all still pass. Test
6 is the only thing standing between this module and a validator that blocks the product. Do not
delete it as redundant.

---

### Step 11 (E). The shadow record envelope

**Goal.** One versioned nullable JSONB envelope on `staging_mech_directives`, recording what the
narrative layer did, so it can be evaluated later. Never applied, never shown.

**Files.**
- new: `alembic/versions/0047_narrative_shadow_envelope.py`
- `src/booksmart/core/booksmart_data_models.py`
- `src/booksmart/signals/repository.py` or wherever the staging row is written
- the nearest existing staging test

**The migration.** `revision = "0047"`, `down_revision = "0046"`. One column, JSONB, nullable.

**Anchor.** In `core/booksmart_data_models.py`, find `class StagingMechDirectiveModel` and the field
`inputs_json = Column(Text, nullable=True)` with its comment about migration 0044. Add the new column
after it, and match that comment's shape: name the migration and say that nothing may require it,
because every earlier row is NULL (P25).

**Design, taken (3.12).**
- Values, not references. A row must be readable in five months without joining anything that may have
  moved.
- **Rejections and provider failures are in the denominator.** A shadow record that only counts
  successes measures nothing. This is the single most common way this kind of record goes wrong.
- The target is pre-declared, in the envelope, at write time: mid-price direction at 30 and 60 minutes
  from the first valid reference; ties kept as their own outcome; neutral primaries as their own
  stratum.
- Confidence-only shadow, never applied. Nothing reads this to make a decision.

**Red commit.** Four tests:

1. `test_envelope_round_trips`.
2. `test_rejection_is_recorded_with_its_reason` - a rejected narrative still writes a row.
3. `test_provider_failure_is_recorded` - a provider error still writes a row.
4. `test_envelope_carries_its_schema_version`.

Tests 2 and 3 are the denominator rule. Write them even though they look like duplicates of each
other; they cover different branches.

**Verify.**
```
alembic upgrade head
alembic downgrade 0046
alembic upgrade head
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

**Mutation.** Skip the write on rejection. Test 2 fails. Restore.

**Anti-goals.** Nothing reads this column to change behaviour. No dashboard, no display, no gate. If a
later task wants to act on it, that is a separate decision with its own row.

---

### 4.1 After step 11: close the task

1. Run both standing gates and paste the output.
2. Check every line of 1.2 and say which command proved each.
3. Allocate a `Dnnn` row in `docs/work-inventory.md` for the task, and a second for 3.9's
   uncalibrated threshold with its recalibration trigger. Grep that file for the highest existing
   `**Dnnn**`, take the next, and commit the append path-scoped immediately.
4. Write ledger entry 8.54 in `docs/market-dynamics-ledger.md` on gold's mid-week expiration structure.
   The verified claim is P28 and P29. ⚠️ **The remembered figure that GC monthlies run "5 to 7 times"
   its largest weekly does NOT survive measurement** and must not be written: 160 against 32 is
   near-week versus far-week listing depth, not monthly versus weekly.
5. Update this file's STATUS block to complete, with each step's sha.

## 5. Risks and escalation

### 5.1 Risks, ranked by what they cost

| # | risk | why it is plausible here | mitigation in the plan |
|---|---|---|---|
| R1 | The directive moves | eight deliverables all touch the brief path, and a display change writing into a directive field would be invisible in normal output | step 8 test 4 compares all seven directive fields; success criterion 5 is a byte-identical brief with the flag off |
| R2 | A fourth `brief_mode` gets added anyway | it is the obvious design and it reads as cleaner than a flag | 3.6, P22, step 9's explicit prohibition and test 5 |
| R3 | The OI gate is calibrated on a broken chain | P17 to P21: the cause is unknown and today's data is anomalous | 3.9 ships a stated default tied to an existing constant, names the recalibration trigger, and does not pretend the value is measured |
| R4 | The GC Friday assumption returns | "third Friday" is the industry default and the line is literally called `GC FRIDAY` | P29, step 8's warning and test 5 |
| R5 | The narrative layer blocks interpretation | it is exactly what I nearly shipped, and every mutation pass would have passed | step 10 test 6, and the note that mutation never exercises the accepting path |
| R6 | Ruff reports false-clean | the pass is empty output, so there is nothing to notice | `--no-cache` in every gate line in this plan |
| R7 | A Bash no-op makes a gate report false-clean | three recorded modes, one of which lost stdout while the command ran | the two-half preflight at the top of section 4 |
| R8 | Step 1's test edit is filed as a change-detector finding | the doctrine says an assert edit is evidence, and this one is not | 3.13, stated again in step 1 |

### 5.2 Escalate to the operator, do not decide alone

- Any STOP condition fires: a test failing before your changes, deleting substantial logic that is not
  yours, touching `BaseFeed` or `BaseOptionsFeed`, a Python Rithmic path, or writing `.env`.
- The GC open-interest defect turns out to be in scope, meaning a fix here would change what the
  ledger reads. It is a separate diagnosis with its own Phase 1 probe.
- Any change whose product is **text a human reads** beyond the mechanical fact lines: the narrative
  prompt's wording, the fact-line phrasing, or manual prose. Coding decisions are yours; wording is
  the operator's.
- The three `skills/` prompt lines awaiting a ruling stay untouched: `skills/es/market_macro.md`,
  `skills/es/trader_expert.md`, `skills/es/options_flow.md`. ⚠️ `skills/` is a live bind mount, so an
  edit there is inside the running containers the moment it returns.

### 5.3 Deploy note

Nothing in this plan is a deploy. All eight deliverables are Python under `src/`, tests, and two
migrations, so they ship on an image rebuild and a migration run, not on a file save. **No step here
edits `config/`, `skills/`, `frontend/dist`, `scripts/docker_autoheal.ps1`, `deploy/Caddyfile` or
`.env.prod`**, which are the six paths that go live without a rebuild. If a step seems to need one of
them, stop: that is a scope change, not an implementation detail.

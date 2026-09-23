# Research leg briefs, for re-dispatch after an interruption

Dispatched 2026-09-23 from HEAD `028df6e5`, each as a `general-purpose` agent on Opus, in the
background. The logging clause at the end of each brief was sent to the running legs as a message
after dispatch (operator instruction, 2026-09-23), and is folded in here so a re-dispatch carries it
from the first step.

## How to resume a leg

1. `Get-ChildItem tasks/tower-autodesk-2026-09-23 -Recurse` shows what each leg left.
2. A report whose STATUS reads complete is done. Do not re-run it.
3. For a report that is missing or still in progress, dispatch a FRESH agent (do not resume the dead
   one; a resume replays its whole context) with the brief below, plus this line: "Your report file
   may already exist. If it does, read its STATUS, keep what is under DONE, and continue from NEXT."
4. Leg forks write under `tasks/tower-autodesk-2026-09-23/forks/`. Their parent's report cites them
   in STATUS; a fork file with no parent report is still input, so read it before re-dispatching.

## Shared rules (every brief opens with these)

You are a research leg for a DESIGN task in the BookSmart repo at
C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal (Windows, gold/ES/NQ futures
trading-intelligence platform). Key rules: use Read/Grep/Glob to read and search files (never
cat/head/sed through a shell); run git (and docker or scripts where the brief allows) through the
PowerShell tool (the Bash tool can silently no-op); NEVER open, read or grep any `.env*` file; do
not edit any file except your own report; do not commit. A zero from a grep is not evidence of
absence: search under the names the code uses. Cite every claim as `file:line` or a command you
ran, and label it measured / mechanism / observed. Large files: `Read` is limited by tokens per
call, so use offset/limit (~10-15 rows per call on `docs/work-inventory.md`).

**Logging clause (every brief ends with this).** Log your progress on disk as you go. Create your
report file first, with a STATUS block at the top: STATUS (in progress), LAST UPDATED (a UTC stamp
pasted from `(Get-Date).ToUniversalTime().ToString('o')`, never typed; the host clock is UTC+2),
DONE, NEXT (written so a fresh agent could continue from it), OPEN. Write each section into the file
as soon as it is finished and update STATUS after each. If you dispatch a sub-agent or fork, record
in STATUS what it was asked, where it writes, and how to check what it left, and tell it to log the
same way into `tasks/tower-autodesk-2026-09-23/forks/<your report stem>-<topic>.md`. Mark STATUS
complete when the report is finished.

## Shared context (every brief carries the part it needs)

The operator is redesigning Tower, a planned separate web app, not built yet. It gets two main
sections: a discretionary desk (the current design's Case, Specs and Perf tabs, plus a new AI chat
tab) and a new automated desk with its own tabs. Monitor becomes the last tab (a lean). The
automated desk separates signals by their MECHANICS and measures each type's performance. Proposed
shape of an automated trade, open to pushback: 1. CONTEXT (bias), 2. POSITIONING (bull case against
bear case over a lookback up to now), 3. TRIGGER (a named setup). Trigger ideas: value area fade;
breakout/breakdown; loading/aggressive orders; large trades as trend-continuation trigger and as
reversal trigger on a weakening trend; UOA; "rewarded" 10m/15m delta (definition to be reviewed);
absorption, sweeps, reactions. No single source is the truth; a trade is usually a mix of features.
The signal work can go onto the current pipeline before Tower exists. Record:
`tasks/operator-rulings.md`, entry "2026-09-23, Tower gets two desks".

## Leg 1: `tower-state-and-impacts.md`

PART 1, Tower as designed today. Read `tasks/tower-design-2026-09-11.md` in full,
`tasks/tower-inputs.md`, `tasks/tower-plan-codex-brief-2026-09-11.md`, the rulings and P1-P10
performance definitions in `tasks/intel-app-design-2026-09-01.md` (sections 3 and 3.1), and the
structure of `docs/tower-mockup.html` (tabs, pages, panels, charts, and what data each panel reads;
do not transcribe CSS). Grep `tasks/operator-rulings.md` for "Tower" and read the entries that rule
on it. Also check what `docs/booksmart terminal textbook/` is and whether its tower files are the
same Tower or something else. Report: the tab/page map with each tab's purpose and data sources,
the status of the plan (written? reviewed? frozen?), the open questions (TO-numbers) and who owns
each, and which tables/endpoints Tower reads.

PART 2, planned or in-flight work that will change what Tower shows. List the task files under
`tasks/` modified since 2026-09-11 (PowerShell:
`Get-ChildItem tasks -File | Where-Object LastWriteTime -gt '2026-09-11'`), plus
`docs/work-inventory.md` open DE-rows and its EXECUTION ORDER section. For each piece of work that
touches signals, specialists, states, outcomes, briefs, levels, or any table Tower reads, give:
plan file, status (planned / in progress / shipped / held), what it changes, and which Tower tab,
panel or definition it affects (for example a seventh specialist `candles` has no card; P1-P10 may
be affected by geometry changes; edge-screen states; panel unblind; VP upgrade; narrative brief).
Say explicitly when something will make a current Tower design element WRONG or OBSOLETE, not just
different.

Return a summary of at most 400 words: the tab map in one table, and the top impacts ranked by how
much they change the Tower design.

## Leg 2: `signals-and-edge.md`

Read-only scripts allowed; no database writes.

PART 1, the pipeline as built. How a signal is born today, end to end, with file anchors: which
dimensions/specialists run (mech provider; `AI_SPECIALIST_ENABLED` is false), what states each
emits, how the fusion/panel decides a side, what the trigger is, how geometry/construction (entry,
stop, targets, construction menu) is chosen, what gates apply, and where outcomes are recorded
(`signal_events`, target_index, etc.). A map, not a code walkthrough.

PART 2, what is already measured about edge. Read in this order: `tasks/signal-diagnosis-2026-09-20.md`,
`docs/signal-review/2026-09-20/diagnosis.md` and `past-week-diagnosis.md`,
`tasks/edge-screen-2026-09-22.md`, `tasks/dimension-edge-results.md`,
`tasks/edge-screen-round-two-2026-09-23.md`, `tasks/state-expectancy-results.md`,
`tasks/edge-confirmation-2026-09-23.md`, `tasks/panel-unblind-2026-09-22.md`,
`tasks/divergence-gate-2026-09-22.md`, `tasks/ba-vote-off-2026-09-22.md`,
`tasks/plan-geometry-2026-09-22.md` (STATUS and conclusions only), and the rulings in
`tasks/operator-rulings.md` from line 7336 onward. Report what has been tested, the result, the
sample size, what could NOT be detected at current n, what is still pending, and the measurement
infrastructure that exists (scripts such as `score_state_expectancy.py`, the weekly review, their
inputs and outputs).

PART 3, map the proposed structure onto what exists. For CONTEXT, POSITIONING and each TRIGGER
idea: which existing dimension, state, detector, table or script already produces it (or the
nearest thing), whether it is live / degraded / planned, whether any edge measurement touched it
and with what result, and what is missing. Find the CURRENT code definition of "rewarded" delta
(grep REWARDED / UNREWARDED, cumulative_delta) and state it exactly, with window lengths and
thresholds, and whether 10m/15m windows exist. Note where an idea conflicts with a measured result
and where it is genuinely untested. State whether the current architecture (dimensions vote a side,
then fusion) can host a setup-based design (context filter + positioning + named trigger, each
setup measured separately) or needs a new layer, and name the seam where it would attach.

Return a summary of at most 500 words: the pipeline in five lines, the edge verdict with numbers,
and the mapping table (idea -> existing source -> status -> measured result).

## Leg 3: `feature-inventory.md`

The operator wants one place that describes EVERY feature the platform computes, including features
still being implemented and planned, and asked whether that should be three references (indicator,
specialist, data) or one. This leg covers computed features; leg 4 covers data and existing docs.

Cover at least: everything under `src/booksmart/indicators/` (absorption, concentration, delta,
large_trades, liquidity incl. refill/historical_levels/heatmap, svi, volume_profile), every
specialist (the registry; six shared prompt files in `skills/specialists/` plus the planned seventh
`candles`), the mech panel/fusion dimensions and every STATE each emits, options analytics (greeks,
GEX/hedging pressure, UOA detection), key levels, sessions, calendar/news (`news_items`,
EconomicCalendar), pattern episodes, absorption events, sweeps, and anything else signal-relevant.
For the operator's words "our demand and supply approach" and "strengthening and fading states",
find what they refer to and say so exactly.

For planned or in-progress features, scan `tasks/` plans modified since 2026-09-01 (notably
`vp-specialist-upgrade-2026-09-21.md`, `vp-concept-register-2026-09-21.md`,
`vp-upgrade-implementation-2026-09-22.md`, `candlestick-specialist-plan.md`,
`panel-unblind-2026-09-22.md`, `divergence-gate-2026-09-22.md`, `ba-vote-off-2026-09-22.md`,
`plan-geometry-2026-09-22.md`; STATUS and CONTRACT/design sections only) and
`docs/work-inventory.md` open rows.

One row per feature: name | what it measures | outputs/states | module anchor | GC/ES/NQ coverage |
status with evidence | where consumed (panel vote, brief, specialist prompt, Telegram, frontend,
nothing) | any measured edge result. Group by: order flow, liquidity/book, volume/value, options,
levels/structure, time/calendar, pattern/candles, composite states/specialists. Then: features
consumed by nothing; degraded features; names that mean different things in different places.

Return a summary of at most 400 words.

## Leg 4: `data-and-references.md`

Read-only database queries only, and never run `docker compose config`. Query route, from
PowerShell: `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart
-d booksmart -c "<sql>"` (the command names the env file; do not open it).

PART 1, the data inventory. Every stored table carrying market, signal, specialist, outcome,
brief, options, level or calendar data, across the schemas `public`, `booksmart_data` and
`research` (ask the catalog). Per table: schema.name | what a row is | key columns | row count and
time range | writer (module) | caveats. Confirm and include: `minute_bars.source` means which writer
ran; `public.trades` has permanent RTH holes and `backfill_vp` writes synthetic rows;
`news_items.event_time` is late by the ET offset; a dotted `system_metrics.metric_name` is two
columns; `sample_count` changed meaning in `liquidity_dynamics`; contracts roll inside one product's
history. Also list raw feeds and the depth of history.

PART 2, existing reference docs: `docs/documentation/` (dm-*, ug-*), the trader and risk manuals
and their claims registers, `docs/market-dynamics-ledger.md`, `tasks/vp-concept-register-2026-09-21.md`,
any glossary, `*reference*` or `*catalog*` file. Per doc: path | coverage | last real change date
(`git log -1 --format=%cI -- <path>` when tracked; never date from ctime) | 2-3 claims spot-checked
against code | any ruling governing it (the 2026-08-21 ruling keeps `docs/documentation/` as
written; confirm in `tasks/operator-rulings.md`). Then: what could GENERATE reference content from
code (typed config templates, dataclasses, registries) and which parts can only be hand-written.

Return a summary of at most 400 words.

## Leg 5: `ai-chat-and-procedures.md`

PART 1, AI surfaces that exist: every LLM call today (market/daily/weekly briefs, the narrative
layer `AI_NARRATIVE_ENABLED` / `_narrate`, specialists with the LLM path off, Telegram inbound
handlers in `telegram/bot.py`, any chat or Q&A endpoint in the WebSocket server or frontend). Per
surface: entry point, model/provider (`providers.py`, `AI_BRIEF_MODEL`), context assembled
(`get_summary`, prompt_builder, skills files, level tables), token limits, recorded cost/latency,
known failure classes (the narrative "walls" and invented-target failures in
`tasks/narrative-guidance-2026-09-23.md` and `docs/narrative-flash-replay-2026-09-23.md`). Then
what a trade-idea second opinion would need that does not exist (state assembly for a product at a
price, levels near a user-supplied entry/stop/target, measured base rates for the setup, a guard
against invented numbers). Operator rulings on chat or AI in the loop (grep
`tasks/operator-rulings.md`).

PART 2, procedures and checklists in `docs/trader-manual/`, `docs/risk-manual/` (chapters, PLAN
files, claims registers) and `tasks/`: pre-trade checklists, trade validation, playbooks, setups,
scenario cards, CPC, the sizing rule R = min(headroom/30, equity/500), the MT5 trade-journal
pipeline (zone Europe/Athens, D536), and the "practice programs" that wait on trade records. What
exists, its status, whether it is evidence-backed (labels measured / convention / mechanism / not
measured and it matters), and what is missing: a defined setup list, a pre-trade checklist, a
validation checklist, a post-trade review loop.

Return a summary of at most 400 words.

## Peer sessions

The same request went to all three live peer sessions (`booksmart-terminal-b6`, `-4a`, `-cd`) on
2026-09-23, since which was which was unknown: the Tower/intel app session writes
`from-tower-session.md`, the signal accuracy diagnosis session writes
`from-signal-diagnosis-session.md`, both here and uncommitted. `-cd` is the VP upgrade session and
answered with a pointer only (see the main file's STATUS). A peer is a full session with its own
log, so a lost answer is re-asked, not re-dispatched.

## Re-dispatch 2, 2026-09-23 about 13:10Z

All ten first-round agents were stopped by the account usage limit at about 10:39Z. Each leg below
is re-dispatched fresh. Its prompt says: read this file's Shared rules, logging clause, Shared
context, your leg's brief, and your addendum below; the addendum wins where the two differ. A
re-dispatch after another interruption uses the same prompt.

### Common to every leg

- You replace an agent that died. Your report may already exist: read its STATUS, keep what is under
  DONE, and continue from NEXT. Do not rewrite finished sections.
- **Do not fork and do not start sub-agents.** Ten concurrent agents is what met the usage limit.
- Read `from-signal-diagnosis-session.md` in this directory first. It is the signal diagnosis
  session's answer: what has been screened for each trigger idea, the measurement design, the code
  definition of "rewarded" delta, the pitfalls, and the seam. Cite it where it answers a question
  rather than re-deriving; verify only the anchors you rely on.
- D581 is established and needs no probe: every product builds its ledger config with
  `file_break_accept` False, in containers created 2026-09-23T09:48:25Z (measured by the parent with
  `load_episodes_config` inside each container). Treat it as live.
- `docs/trader-corpus-specialist-flags-2026-09.md` (the VP session's register of trade concepts in
  1,357 chart images) is not on disk yet. If it appears while you work, the parent reads it; you
  don't need to.
- The summary word limits in your brief still apply.

### Leg 1 addendum

- Part 2 starts from `forks/feature-inventory-planned-and-in-progress.md` and section 4 of
  `from-signal-diagnosis-session.md`, which already list the planned and queued work. Your job is the
  Tower mapping (which tab, panel or definition each item changes, and what becomes WRONG or
  OBSOLETE), not re-reading every plan. Add only plans those two files miss.
- Add a PART 3: what the operator's new direction itself changes in the current design. Where does
  Monitor sit today? Does anything in the current Case, Specs or Perf belong to the automated desk
  instead? What in the P1-P10 definitions would the per-setup measurement replace or reuse?
- `tasks/tower-design-2026-09-11.md` is untracked and is the Tower session's live draft. Read it as
  written; do not assume unwritten sections are decided.
- If `from-tower-session.md` appears in this directory while you work, read it and reconcile.

### Leg 2 addendum

- Continue from your report's NEXT.
- Part 3: the diagnosis answer's section 2 gives the screening status per trigger, so don't redo it.
  Add, per trigger idea and for CONTEXT and POSITIONING: the producing module, detector or table
  (file anchor); live, degraded or planned (with evidence); and whether stored rows exist to screen
  it (table, columns, per-product coverage). Read-only `psql` counts are allowed for these tables
  only, through the route in the Leg 4 brief.
- Settle these specifically: whether "loading/aggressive orders" is the LOADING_AGGRESSIVE and
  LOADING_PASSIVE episode types or something else too; what detects sweeps (STOP_RUN_RECLAIM? a
  liquidity detector?); what "reactions" maps to (`indicators/liquidity/level_reaction.py`?);
  absorption (`public.absorption_events` and FLOW_ABSORPTION); UOA (`booksmart_data.uoa_alerts`,
  `options/uoa/signal_provider.py`); breakout (BREAK_ACCEPT and the `liquidity` BREAKOUT state).
- **Collect every per-episode-type measurement that already exists.** The episode ledger is already
  a setup taxonomy with a name on every EP signal, and some types have been scored:
  `tasks/ba-vote-off-2026-09-22.md` scores BREAK_ACCEPT and LOADING_AGGRESSIVE at the gate, and it
  cites ledger results 8.61 and 8.62 (find their home). Table them: type, instrument, n, result, z,
  window.
- Settle whether mech signals and EP signals are two signal families in production today, how each
  is emitted and recorded, and whether the signal record can carry a setup label (which table and
  column; `episode_type` is the precedent). The diagnosis answer marks this as not checked.

### Leg 3 addendum

- The fork file `forks/feature-inventory-planned-and-in-progress.md` covers planned and in-progress
  features and is finished except its NEXT. Do that NEXT yourself (the anchors in
  `tasks/panel-unblind-2026-09-22.md` and the context of `tasks/candlestick-specialist-plan.md:1631`
  and `:1636`), then cite the fork in your report rather than copying it.
- Your main job is the live computed features, as briefed, plus the two operator phrases, the
  consumed-by-nothing and degraded lists, and names that mean different things in different places.
- Keep rows terse. This is an inventory that feeds a design, not the reference document itself.

### Leg 4 addendum

- Part 1 is narrowed. Give a full row (what a row is, key columns, count and time range per product,
  writer, caveats) only for tables that a setup screen, per-setup performance, or the AI chat's
  state assembly would read: signal and outcome tables, specialist findings, `delta_metrics`,
  `absorption_events`, `pattern_episodes`, `uoa_alerts` and the options tables, `minute_bars`,
  `trades`, level and liquidity tables, briefs, `news_items`, `system_metrics`. List everything else
  by schema, names only.
- Large hypertables: use `approximate_row_count()` or `pg_class.reltuples` for counts, and
  `min`/`max` through an ordered `LIMIT 1` for ranges. Don't run a query that scans all of `trades`
  or `minute_bars`.
- Part 2 as briefed. End it with the evidence for one reference against three, and generated against
  hand-written; the parent makes the recommendation.

### Leg 5 addendum

- Continue from your report's NEXT, items 1 to 4.
- For the Part 2 reads, put first what a setup list, a pre-trade checklist and a validation checklist
  would be built from. Where a chapter is prose around one procedure, read the procedure and skim
  the rest.

## Re-dispatch 3, 2026-09-23 about 18:10Z

The account usage limit stopped legs 1 to 4 of re-dispatch 2 between about 13:41Z and 14:08Z; leg 5
had finished at 13:37Z. Each partial report was committed as it stood, in the commit that adds this
section. Legs 1 to 4 are re-dispatched fresh with the same prompt shape: read the Shared rules, the
logging clause, the Shared context, your leg's brief, your Re-dispatch 2 addendum and your
Re-dispatch 3 addendum below. The latest addendum wins where they differ.

### Common to every leg

- Everything under Re-dispatch 2's "Common to every leg" still holds.
- The usage limit has now stopped two rounds, so budget the work. Do the parts in the order your
  addendum gives, and write each to disk the moment it is finished, so a third stop costs least.
- Don't re-read a file your DONE lists as read unless you need one anchor from it, and then read
  only that range. Don't re-run a measurement another report in this directory already records:
  cite the report and its section.
- Large files (`docs/work-inventory.md`, `tasks/operator-rulings.md`, `src/booksmart/main.py`):
  Grep first, then Read the matching range.
- New sections are terse: tables over prose, one line per row where a row allows it.

### Leg 1 addendum (re-dispatch 3)

Order: PART 2, then PART 3, then the summary.

- PART 2's inputs, in order: section 4 of `from-tower-session.md` (candles, D596, D587, the edge
  screen, D581), section 4 of `from-signal-diagnosis-session.md`, and the fork file. Then the task
  files modified since 2026-09-11, filtered by name to those touching signals, specialists, states,
  outcomes, briefs, levels or a table Tower reads; read each one's STATUS block only (its first 40
  lines). For DE rows, Grep `^\| \*\*DE-` in `docs/work-inventory.md` and read only the rows whose
  title touches those subjects.
- One row per item: plan file | status | what it changes | Tower tab, panel or definition | WRONG,
  OBSOLETE or only different.
- PART 3 as in Re-dispatch 2, at most 400 words.

### Leg 2 addendum (re-dispatch 3)

Order: Part 3, then the 1.9 correction, then Part 2 final.

- The `psql` results your predecessor gathered for Part 3 never reached the file. Don't re-run
  them: `data-and-references.md` ("Working measurements" and "Continuation measurements") holds
  per-product counts and ranges for the signal, episode, findings, options, level and liquidity
  tables. Cite it, and query only a table it lacks, through the same route.
- Part 3 is one table (idea | producing module and anchor | live, degraded or planned | stored rows
  to screen it | measured result | what is missing), then at most 300 words on the seam and on where
  a setup label rides.
- Part 2: keep the draft's structure. Change it only where an anchor is wrong or a result is
  missing, and drop "(draft)" from its heading once the anchors are checked.

### Leg 3 addendum (re-dispatch 3)

Order: section 8, section 9, sections 11 to 13, section 10, then the summary.

- Sections 8 and 9: where `signals-and-edge.md` Part 1 (1.2 to 1.9) already states what a dimension
  or episode type emits, cite it rather than re-deriving, and add only what your rows add (coverage,
  where consumed, status).
- Sections 11 to 13 are the lists the brief asks for: consumed by nothing, degraded, and names that
  mean different things in different places.
- Section 10, planned features: one row per feature (name | plan file | status | what it adds |
  the live feature it changes, if any), from each plan's STATUS and CONTRACT only. Leg 1 maps the
  Tower impact, so don't.

### Leg 4 addendum (re-dispatch 3)

Order: Part 2, then Part 1, then the summary.

- Part 2 goes per doc FAMILY, not per file: `docs/documentation/` split into its `dm-*` and `ug-*`
  sets, the trader manual and its claims register, the risk manual and its claims register,
  `docs/market-dynamics-ledger.md`, `tasks/vp-concept-register-2026-09-21.md`, and any glossary,
  `*reference*` or `*catalog*` file (Glob). Per family: file count, coverage, first and last real
  change (`git log` over the family's paths), 2 to 3 claims spot-checked against code, and the
  ruling that governs it. End with the evidence for one reference against three and generated
  against hand-written, naming with anchors the typed sources a generator would read (templates,
  dataclasses, enums, registries).
- Part 1: don't rewrite the measurement sections; they stay as Part 1's evidence. Above them add
  one compact table, one line per table the Re-dispatch 2 addendum names (what a row is,
  per-product coverage, writer, caveat), then the six caveats from the brief, each with its
  evidence line.
- One new query, for leg 3's open item (`feature-inventory.md` section 1): in the specialist
  findings table, per instrument and month, the row count and the count with a null `trajectory`.
  Ask the catalog which schema holds the table first.

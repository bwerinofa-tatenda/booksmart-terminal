# Mech calendar, opex and DTE awareness, and a narrative-only LLM brief

Operator, 2026-09-07, verbatim: *"the advantage I wanted from the AI was the analysis that
includes things like time of the day, of the week of the month, wrt options markets especially
(opex is very important here for es and nq especially) - i dont think mech does that or could it
even do it effectively?"* Then, on the answer that the deterministic half belongs in mech: *"you are
right that theres a half thats better done by mech - that way its consistent and doesnt rely on the
variable AI prose - lets make this update to the mech pipeline - it will need your own research as
well as some resources from this project (weekly context) - theres also the aspect of how much
gamma is expiring when which influences hedging pressure in options markets so dte matters as
well. where the AI comes in is stringing together the facts into prose, it doesnt invent numbers
or facts, just interprets."*

Two rulings taken in the same exchange: **the signal path stays mech** (`trader_expert.md` is
updated on file so it describes the fallback truthfully, but the mech candidate is primary), and
**the prompt-refresh change list is approved as recommended** (`docs/ai-prompt-refresh/2026-09-06/
findings.md` section 5, with the operator's own words *"good ill go with your recommendations"*).

## STATUS

**STATUS:** ✅ **BUILT AND DEPLOYED. The operator's stop at the first code commit was lifted, and the
build is carried by `tasks/mech-calendar-plan-2026-09-08.md`**, whose own status records steps 0 to
12 and both review fix packages live in the image built 2026-09-14T15:53:45Z from `434905ec`, with
the database at alembic `0047`. This file is now the research and council record for that work.
⚠️ **This line read "📋 THE PLAN IS WRITTEN AND IS UNDER REVIEW. Still no code, and the operator's
stop holds at the first code commit" until 2026-09-22.** It was true when written and outlived the
stop by two weeks; the correction is kept visible rather than applied silently, because a cold reader
finding this file first would otherwise treat a shipped feature as blocked. Everything below is the
2026-09-07 and 2026-09-08 record, unchanged.
Research closed with all five legs landed; the brief was written and
committed; both council legs were dispatched in one message on 2026-09-07 against `d1cf776b`, so
blindness is a property of the harness. Leg A is Codex `gpt-6-astra` at xhigh and leg B is
`fable-designer` at xhigh, on the operator's instruction *"replace opus 5 with gpt 6 astra at xhigh
and launch the council"*. Leg A landed first time at 377 lines. **Leg B took four dispatches**, dying
three times on the `claude-fable-5-1` session limit, and is now complete at 667 lines. The
adjudication is written, the three operator rulings are recorded, and
`tasks/mech-calendar-plan-2026-09-08.md` is complete at revision 3 (`7f4f7466`, 991 lines): 33
premises, 11 steps, each a red commit then a green commit. Nothing is built yet: no code, no
migration. 🔀 **That last sentence was the state on 2026-09-08 and is superseded; the build followed,
see the headline above.**
**LAST UPDATED:** 2026-09-22, a record correction and nothing else: the STATUS headline and the
"nothing is built yet" sentence are corrected against the build that shipped. No substantive state
moved here. The last substantive entry was 2026-09-08, the plan written and committed and the
plan-review leg dispatched.
⚠️ **Two planner runs died before it and BOTH left work on disk**, which I initially reported as
nothing. See the correction at `b98a3ca1`.
🔑 **And the second death had a structural cause worth carrying: `opus-planner` has NO SHELL in its
definition** (`.claude/agents/opus-planner.md:6`), so it can never run a command, so every premise it
writes is capped at **mechanism** and it cannot satisfy this project's own Premises-table rule. The
one-line fix is written out in the plan's section 0.3 and was **refused by the permission classifier**,
so it is finished but unapplied. Until it lands, route premise-bearing planning to `fable-planner` or
write it in the main session, as revision 3 was.
**DONE:**
- ✅ **LEG 5 LANDED, `5f46490b`, 983 lines, `docs/mech-calendar/2026-09-07/options-history.md`.** It
  ends with `## What a rule may claim` as required, so it is complete rather than truncated. It cites
  `5c223e56` as the commit it read, six commits behind the brief's `70538ad7`; the difference is
  `tasks/` and `docs/` only, so no code citation moves.
  🔑 **What it changed, and this is the return on the operator's challenge: of leg 4's four-rule
  shortlist, ONE survives as written.**
  1. **Tenor-weighted expiring notional: KILLED.** Flat and 1/sqrt(T) weighting rank the same days
     heavy, Spearman rho 0.930 ES, 0.949 NQ, 0.906 GC, mean rank shift under 2.2 places. It also adds
     nothing over the persisted `abs(gex_oi)` (0.805 against 0.788 on ES) and is **worse** on GC
     (0.874 against 0.889). The arithmetic premise is sound, DTE1/DTE30 gamma ratio 5.1 ES and 5.8 NQ
     against a predicted 5.5, but about 40 percent of chain notional sits at DTE 15 to 30 on both
     index products and that block is the same monthly on consecutive days, so a monotone discount
     scales every day alike and the ranking survives. **What does move the ranking is whole chain
     against front-only, rho 0.27 to 0.39**, which is a choice about what to count rather than how to
     discount it.
  2. **The settlement flag, live only: SURVIVES, and is sharpened from PARTIAL to absent.** No
     per-strike root is persisted anywhere and ES and NQ store no settlement time, so AM against PM
     needs a schema change.
  3. **The suppressions: STRENGTHENED**, and leg 5 adds four more prohibitions of its own (below).
  4. **The GC-only day-of-week line: KILLED as written.** All three products list expirations
     uniformly across the five weekdays, ES 12/13/13/12/13, NQ 11/12/13/12/13, GC 14/16/14/15/14.
- ⚠️ **Two leg-4 facts did not survive, and I verified both against the source myself rather than at
  leg 5's label.** **Fact 12 is already implemented**: `total_gex_weighted` is not a tenor weighting,
  it is a byte-identical copy of `total_gex` at `engine.py:326`, and the "weighted" it refers to is
  the OI-versus-volume choice at `engine.py:507-510` under `DTE_VOLUME_PREFERRED_MAX = 1`
  (`engine.py:69`, comment `DTE<=1 weights by volume (OI is structurally stale)`). Confirmed by grep
  on the identifiers, not the line numbers. **Fact 15 is refuted**: GC carries a same-day expiration
  on 92.9 percent of weekdays measured **before** its 17:30 UTC termination, and the original claim
  came from reading a post-termination snapshot. Leg 5 ran the healthy-case control on that one,
  which is what the absence rule requires.
- 🔑 **Four new prohibitions, each measured, each cheaper to obey than to discover later.** No rule
  may read the 0DTE share of OPEN INTEREST: it is a prior-night figure and it reads 6.4 percent at
  14:30 against 3.5 percent at 19:00 purely from vendor strike trimming, proven by a paired
  ladder-grid join showing retained-strike OI changing 0.0 percent on mean and median. No rule may
  key off M/W/F. No rule may track a strike across snapshots on ES or NQ without rounding to the
  ladder grid, since `strike` drifts intraday with the basis, 4,030 distinct values for a 122-strike
  ladder against GC's 80 reused across all 35 snapshots. No rule may read a small NQ gamma difference
  past about DTE 20, since NQ gamma is quantised to four decimals with only 91 distinct near-ATM
  values.
- **The 0DTE prompt number is wrong in the other direction and sits in TWO files, not one.** Median
  0DTE share of chain volume is 0.751 ES and 0.848 NQ, stable across the cash session, against the
  prompt's "~60%". **I reported this to the operator as one file and it is two**: the sentence is
  verbatim identical at `skills/es/market_macro.md:868` and `skills/es/trader_expert.md:1041`,
  confirmed by my own grep. `skills/es/options_flow.md:86`'s "SPX lists M/W/F + daily expiries" is
  refuted by the weekday counts above. All three are prose a trader-facing model reads and all three
  sit on the live `skills/` bind mount, so all three are the operator's call and none was touched.
- ⛔ **LEG 5 ADDED ON AN OPERATOR CHALLENGE THAT WAS CORRECT, and the gap it names is worse than
  the one they named.** The operator asked whether the research had only covered gold, since the
  options complex matters far more on ES and NQ. Checked rather than defended, and the answer splits
  by leg: leg 4 was index-weighted, leg 1 product-neutral, leg 2 verified gold exhaustively while
  leaving the equity items OPEN, and leg 3 is gold-heavy by data constraint (89 GC sessions against
  37 ES and 39 NQ, the latter two drawing from the same dates, so one sample and not two). **Every
  positive finding that survived leg 3 is GC-only.** 🔑 **The larger miss, found while checking:
  NO LEG MEASURED OUR OWN OPTIONS HISTORY AT ALL.** Four legs read the options code, the exchange
  calendars, the minute bars and the literature, and all four went past the one dataset that answers
  the operator's actual question. Measured 2026-09-07: GC 67 days from 2026-06-04, 83 expirations,
  1.85M strike rows; **ES 40 days from 2026-07-20, 63 expirations, 8.45M rows**; NQ 34 days from
  2026-07-20, 61 expirations, 2.00M rows. ES carries 4.5x gold's strike volume.
- **Leg 5 dispatched 2026-09-07 ~17:20 local: OUR OWN ES AND NQ OPTIONS HISTORY, on Opus, alone.**
  Brief: `docs/mech-calendar/2026-09-07/briefs/options-history-brief.md`, passed by reference.
  Report: `docs/mech-calendar/2026-09-07/options-history.md`. **Commit under review: `70538ad7`**;
  resolve its citations with `git show 70538ad7:<path>`. Finished when it ends with
  `## What a rule may claim`. Check: `ls docs/mech-calendar/2026-09-07/`. Scope: build the
  per-expiration aggregate leg 1 found does not exist, compute our own 0DTE share, decide whether
  tenor weighting changes the RANKING of days or only the numbers, describe third Friday against an
  ordinary day at n=2, and quantify the GC-against-index structural split the rule split rests on.
  **Opus rather than Sonnet on purpose**: the leg decides whether an effect is real, and a wrong call
  becomes a trading rule. Effort at the session setting, as with leg 3.
- ⚠️ **Two checks written into leg 5's brief that could each collapse a plan item before it is
  written.** `options_snapshots.total_gex_weighted` already exists and nobody has established what
  its weighting is; if it is already tenor weighting, leg 4's rule 1 is partly built. And
  `bucket_metrics` (jsonb) probably already persists the five DTE views from `_compute_buckets`.
  **An input that already exists beats one we write**, so both are checked before anything is
  designed.
- ⚠️ **`options_strike_data.expiration` is TEXT, not a date**, and there is no `symbol` column, which
  is the second half of why the AM/PM settlement question is unanswerable from history.
- 🔑 **A separate finding from the same exchange, and it reframes the prompt half of this task: the
  framing the operator asked about is ALREADY IN THE SKILLS, in more depth than the example they
  gave.** `skills/es/market_macro.md:866` carries quad-witching with the roll distorting front-month
  prints in the preceding week, `:865` carries weekly-opex pinning into the close, and
  `options_flow.md:97` carries OPEX un-pinning explicitly. All of it is present for ES and NQ.
  **That is the problem rather than the reassurance:** the framing exists as narrative instruction
  with no deterministic input behind it, so the model is given a rule for a condition it cannot
  detect, since mech has no calendar and the prompt renders only a weekday string and a timestamp.
  **So this task is less about writing new framing than about feeding framing that is already
  written.** Three items in it are for the operator to rule on, since prompt prose is text a human
  reads: `market_macro.md:868` states the SPX 0DTE share as about 60% where BIS measures 48 and leg 5
  is now measuring ours; the dealer framing is stated as mechanism throughout where positioning sign
  is structurally unobservable; and `options_flow.md:85` calls our SPX feed "the real dealer map, no
  single-root discount", which is the one claim the futures pinning literature directly contradicts.
- ✅ **Leg 4 LANDED and is committed at `0513dd9a`**, 1,015 lines, ending with
  `## Fact to candidate rule`: 26 rows, 16 notes on the inputs column, and a four-rule shortlist.
  **The research phase is closed.** It takes the position leg 2 deferred (for ES the CBOE index
  chain is the right pool and not merely a different one, on notional and on the calendar; for NQ
  it declines to take a position and says why), and it rejects three widely repeated claims as too
  thinly evidenced to build on: opex-week returns (two peer-reviewed papers with opposite signs),
  the day-of-week return effect (established, then established as extinct), and the gold month-end
  central-bank claim (vendor and blog class only, with the contract roll as the plausible real
  mechanism).
- 🔑 **Leg 4's most actionable finding, and I verified the whole chain myself rather than at its
  label: the AM/PM settlement flag is recoverable LIVE with no feed, vendor or schema change.**
  The root prefix that separates `SPX` from `SPXW` and `NDX` from `NDXP` arrives in the payload and
  survives into memory on the quote's `symbol` field (`options/types.py:29`, populated at
  `cboe_feed.py:277` from `leg["symbol"]`). It is then discarded twice, by the gflows regexes at
  `cboe_feed.py:56-57` which capture only date, type and strike, and by `options_strike_data`,
  which has no `symbol` column (`booksmart_data_models.py:459` onward; the `symbol` columns at
  `:420`, `:565` and `:616` belong to three other tables). So a string-prefix test recovers it live.
  History cannot be recovered without a new column, and is not worth it, since ES and NQ history
  starts 2026-06-15. ⚠️ **One correction to the report: the class is `OptionQuote`, not
  `OptionStrike`.** An implementer grepping the reported name finds nothing.
- ⚠️ **Leg 4 raises two BLOCKERS that gate any calendar rule, and both are verified.** First,
  `CME_HOLIDAYS_2026` covers 2026 only and is what all three products pass as `holidays=`
  (`products/{gc,es,nq}.py`, and `base.py:34` says so in a comment), so a date-computing rule
  silently becomes wrong on 2027-01-01 with no error. A dated failure with no error is the worst
  shape. Second, `resolve_option_expiration` (`options/feeds/config.py:128-135`) is wrong by about
  a week and is live-reachable, so a calendar feature would inherit the error and present it as a
  deterministic fact, which is worse than today's state where nothing states a date at all.
- ⚠️ **And it found a third thing that blocks the session-scoped half: the two hardcoded RTH
  windows disagree with each other by fifteen minutes.** Verified: `cboe_feed.py:63-64` closes at
  16:15, `research/signal_capture.py:34-35` at 16:00, and `prompt_builder.py:134` and `:142` carry
  a third as English prose. `MarketHoursSpec` has no cash-session field at all. Leg 3's best
  finding (the equity-index Friday deficit is entirely overnight, not in the cash session) cannot
  be turned into a rule until one authoritative RTH source exists.
- ✅ **Leg 3 LANDED and is committed at `1df2f6e0`**, 1,348 lines, ending with its verdict table.
  **It returns more refutations than findings and that is the useful outcome**: the course claim
  this task was closest to encoding as a rule is refuted on our own tape, two further apparent
  effects are shown to be artifacts, and three calendar effects are declared unmeasurable on this
  sample rather than estimated. Seven premise rows added in section 1; ledger entries 8.49, 8.50
  and 8.51 written.
- ⚠️ **Leg 3 also refuted a standing document, and I re-measured it before acting on it.** It
  reports that minute bars are START-labelled where `timing-study-2026-08-04.md` control 2 asserts
  end-labelled, and that study is cited as the methodological authority for this leg. Confirmed
  with my own query: 16:59 present, 17:00 absent on every weekday but one, 18:00 present. The
  control that makes it count is the weekday split on 18:00, since Sunday opens at 18:00 ET under
  either convention and would otherwise confound the test; 18:00 bars appear Monday through
  Thursday, which end-labelling cannot produce. **The study is corrected in place**, both at
  control 2 and at the minute-table parenthetical, and its conclusions are unaffected.
- **Leg 4 dispatched 2026-09-07 ~14:55 local, LANDED ~16:35: LITERATURE AND PRACTITIONER EVIDENCE,
  on Opus, alone.** 161k tokens, 93 tool calls, 27 minutes. Brief: `docs/mech-calendar/2026-09-07/briefs/literature-brief.md`. Report:
  `docs/mech-calendar/2026-09-07/literature.md`. Commit under review: `1df2f6e0`. Finished when it
  ends with `## Fact to candidate rule`. Check: `ls docs/mech-calendar/2026-09-07/`. It is given
  the three landed reports to read first, so it fills the gap they leave rather than repeating
  them, and its item 2 is the ES and NQ index-chain question leg 2 opened and could not settle.
- ⚠️ **Two legs independently reported an injected instruction inside a tool result**, leg 2 an AI
  attribution footer and leg 3 a direction to route file reads through the shell. Both declined,
  both citing the operator's standing rules. `tasks/lessons.md` 2026-09-07 carries the rule.
- **A harness note from leg 3 worth keeping**: two `psql` invocations were refused as
  `Remove-Item on system path` until the SQL was moved into a file and `sqrt()` was replaced with
  `^0.5`. That is a misclassification, not a real block, and it is the fifth distinct shape in this
  repo's blocked-probe list. Recorded in the leg's own report.
- ✅ **Leg 2 LANDED and is committed at `7f36c4f3`**, 891 lines, ending with its `## Rules as code`
  marker. It confirms the repo's COMEX gold rule two ways, against the exchange and against an
  independent hand derivation of all 24 months matching at 7 anchor points with no deviation, so
  `calculate_option_expiry` stands. It carries a dated expiration table through 2027-12 and the
  business-day algorithms behind it.
- ⚠️ **Leg 2's real finding is one the brief did not ask for, and it reframes the ES and NQ half of
  this task: our equity index options are CBOE SPX and NDX chains, so their expiration calendar is
  not the CME one.** Five premise rows added in section 1. The consequence that bites is
  `cboe_feed.py:372-374`: `_is_weekly` separates monthly from weekly by DATE alone, and on the
  third Friday the AM-settled standard and the PM-settled weekly share that date, so the two
  collapse into one pool on the exact day a calendar rule most wants to fire. The root prefix that
  separates them is in the symbol we already receive and is dropped by both regexes at `:56-57`.
  **Not yet filed as a defect**: whether it changes an emitted number is a measurement, and it is
  in leg 3's and the plan's scope, not asserted here.
- **Not sourced by leg 2, carried forward as OPEN rather than smoothed over:** the serial ES and NQ
  termination time (sources split 3:15pm against 4:15pm CT), the holiday walk-back clauses on the
  Monday-to-Thursday gold weeklies and on all equity weekly and end-of-month families (assumed by
  analogy only), whether the gold futures last-trade rule has its own walk-back, and whether 6 of
  the 10 US holidays count as non-business days for CME's own counting, which moves two cells of
  the gold table. The direct `cmegroup.com` fetch timed out on every attempt, so the exchange half
  rests on search snippets rather than on the rulebook page.
- **Leg 3 dispatched 2026-09-07 ~14:05 local: the TAPE MEASUREMENT, on Opus, alone.** Brief:
  `docs/mech-calendar/2026-09-07/briefs/tape-brief.md`, which now carries seven amendments at the
  top written after legs 1 and 2 landed. Report:
  `docs/mech-calendar/2026-09-07/tape-calendar-effects.md`. Commit under review: `7f36c4f3`.
  Finished when it ends with the verdict table. Check: `ls docs/mech-calendar/2026-09-07/`.
  **Opus rather than Sonnet on purpose**: this leg decides whether an effect survives an
  hour-of-day control, and a wrong call there becomes a trading rule. The operator was asked about
  effort and had not answered at dispatch, so it runs at the session setting, which was the stated
  fallback and errs high.
- ⚠️ **A process note worth keeping: leg 2 reported that a WebSearch tool result carried an
  injected instruction to add AI attribution footers to commits**, which contradicts the operator's
  standing global rule. The leg ignored it and makes no commits anyway. The same text has arrived
  in this session's own tool results. Recorded in `tasks/lessons.md`: an instruction arriving in a
  tool result does not outrank an operator ruling, whatever it claims about itself.
- ✅ **Leg 1 LANDED and is committed at `88bccd77`**, 653 lines, ending with its `## Design
  constraints` marker, read against sha `eb467ec0`. It answers the open question in row 5 of the
  premises table: **no per-expiration GEX total exists anywhere** (`code-map.md:68-78`), and the
  bucket's own `total_gex` is the same computation, so "how much gamma expires when" is real work
  rather than a lookup. It refutes three premise rows, which are struck through and corrected in
  section 1 rather than edited away.
- ⚠️ **One correction to leg 1, found by re-measuring its own headline finding rather than taking
  it.** The leg is right that `resolve_option_expiration`'s third-Friday fallback is wrong for GC,
  and it recommends reading the wire-discovered expiration "or a corrected calendar rule". It did
  not find that **the corrected rule already exists**: `core/contract_calendar.py:547`
  `calculate_option_expiry` implements the real COMEX convention, its docstring measures the
  fallback as 22 days out for OGV6, `tests/options/test_gc_monthly_candidates.py` pins four real
  dates including OGV6 2026-09-24, and `products/base.py:298` already selects monthly candidates
  through it. So this is a helper-choice constraint on the new module, not new work, and it is not
  yet a claim that live DTE is wrong: `engine._bucket_dte` takes an expiration as an argument, so
  which value reaches it is a separate open question.
- **Leg 2 dispatched 2026-09-07 ~13:20 local: the EXCHANGE CALENDARS, on Sonnet, alone.** Brief:
  `docs/mech-calendar/2026-09-07/briefs/exchange-calendar-brief.md`. Report:
  `docs/mech-calendar/2026-09-07/exchange-calendars.md`. Commit under review: `88bccd77`. Finished
  when it ends with `## Rules as code`. Check: `ls docs/mech-calendar/2026-09-07/`. It goes before
  the tape leg because the tape leg needs expiry DATES to measure an expiry-day effect, which is a
  real dependency and not just an ordering preference.
- **The research leg is SPLIT in two, and this is the change that came out of leg 1.** It was one
  brief because it was one topic, which was the wrong axis: half of it copies exchange rules and
  half weighs evidence, and those want different models. The halves are now leg 2 (exchange
  calendars, Sonnet, transcription) and leg 4 (literature and practitioner evidence, Opus,
  judgement). `research.md` as a single report is superseded.
- **Leg 1 dispatched 2026-09-07 ~12:40 local: the CODE MAP, on Sonnet, alone.** Brief:
  `docs/mech-calendar/2026-09-07/briefs/code-map-brief.md`, passed by reference rather than
  re-pasted. Report: `docs/mech-calendar/2026-09-07/code-map.md`, written section by section so an
  interruption leaves a recoverable file. Commit under review: `9d8e4d80`. Finished when it ends
  with `## Design constraints`. Check: `ls docs/mech-calendar/2026-09-07/`. Amendments given at
  dispatch and not in the brief file: do not re-read `AGENTS.md` (already in context), no nested
  dispatch, bounded reads on the large files, and deliver items 1 and 3 to 8 even if the database
  half is blocked.
- ⚠️ **Operator set session effort to `xhigh` before this dispatch, and the Agent tool has no
  per-leg effort parameter, so leg 1 runs as Sonnet at xhigh rather than the Sonnet-at-medium in
  the routing table.** Accepted rather than worked around: the excess is thinking tokens on an
  extraction task, which is cheap next to the model change that matters.
- Scoping measured (section 1) from the tree and the running containers, Docker back up.
- Task file, rulings row, three verbatim leg briefs, `.gitignore` negation, committed at `b94cecf8`.
- ⚠️ **The three legs were dispatched and all FOUR died on the session rate limit having written
  nothing.** Three went out concurrently on Opus and one of them spawned a fourth. Request ids
  `req_011CeocMyUD4r8XaeAAQUu6N`, `req_011CeocNBdhXpvLY4K5nyuwR`, `req_011CeocNf4xWfG1mQfBrkSAs`,
  `req_011CeocNzVFgcwRvrTVB3Ak4`. `ls docs/mech-calendar/2026-09-07/` shows `briefs/` and no report.
  The correction is `tasks/lessons.md` 2026-09-07: concurrent legs share one quota, so a fan-out is
  all-or-nothing where a serial run banks the first report before the wall.
- **The re-dispatch rules, which bind the resumed work:** one leg at a time, its report committed
  before the next goes out; the code-map and tape legs go to **Sonnet**, not Opus, because
  extraction and SQL are what the standing routing sends to a cheaper model; every brief states
  whether nested dispatch is permitted, and it is not; and the fan-out shape is not used again here
  without the operator's word.
- Superseded plan, kept because the briefs still name these paths. **Report paths:**
  `docs/mech-calendar/2026-09-07/research.md` (literature and practitioner evidence on gamma
  expiring by DTE, expiration calendars for SPX/NDX/ES/NQ and COMEX gold, day-of-week and
  month-end effects), `docs/mech-calendar/2026-09-07/code-map.md` (what exists in the engine,
  the context, the mech synthesizer and the brief-mode dispatch, plus a DB measurement of what the
  persisted chains carry per expiration), `docs/mech-calendar/2026-09-07/tape-calendar-effects.md`
  (day-of-week, month-end and opex-day effects measured on our own bars). **Commit under
  review:** each leg records `git rev-parse HEAD` in its header; resolve citations with
  `git show <that sha>:<path>`. **Did a leg leave anything behind:**
  `ls docs/mech-calendar/2026-09-07/`.
**NEXT:** 🚀 **THE COUNCIL IS LAUNCHED, 2026-09-07, on operator instruction *"replace opus 5 with
gpt 6 astra at xhigh and launch the council"*.** Both legs went out in one message so blindness is a
property of the harness. The four facts a resume cannot re-derive:

| | Leg A | Leg B, first dispatch | Leg B, re-dispatch |
|---|---|---|---|
| Model | Codex `gpt-6-astra`, `xhigh` | `fable-designer`, Fable 5.1, `xhigh` | same |
| Route | `codex-companion.mjs task --model gpt-6-astra --effort xhigh --write`, background Bash | `Agent` tool | `Agent` tool |
| Report | `docs/mech-calendar/2026-09-07/design-codex.md` | `design-fable.md` | `design-fable.md` |
| Reading | `d1cf776b` | `d1cf776b` | `45926575` |
| Outcome | ✅ **complete**, 377 lines, 71KB | ⛔ **DIED**, HTTP 429 session limit on `claude-fable-5-1`, 263 lines, `STATUS: in progress` | ⛔ **DIED**, same limit, 309 lines, Q1 to Q6 all written |

✅ **BOTH LEGS ARE IN, 2026-09-08. Leg B took a fourth dispatch to finish and it was worth it.**

| | Leg B, completion pass |
|---|---|
| Model | `fable-designer`, Fable 5.1, `xhigh` |
| Dispatch | `docs/mech-calendar/2026-09-07/briefs/design-fable-completion-dispatch.txt`, committed `9080d08d` |
| Scope | strictly additive: append the premises table, disagreements, change conditions and would-not-build after line 309; revise nothing above it; `design-codex.md` and `dead-legs/` forbidden by name |
| Outcome | ✅ **complete**, 667 lines, 99KB, `eb68dad6` then `9080d08d`. A third HTTP 429 hit during its closing verification, after the work was written |

🔑 **The completion pass was scoped to re-run every figure its own body labels measured, and that is
what it returned most of its value on. SIX did not reproduce.** Two matter:

- **B2's cost line says "one existing test changes". Four assertions in three files pin the
  third-Friday value for a GC monthly.** Undercount by three. Verified myself rather than at the
  label: `tests/options/test_expiry_walltime.py:68-69`, `tests/options/test_rithmic_feed.py:213`,
  `tests/options/test_equity_expiry_resolution.py:110`, and
  `tests/options/test_gc_monthly_candidates.py:77-79`.
  ⚠️ **The last one is not a miscount, it is a scope finding.** It asserts
  `resolve_option_expiration(10, 6, as_of=2026-08-24) == date(2026, 10, 16)`, the third Friday, four
  lines above asserting the correct OG rule at `:80`; and its own docstring at `:69-70` says that
  reusing `resolve_option_expiration` "would be wrong by 22 days for OGV6". **The test asserts the
  wrong date deliberately, as the contrast that gives the test its point.** So fixing B2 does not
  change an expected value there, it deletes what the test exists to demonstrate. That is a decision
  about the test's purpose and it belongs in the plan, not in a mechanical fixup.
- **A wrong file citation**: the sentence "GC keeps 12:30 CT and the UNADJUSTED third Friday" is at
  `tests/options/test_equity_expiry_resolution.py:98`, not at `test_expiry_walltime.py:98`. Confirmed
  by my own grep.

The other four are harmless and are recorded in the report's §3.5: the 0DTE OI collapse range is 7.9
to 84.1 percent rather than 28.5 to 84.1 (one session's snapshot pairing was outside the tolerance
the design itself states), the 1,222 bn front-block gamma figure is an absolute sum and the body
omitted the word, the mech row counts are off by one per product under a literal reading of "to
20:00 UTC", and 53 ms was 57 ms.

⚠️ **ONE RE-MEASUREMENT FIRED A CHANGE CONDITION RATHER THAN CONFIRMING A NUMBER, and it corrects a
design decision.** Traded gamma on the front block reads 4,740.8 bn at 16:42 ET on 08-28 against
1,222.4 bn at 15:08 ET on 09-04, and 0.0 at 16:54 ET on 08-27, with a maximum 0DTE gamma of 0.9321.
So near expiry the quantity is dominated by the ATM strike's moneyness rather than by traded size,
and after settlement it is a singularity or zero. Two consequences the report states and Q1 as
written does not: **the front-block ratios must read None once the clock passes `front.settles_utc`**,
and if the 20-session baseline shows the gamma ratio's dispersion in the 15:00 to 16:00 ET band is
set by moneyness rather than by session, **`abs_gex_vol_ratio` is dropped and EXPIRY reads volume
only**. Volume is unaffected either way, since it freezes at settlement (1,007,530 at both post-close
snapshots).

✅ **THE ADJUDICATION IS WRITTEN**, `docs/mech-calendar/2026-09-07/adjudication.md`. Thirteen
decisions were settled by both legs independently and are the spine the plan is built on; six
divergences were coding decisions and are ruled there with the reason; **three go to the operator**
and are listed under NEXT. The asymmetry below was carried into it as its own section rather than
resolved by me.

⚠️ **One asymmetry carried into the adjudication, and it is mine rather than either leg's.** Leg B's
§3.3 disagrees with an INSTRUCTION IN MY BRIEF, not with leg A. The brief told both legs the
narrative mode "must not reuse the `mech_override` short-circuit" and that a parallel branch is
needed. Leg A complied. Leg B refused it on a measurement (ten sites branch on the mode string, five
of them membership tests meaning "the directive is canonical") and says so explicitly: *"This is a
design disagreement and no command settles it; it is for the adjudicator."* **So the Q4 split is not
two independent opinions diverging; it is one leg obeying a brief instruction and the other
challenging it.** Weighting them as equal votes would silently launder my own instruction into
evidence for itself. 🔑 **And leg A's objection does not land against what leg B proposed**: it
rejects the location because reusing `mech_override` "prevents the requested call", which is true of
the block's early return at `orchestrator.py:2172-2177`, and leg B does not keep that early return.
Leg A is refuting a design nobody proposed.

✅ **THE PLAN-REVIEW QUESTION IS SETTLED, operator, 2026-09-08:** *"codex may be unavailable now we
can continue without it"*. So the plan gets **one `fable-plan-reviewer` at xhigh**, which was the
recommendation on record, and it is now forced rather than chosen. Two consequences to carry: the
adjudication's operator-facing splits cannot be re-tested against a second model, so they need a
ruling rather than another round; and AGENTS.md's premises-table rule is written assuming two
(*"Both plan reviewers audit the table"*), so a single reviewer adjusts a written convention. The
table itself is unaffected and still binds.

✅ **ALL THREE RULINGS ARE IN, operator, 2026-09-08:** *"1. looks good - lock that in 2. noted -
we'll go with that, 3. i'll go with your recommendations. continue - do not move onto implementation
before pausing"*. Recorded in `tasks/operator-rulings.md` (2026-09-08, with the reasoning) and in
`docs/mech-calendar/2026-09-07/adjudication.md` §4 (against both legs' positions). Each stays MINE
under D298.

1. **The constraint model: NEITHER LEG.** Free prose (leg B) plus value binding (leg A) plus a
   state-claim check and a contradiction check neither leg built. Four categories: **values**
   rendered by code and bound to their subject, the model never typing a digit; **state claims**
   which must match the directive and are checkable with no numeral present; **interpretation**,
   free, and it is the product; **contradiction of the directive**, blocked because the signal path
   stays mech rather than because it is invented.
   ⚠️ **The operator corrected my premise first**, and the correction is the substance: *"statements
   that imply movement fall into analysis not facts"*. I had read *"doesn't invent numbers or
   facts"* as governing *"just interprets"*, accepted leg A's framing of *"Expect a rally"* as
   fact-invention, and nearly bought a grammar that forbids interpretation entirely. **The design I
   was recommending satisfied the prohibition perfectly and delivered none of the purpose.** Leg A's
   OTHER example survives untouched and category 1 is what kills it.
   ⚠️ **Enforceability is uneven and the plan must SAY so.** Categories 1 and 2 are mechanical, 4 is
   mechanical only where the prose declares a lean, and **3 is not enforceable at all, ever**.
2. **Location: leg B's, with leg A's contract.** Inside the override block at
   `orchestrator.py:2172-2205`. Settled by a config grep rather than by either leg: `config.py:362`
   reads `AI_MECH_CANDIDATE_ENABLED requires AI_BRIEF_MODE in {mech, mech_shadow}`, so a fourth mode
   value that misses that line **switches the mech candidate off when the narrative is switched
   on**.
3. **Shadow record: leg A's envelope with the pre-declared target.** Mid-price direction at 30 and
   60 minutes from the first valid market reference, ties and neutral primaries as separate strata.

⛔ **THE OPERATOR'S STOP IS EXPLICIT: no implementation before pausing.** Planning and plan review
are not implementation and proceed. **The pause is after the plan review is adjudicated and before
the first code commit.** Nothing under `src/`, `tests/`, `alembic/`, `config/` or `skills/` is
touched until then, and `config/` and `skills/` are live bind mounts, so an edit there IS a deploy.

⚠️ **THE FABLE PLANNER WAS PAUSED BY THE OPERATOR AND IT DID LEAVE WORK BEHIND. I reported that it
wrote nothing and that was WRONG, because I asserted it without running the check.** It wrote
`tasks/mech-calendar-plan-2026-09-08.md` revision 1 against `1328588c`, carrying working-notes
sections 0.1 (the inherited spine) and 0.2 (what the adjudication settled, kept so nobody
re-proposes it). Both are accurate and are kept.
🔑 **This is exactly the failure the dispatch rule exists to prevent, and the rule already named the
fix: "the one command that shows whether it left anything behind" is an `ls` of the report path.** I
wrote that command into this file's own NEXT block and then did not run it. **It is not resumed** - a
killed agent is re-dispatched fresh, because a resume replays the dead context; but its output on
disk is inherited, which is a different thing.

✅ **THREE INSTRUCTIONS, operator, 2026-09-08 second message**, recorded in full at
`tasks/operator-rulings.md`: the planner is **`opus-planner` at max** (a fable planner already ran on
this tree, so a second adds a repeat rather than a second view); keep the resume log current; and
🔑 **THE IMPLEMENTER IS `muse spark`**, which the operator characterises as not as strong as Opus
high, **not good at complex reasoning**, and fine **if directed well by the plan**.

🔑 **That third one changes what the plan IS.** It is no longer a description of the work, it is the
reasoning already done and written down. No judgement calls survive into it, nothing is derived at
implementation time, the failing test is specified rather than requested, anchors are identifiers
with the exact text to find, anti-goals are stated, and every step carries its verification command
and that command's passing output.

✅ **THE PLANNING LEG IS CLOSED.** `opus-planner` at max was dispatched against `1328588c` and died on
the `claude-opus-5` session limit (HTTP 429, resets 17:00 Africa/Harare) after writing a 63-line
revision-2 skeleton. **Revision 3 was then written by the main session**, which held the deepest
context, and is complete at `7f4f7466`, 991 lines. The structural reason not to simply re-dispatch is
in the plan's section 0.3 and in the STATUS block above: that agent has no shell.

**NEXT:** 🚀 **DISPATCHED, `fable-plan-reviewer` at xhigh, 2026-09-08, RUNNING.** Four facts a resume
cannot re-derive:
- **Report path:** `tasks/mech-calendar-plan-review-2026-09-08.md`
- **Commit it reads:** `7f4f7466`. Its findings cite line numbers against that revision, so resolve a
  citation with `git show 7f4f7466:tasks/mech-calendar-plan-2026-09-08.md`, never by opening the
  working copy, which moves.
- **Scope:** verify the 33-row premises table against the tree with a shell; hunt implementer-facing
  ambiguity on the stated ground that *"a competent engineer would work it out"* is not an acceptable
  resolution of a finding; check the 11-step dependency order; and check four named low-confidence
  points (step 1's blast radius, step 6's uncalibrated threshold, step 10's positive-control argument,
  step 8's `GC FRIDAY` warning). The adjudicated spine was declared **closed to counterproposals**,
  with one escape hatch: an actively unsafe decision goes in a separate section with its failure
  scenario. Returns findings, never edits.
- **Did it leave anything behind:** `ls tasks/mech-calendar-plan-review-2026-09-08.md`

**Then:** adjudicate its findings, apply what survives, and **PAUSE before the first code commit**.
That stop is the operator's and it is still in force: *"do not move onto implementation before
pausing"*.

📌 **HELD, to be applied to the plan in the same pass as the review findings, so the reviewed artifact
stays stable while its reviewer is reading it.** Ledger entry 8.54 (`2a554af0`) supersedes the plan's
P28 and P29 with a much stronger measurement: evaluating the OG termination rule over 1990 to 2070
gives **972 contracts and ZERO Fridays**, Tuesday modal at 43.5%, and Friday excluded by the rule's own
walk-back branch rather than by calendar accident. P28/P29 currently rest on the two terminations in
view and a listing-size ratio that 8.54 retires. Step 8's `GC FRIDAY` warning gets stronger, not
weaker, so nothing in the plan's direction changes; only its evidence does.

⚠️ **CARRY INTO THE PLAN: GC IS CURRENTLY RUNNING ON ZERO OPEN INTEREST, and the cause is
UNRESOLVED.** Measured 2026-09-08 on the live table. GC's latest snapshot has **0 of 1,312 strikes**
with `open_interest > 0`, 0 with `volume > 0`, and `oi_coverage = 0`; ES on its latest has 4,499 of
5,396 with OI (max 269,484). It is **not structural for GC**: over 7 days GC has 97,623 positive-OI
rows, max 5,103. By hour, GC read `oi_coverage` ~0.999 with max OI 5,012 through 2026-09-04 20:00
UTC, then no snapshots over the weekend and Labor Day, then **every snapshot from 2026-09-08 04:00
UTC onward reads 0/0/0** across 16 snapshots and 8 hours.
✅ **THE CONTROL HAS NOW BEEN RUN AND IT DOES NOT REFUTE, so this is a fault rather than a
schedule.** The refuting question was *what does the healthy case return for this same query*, over
the same hours. `oi_coverage` for GC at 04:00-11:00 UTC across 21 days, by day:

| Day | Snapshots | min `oi_coverage` | max |
|---|---|---|---|
| 13 ordinary weekdays, 08-18 to 09-04 | 16-18 each | 0.985 to 1.000 | 0.998 to 1.000 |
| **2026-08-24, Monday after a normal weekend** | 17 | **0.985** | 1.000 |
| 2026-08-21, Friday | 18 | **0.000** | 1.000 |
| **2026-09-08, today** | **16** | **0.000** | **0.000** |

**The post-break explanation is dead:** 2026-08-24 is a Monday morning after a weekend at exactly
these hours and reads 0.985 to 1.000. **The failure mode has precedent and previously self-healed:**
2026-08-21 dipped to 0.000 and recovered inside the same day. Today has not recovered in 16
consecutive snapshots over 8 hours.
⚠️ **What is measured is the OBSERVATION, and the mechanism is a separate claim that is NOT
established.** A provider split is consistent with it - GC is the Rithmic path and ES is CBOE - but
consistent is not measured, and a contract roll or a subscription fault would look the same from
here. That diagnosis needs its own turn and its own `diagnose` Phase 1 probe; it is not folded into
the planning task.
🔑 **The plan requirement holds under BOTH answers**, so it is not gated on resolving this: the
settled design ranks far expiration blocks by **OI share**, and that rule has nothing to work with
whenever `oi_coverage` is 0. It needs an availability gate that makes the fact read unavailable
rather than zero. `oi_coverage` is the system's own diagnostic for this and is already persisted.

✅ **RESOLVED THE SAME DAY: GC SELF-HEALED AT 14:00 UTC**, so the paragraph above is a record of a
window rather than a live outage, and its closing sentence "has not recovered in 16 consecutive
snapshots" expired at 14:00. The zeros ran 04:00 to 13:30. From 14:00 the last three snapshots read
`oi_coverage` **0.989 / 0.988 / 0.987**, `total_gex_oi` 980M / 948M / 896M, and real walls at call
4450 and put 4400, on provider `nats`.

🔑 **Strike level across the recovery boundary is what identifies WHICH field was empty, and it
excludes the greeks and the quote feed.** Both snapshots carry the same 1,312 strikes:

| | 13:30 UTC, dark | 14:00 UTC, healed |
|---|---|---|
| strikes | 1,312 | 1,312 |
| `open_interest > 0` | **0** | 634 |
| `volume > 0` | **0** | 374 |
| `gamma` non-null, non-zero | 1,078 | 1,089 |
| quoted (`bid > 0 or ask > 0`) | 1,312 | 1,312 |
| max `gamma` | 0.0707 | 0.0643 |

So gamma was computed for 1,078 strikes and every strike was quoted, throughout. **Only
`open_interest` and `volume` were zero**, which is exactly the pair `strike_gex` multiplies by, so
every strike's GEX went to zero and the totals and both walls followed. The engine was correct on
empty inputs. A greeks fault or a quote fault would both have shown here and neither did.

✅ **NOTHING FALSE REACHED THE TRADER, and this is the half worth knowing before prioritising.** The
six GC briefs generated inside the dark window (09:00 through 14:00 UTC) match neither `gamma`, `gex`
nor `open interest`; the **15:00 brief is the first of the day to carry `GAMMA`**, and 15:00 is the
first brief written after the 14:00 recovery. The options dimension **dropped out** rather than
printing a confident zero. The literal `0` call and put wall strikes are stored in
`options_snapshots` but did not reach prose.

⚠️ **The 30-day frequency splits into TWO populations and only one of them is a fault**, which is why
a bare count of zero-`oi_coverage` snapshots would have been read wrong in either direction. Fifteen
days carry at least one, and:

- **Benign, ten days: a SINGLE snapshot at 22:00 UTC.** 08-09, 08-12, 08-16, 08-18, 08-20, 08-30,
  08-31, 09-01, 09-02, and one of 08-13's three. 22:00 UTC is 18:00 ET, the CME daily settlement
  break, so OI going momentarily unpublished there is the exchange's own clock and not a defect.
  These are one snapshot each, 2.2% of a full 46-snapshot day.
- **The real fault, two days: an extended morning block that self-heals near the US open.**
  2026-08-21 (Friday), 10 snapshots, 08:58 to 13:28 UTC. 2026-09-08 (Monday, today), 20 snapshots,
  04:00 to 13:30 UTC, 87% of the day so far. Both start in the London morning and both end between
  13:28 and 14:00 UTC, which is 09:30 to 10:00 ET.

**Not a day-of-week effect**, since one is a Friday and one a Monday. **Recurrence is roughly
fortnightly on this sample and the two episodes are not the same length**, 4.5 hours against 9.5, so
neither the interval nor the duration is pinned by two points. ⚠️ **The mechanism is still NOT
established** and this remains an observation: a recovery clustered at the US open is *consistent*
with the exchange republishing OI on the cash open, and consistent is not measured. That diagnosis
keeps its own turn and its own Phase 1 probe.

🔑 **This strengthens the case for the plan's step 6 availability gate rather than weakening it.**
The fault is intermittent, recurring, and lasts hours, so a ranking rule keyed on OI share will meet
a zero again and must degrade to unavailable rather than return a confident zero. It also gives
§3.9's recalibration trigger real data to draw on: the 0.20 gate would have read unavailable through
both episodes and available on every one of the 13 ordinary weekdays measured at 0.985 to 1.000, so
on this sample it separates the two populations cleanly with a wide margin either side.

⚠️ **Those two line counts are CORRECTIONS, and the instrument that produced the wrong ones is the
one this repo's own tooling recommends.** I first reported 269 and 218, from
`(Get-Content $f | Measure-Object -Line).Lines`, which is the `wc -l` equivalent given in the
PowerShell tool description. **It silently drops blank lines.** Measured on three files here:

| File | `(Get-Content $f).Count` | `Measure-Object -Line` | Undercount |
|---|---|---|---|
| `design-codex.md` | **377** | 269 | 108 |
| `fable-partial-ratelimited-2026-09-07.md` | **263** | 218 | 45 |
| `briefs/design-council-brief.md` | **371** | 289 | 82 |

The difference is exactly the blank-line count in each file, because `Measure-Object -Line` counts
lines *within* each piped string and an empty string contains none. On prose, where about a quarter
of lines are blank, it under-reports by a quarter. 🔑 **It never errors and always returns a
plausible number**, which is the same silent-wrong-answer shape as the ruff `--no-cache` trap and the
Bash no-op: nothing about the output says it is wrong. **Use `(Get-Content $f).Count`.** Leg A's own
artifact check independently reported 377 for its report, which is what exposed this.

⛔ **Leg B's first dispatch was killed by a rate limit, and it was RE-DISPATCHED FRESH rather than
resumed**, per `resume-a-dead-agent-or-dispatch-fresh`: a resume replays the dead context and its
retries get less likely, not more. The partial is preserved at
`docs/mech-calendar/2026-09-07/dead-legs/fable-partial-ratelimited-2026-09-07.md` and is **not** an
input to anything. It was moved out of `design-*.md` before the fresh dispatch so a glob cannot
reach it.

🔑 **The re-dispatch needed a blindness clause the first one did not, and this is the part to carry
forward if any leg ever has to be re-run.** At the first dispatch neither report existed, so
"do not look for the other leg's output" was enough. By the re-dispatch, leg A's finished 71KB
report was sitting in the same directory under a guessable name. So the fresh brief names
`design-codex.md` and the `dead-legs/` directory explicitly and forbids reading any `design-*` file
but its own. **A council leg re-run after its partner has landed is not blind by default; it has to
be made blind on purpose.**

### Leg A landed: what it decided, and the two claims I checked myself

It answers all six questions, overturns **none** of the 18 settled findings, and raises three scope
qualifications. **Two of its claims are load-bearing enough that I verified them against source
rather than accepting the label**, which is the same discipline that caught two of leg 4's errors.

1. ✅ **CONFIRMED, and it is a real defect in my brief.** Leg A's disagreement 3 says the reading map
   points at the wrong module for `MarketHoursSpec`. It does:
   `briefs/design-council-brief.md:300` names `src/booksmart/products/profiles.py`, and
   `grep "class MarketHoursSpec" src/` returns **exactly one** hit,
   `src/booksmart/products/base.py:21`. AGENTS.md had it right and my brief did not.
   ⚠️ **NOT fixed while leg B is in flight, deliberately.** Patching the brief mid-council would give
   leg B better input than leg A had, and any disagreement between them would then be partly an
   artifact of the input differing rather than of the models differing. Leg A self-corrected in one
   grep, so the cost of leaving it is one probe. **Fix `:300` the moment leg B lands.**
2. ✅ **CONFIRMED, and this is the finding that makes Q4 more than a parameter change.**
   `brief_producer` is derived from the text provider at `orchestrator.py:2743-2745`
   (`if brief_result.provider == "mech" and not directive_repaired`), and the mech candidate gate
   consumes it at `:1379` (`mech_produced = self._mech_candidate_enabled and brief_producer ==
   "mech"`). So a narrative mode whose provider is a real LLM would fail that gate and its candidate
   would be dropped, however correct the directive underneath. **Adding the mode to the startup
   validator alone would ship a silently non-emitting product.** Provenance has to be plumbed
   explicitly, which is exactly what leg A's Q4 decides.

⚠️ **Leg A ran with NO database access.** Its sanctioned catalog probe returned
`permission denied while trying to connect to the docker API at npipe:////./pipe/docker_engine`. It
handled that correctly, stating what a healthy catalog query returns and refusing to represent any
database claim as measured, but it means **every one of its `observed` rows is attributed to the
prior legs' samples and none is a re-measurement.** Its two `measured` rows of substance are an
isolated AST execution of the OG fallback (2026-09-18 and 2026-10-16, confirming B2's defect
arithmetic without claiming a trader ever saw either date) and its own artifact check. Whether leg B
gets database access is therefore worth reading as a difference in what the two legs could see, not
only in what they concluded.

- **Scope given to both, identical:** the brief at
  `docs/mech-calendar/2026-09-07/briefs/design-council-brief.md`, passed BY REFERENCE, plus that
  leg's own report path and nothing else. Neither is told the other exists or where it writes.
- **The one command that shows whether either left anything behind:**
  `ls docs/mech-calendar/2026-09-07/design-*.md`. A report is finished when its STATUS block reads
  `STATUS: complete`; a file that stops earlier is a dead leg, and per
  `resume-a-dead-agent-or-dispatch-fresh` it is **re-dispatched fresh, never resumed**.
- **`xhigh` was verified as a real Codex tier before dispatch**, not assumed:
  `~/.codex/models_cache.json:25-27` lists it for `gpt-6-astra` on a six-rung ladder
  `low / medium / high / xhigh / max / ultra`. The memory note *"`ultra` IS the ceiling, above
  `max`"* is consistent with that and does not exclude `xhigh`.
- **Opus 5 at max is OFF this council**, on the operator's instruction above, which supersedes the
  2026-09-06 ruling's leg A for this council only. Everything downstream of the council is unchanged.

⚠️ **The two legs report through different harnesses, so they fail differently.** The Fable leg
returns through a task notification. The Codex leg is a background shell process whose exit is the
only signal, and its stdout is the transcript rather than the deliverable; the deliverable is the
file. **Judge the Codex leg by the file, never by its stdout summary.**

✅ **The council brief is `docs/mech-calendar/2026-09-07/briefs/design-council-brief.md`, `d6748fea`,
371 lines.** It replaces the scope sketched in this file before any leg reported. Shape follows
`tasks/signal-design-brief-2026-09-06.md`, which is the working precedent for a blind two-leg design
council here.

What it does, so a cold reader does not rewrite it: it moves 18 findings into a settled list the
council may attack only with a command and its output, states the four blockers separately, gives a
reading map in place of the five reports (about 340KB, which is why an unguided council would burn
its context on settled questions), and puts six design questions. **Leg 5 removed the tenor weighting
from that list and the scope choice it displaced took its place**, whole chain against front
expiration only, which moves the day ranking three to six times as much as any discounting does.

**Disagreements go to the operator rather than being averaged**, since the rule set is text a trader
reads. That is the one adjudication rule that survives the model substitution.

Then `opus-planner` at max writes section 4 with a Premises table, then `fable-plan-reviewer` plus a
Codex `gpt-6-astra` leg review it, then Opus implementers build it red before green at `high`, rising
to `xhigh` on anything touching the live emission path.

Two things to write once the other session commits its ledger entry 8.53, which is uncommitted in the
working tree right now and must not be swept into a path-scoped commit of mine: **the gold
mid-week entry, as 8.54**, narrowed by leg 5 from leg 3's five terminations to the full sample. The
narrowing matters and the entry should carry it: GC's weeklies are uniform across weekdays, and only
its **two monthly terminations** are mid-week, a Tuesday and a Thursday, at 5 to 7 times its largest
weekly. So gold is identified by size or by the COMEX calendar rule, never by weekday. Leg 3's
finding that gold's expiry days are *quieter* (0.86 volume, 0.74 range) stands beside it and is not
contradicted.

⚠️ **The composition changed twice and the second change is the operator's, so do not "restore" the
first.** The 2026-09-06 ruling set Opus 5 at max plus `fable-designer` at xhigh. A Codex substitution
was recommended while the Fable budget was exhausted, then withdrawn when Fable came back, and this
block said so. **On 2026-09-07 the operator instructed the substitution directly**, so leg A is Codex
`gpt-6-astra` at xhigh and Opus is off this council. The blindness, the brief and the adjudication
rule are untouched.

The design phase is otherwise as the
2026-09-06 ruling prescribes: a two-leg blind DESIGN council on the design questions alone (which
calendar facts, which rules and their effect on the directive, where gamma per expiration is
computed, how the narrative-only mode is delivered and parsed, what the shadow field records), same
brief, neither leg reading the other. Disagreements go to the operator, since the rule set is text a
trader reads. Then one `opus-planner` run at max writes section 4 of this file with a Premises table, then
`fable-plan-reviewer` plus a Codex `gpt-6-astra` leg review it, then Opus implementers build it,
red before green, at `high`, rising to `xhigh` on anything that touches the live emission path.
The `.gitignore` negation `!docs/mech-calendar/` is in, before the legs started.
**DECIDED:**
- The deterministic half is mech's: days to each expiry, opex and quad-witch flags, month and
  quarter end, weekday, session and minutes to the RTH close, and gamma expiring per tenor. It is
  computed, not inferred by a model, so it is consistent across briefs.
- The LLM's half is a narrative-only mode: it receives the mech directive and the calendar facts as
  fixed inputs and writes prose. It invents no number and changes no directive field. Its proposed
  adjustments, if any, are recorded as a shadow field from the first day so a bounded-directive mode
  can be measured later without a second build.
- `mech_shadow` is not the answer: the trader would read a bias the system does not trade, and it
  is the bias DE-59 measured as worse than mech.
- The signal path stays mech. The prompt-refresh batches run as a separate stream after this plan
  is written; `market_macro.md`'s Contract-1 paragraphs are rewritten for narrative-only.
- Read-only until the plan is reviewed. No edits under `src/`, `skills/` or `config/` by the legs.
**OPEN:**
- ⛔ **CLOSED WRONG, and leg 5 measured the correction. Do not build on the version of this bullet
  that stood from leg 1 until 2026-09-07.** It read: *"ES and NQ do carry a 0DTE expiration on every
  weekday, and GC carries 11 distinct expirations with no same-day expiry every weekday ... For GC
  the binary form still discriminates. The two products get separately written calendar rules."*
  **The first clause is right and everything after it is wrong.** GC carries a same-day expiration on
  **92.9 percent** of weekdays measured before its 17:30 UTC termination (leg 5 section 5.1), so the
  binary form is as uninformative for gold as for the index products. The original reading came from
  a snapshot taken **after** GC's options had terminated, where the same-day bucket is legitimately
  gone; leg 5 caught it by running the healthy-case control the absence rule requires.
  **What survives:** "options expire today" must be COMPARATIVE for all three products, today's
  expiring notional against a trailing typical day.
  **What is reversed:** the two-rule split. All three carry about four expirations inside the next
  five days (ES 4.07, NQ 4.07, GC 3.66) and something expiring today or tomorrow, so the near horizon
  a calendar rule acts on is the same shape. **One rule with per-product thresholds**, which is how
  `config/templates/{gc,es,nq}-*.yaml` is already structured. What differs is the level of the 0DTE
  share (0.75 ES, 0.85 NQ, 0.36 GC) and the monthly-to-weekly ratio, and those are numbers a shared
  rule carries per product rather than a reason to write the logic twice.
  🔑 **The lesson, since this is the second time in this task a leg-4 fact fell to a clock:** an
  options chain read after its own termination reports a structural absence that is really a time of
  day. Both refuted facts, 15 here and the 0DTE OI share in leg 5 section 2.5, are the same error.
- **The one measurement leg 4 could not run, and it gates its own highest-value recommendation:**
  confirm that a third-Friday payload actually contains BOTH roots (the AM-settled standard monthly
  as well as the PM-settled weekly), rather than the weeklies alone. Leg 1's every-weekday 0DTE
  finding proves the `SPXW` class is present; the standard monthly is unconfirmed. Group one
  third-Friday snapshot's strikes by symbol prefix. **If only one root appears, the settlement-flag
  rule is moot and most of leg 4 section 4 falls with it.** Not runnable from history, because
  `options_strike_data` has no `symbol` column; it needs a live or captured payload.
- **Whether the AM/PM collapse at `cboe_feed.py:372-374` changes an emitted number**, and whether
  the surviving third-Friday fallback (`resolve_option_expiration`, `_discover_expirations`) is
  reached on any live path that feeds a brief. Both are measurements for the plan. Leg 4 asserts
  the fallback IS live-reachable at `config.py:204` and `uoa/adv_fetcher.py:458`; that citation is
  read but the reachability is not yet traced to an emission.
- ✅ **CLOSED by leg 5 section 5.3: yes, the OG monthly is readable off the chain, by SIZE.** Of GC's
  73 distinct expirations, two dominate completely: 2026-07-28 peaked at 56,174 open interest and
  $23.4bn, 2026-09-24 at 70,395 and $31.7bn, while every other GC expiration peaked between 252 and
  10,771. That is a 5 to 7 times separation from the largest weekly, which is wide enough to identify
  the monthly without computing the COMEX fourth-to-last-business-day rule. **Identify it by size or
  by the calendar rule, never by weekday**, since GC's weeklies cover every weekday uniformly. The
  exchange rule is still worth carrying as a cross-check, not as the primary path.
- How the narrative-only mode is delivered: a new `brief_mode` value, or a flag beside `mech`. The
  planner decides after the code map shows how `mech` delivers the digest today.
- What the feed-age item (findings A6) needs, which is a separate plan and is not folded in here.

## 1. Premises

| claim | label | evidence | date |
|---|---|---|---|
| The mech synthesizer has no clock input of any kind | measured | `SynthInputs` fields at `mech_directive.py:246-282`: fusion, findings, price and value area, events, options regime with two walls, `value_reject_active`, `calendar_next`, three ladder trends; `grep -in "opex\|expir\|weekday\|day_of_week\|hour_of_day\|dte" src/booksmart/ai/mech_*.py` returns nothing | 2026-09-07 |
| `total_gex_weighted` is a byte-identical copy of `total_gex`, so no tenor weighting exists anywhere in the system | measured | `grep -n "total_gex_weighted" src/booksmart/options/`: `engine.py:325` is `"total_gex": snapshot.get("total_gex", 0.0)` and `:326` is `"total_gex_weighted": snapshot.get("total_gex", 0.0)`. Verified by me on the identifier, not taken from leg 5 | 2026-09-07 |
| The "weighted" in that column name means the OI-versus-volume choice, not tenor | measured | `engine.py:69` `DTE_VOLUME_PREFERRED_MAX: int = 1`, comment `DTE<=1 weights by volume (OI is structurally stale)`; branch at `engine.py:507-510`; `repository.py:105-112` says the same in prose | 2026-09-07 |
| Leg 4 fact 12, prefer `gex_vol` on the front expiration, is already implemented at chain level | mechanism, from the two rows above | Same grep. This is an inference from the measured branch, not a separate measurement, and it is labelled accordingly | 2026-09-07 |
| The 1/sqrt(T) tenor weighting does not change which days rank heavy | measured | Leg 5 section 3.3, Spearman rho 0.930 ES / 0.949 NQ / 0.906 GC over 29 / 27 / 47 retained days; mean rank shift 1.93 / 2.11 / 4.28 places. NOT re-verified by me: it is a 12.3M-row aggregate and re-running it is a leg, not a check | 2026-09-07 |
| The gamma ratio the weighting models is nonetheless real on our chains | measured | Leg 5 section 3.2, DTE1/DTE30 median gamma ratio 5.11 ES and 5.80 NQ against 1/sqrt(T)'s predicted 5.48. So the rule is rejected as a day-ranking device, not as arithmetic | 2026-09-07 |
| The "~60% of SPX volume is 0DTE" sentence is in TWO prompt files, not one | measured | `grep -n "0DTE" skills/` returns the identical sentence at `skills/es/market_macro.md:868` and `skills/es/trader_expert.md:1041`. My own grep. **This corrects what I told the operator**, which named only the first | 2026-09-07 |
| Our own median 0DTE share of chain VOLUME is 0.751 ES and 0.848 NQ | measured | Leg 5 section 2.1, per-day share on the representative snapshot; hourly control in 2.2 shows 0.741 to 0.779 across the cash session, which rules out poll timing | 2026-09-07 |
| That the prompt's number is therefore wrong | observed | It understates ES by 15 points on OUR chain. It is not established that our CBOE chain field matches the consolidated tape the published figure is drawn from, so this is a disagreement with our data rather than a proven error. Leg 5 section 8 states the same bound | 2026-09-07 |
| `skills/es/options_flow.md:86`'s "SPX lists M/W/F + daily expiries" is refuted | measured | Leg 5 section 7.1, expirations by weekday: ES 12/13/13/12/13, NQ 11/12/13/12/13, GC 14/16/14/15/14 over 63 / 61 / 73 distinct expirations. The prompt line itself confirmed present by my own grep | 2026-09-07 |
| GC carries a same-day expiration on 92.9 percent of weekdays before its 17:30 UTC termination, refuting leg 4 fact 15 | measured | Leg 5 section 5.1, 52 of 56 GC weekdays. The healthy-case control is stated: a Monday-to-Friday weekly family should show close to 100 percent. The 21 to 47 percent that produced the original claim is a post-termination artifact | 2026-09-07 |
| The two-product rule split that OPEN bullet 1 recorded is therefore reversed | mechanism, from the row above | One rule with per-product thresholds. Near-horizon cadence is 4.07 / 4.07 / 3.66 expirations in the next five days (leg 5 section 5.2), so the shape a calendar rule acts on is shared | 2026-09-07 |
| The 0DTE share of OPEN INTEREST is unusable as a rule input | measured | Leg 5 section 2.5, paired snapshots joined on the ladder grid: retained-strike OI changes 0.0 percent on both mean and median, so the 6.4 percent at 14:30 against 3.5 percent at 19:00 is vendor strike trimming, not position change | 2026-09-07 |
| `oi_change_1d` and `vol_change_20m` are NULL on all 12,293,150 strike rows | measured | Leg 5 section 6.4. Consistent with the strike-drift finding in 6.1 rather than a defect to raise, since populating them by joining on `strike` would produce garbage on ES and NQ | 2026-09-07 |
| Leg 5's report is complete rather than truncated | measured | `git show --stat 5f46490b` gives 983 insertions on the one path, and the file ends with the required `## What a rule may claim` section | 2026-09-07 |
| Its only time awareness is one rule on the nearest economic event | measured | `mech_directive.py:1062-1072`: a CAUTION line when `calendar_next.minutes_until <= 60`; `mech_inputs.py:299-320` binds the nearest `ctx['calendar']` entry | 2026-09-07 |
| Its only options awareness is the regime sign and two strikes | measured | `SynthInputs.options_regime`, `call_wall`, `put_wall`; rules at `mech_directive.py:406` (archetype D, MOMENTUM) and `:538-540` (R5, MEAN_REVERSION) | 2026-09-07 |
| The options engine already computes five overlapping expiry views with a hedging dict each | measured | `engine.py:995-1052`: `0dte`, `1dte`, `weekly`, `monthly`, `all`, each with `snapshot`, `hedging`, `quote_count`; `_bucket_dte` at `:979-988` is a calendar-date diff | 2026-09-07 |
| The engine has per-quote expirations and a DTE weight rule, but no per-expiration GEX total is exposed | observed | `engine.py:461-510` accumulates by strike across expirations; `:437` says GC lists overlapping weekly and monthly. Whether a per-expiration total exists anywhere is for the code-map leg | 2026-09-07 |
| ~~The LLM prompt renders no date and no weekday~~ **REFUTED 2026-09-07 by the code-map leg.** It renders both | measured | `prompt_builder.py:2007` is `f"- session_now: {session}, {timestamp} UTC, day={day}"` inside `<frame>`; `day` comes from `derived["day_of_week"]` at `:1995`, set by `context_engine.py:460` as `now.strftime("%A")`. My grep missed it because the value is a dict lookup at the render site, not a `strftime` call | 2026-09-07 |
| So what the LLM lacks is not the weekday but its MEANING, and every derived fact around it | observed | The frame carries weekday plus a UTC timestamp and nothing else temporal: no DTE, no opex proximity, no month or quarter end, no minutes to the RTH close, and no statement of what any of them implies. This narrows part 1 of the scope: the calendar module supplies derived facts and their semantics, not the raw weekday | 2026-09-07 |
| The correct COMEX gold option termination rule is ALREADY implemented, and it is not the third Friday | measured | `core/contract_calendar.py:547` `calculate_option_expiry`: 4th-to-last business day of the month PRIOR to the contract month, walking back one business day off a Friday. `tests/options/test_gc_monthly_candidates.py:42-102` pins OGQ6 2026-07-28, OGU6 2026-08-26, OGV6 2026-09-24, OGZ6 2026-11-24. Selection calls it at `products/base.py:298` | 2026-09-07 |
| A separate third-Friday approximation survives beside it and is 22 days out for OGV6 | measured | `options/feeds/config.py:135` `resolve_option_expiration` returns `get_third_friday`; `nats_options_feed.py:1922` `_discover_expirations` calls `get_third_friday` directly. The 22 days is `contract_calendar.py:558-559`'s own measurement against OGV6 | 2026-09-07 |
| Therefore a calendar module computes GC option DTE from `calculate_option_expiry` and never from `resolve_option_expiration` | mechanism | Follows from the two rows above. **Whether the surviving fallback is still live-reachable is OPEN and is not asserted here in either direction**; `engine._bucket_dte` takes an expiration as an argument rather than deriving one, so which value reaches it is a separate question for the plan | 2026-09-07 |
| `MarketHoursSpec` does not carry the narrow RTH hours a session rule would need | measured | `products/base.py:21-41`: the fields are `tz`, `open`, `close`, `daily_break`, `holidays`, `holiday_names`, `extra_breaks`. Those describe the near-24-hour Globex session and its maintenance break, which is what `is_open` at `:50` tests. There is no cash-session field | 2026-09-07 |
| And two of the three RTH sites the leg named are PROSE, not a usable value, which makes this worse rather than better | measured | `prompt_builder.py:134` and `:142` hold "09:30-16:00 ET" inside `_ES_SVI_SESSION_NOTE` and `_NQ_SVI_SESSION_NOTE`, which are English sentences in a skill note. So the prompt builder cannot compute minutes-to-the-RTH-close at all; it can only tell the model the window in words. A minutes-to-close fact is therefore new computation, not a read of something that exists | 2026-09-07 |
| `holidays` covers the 2026 calendar year only | measured | `products/base.py:34-38`: the field is the `CME_HOLIDAYS_2026` table, shared by all three products, and its own comment says a multi-year run must extend it. A calendar module that walks business days across the 2026/2027 boundary inherits this limit | 2026-09-07 |
| The ES and NQ options this system ingests are CBOE index chains, so the expiration calendar that governs OUR data is SPX and NDX, not CME ES and NQ | measured | `es.py:87` `endpoint_path="delayed_quotes/options/_SPX.json"`, `nq.py:85` the `_NDX` equivalent; `config.py:35` names the translation. Raised by the leg-2 research; the task brief had asked only about the CME families | 2026-09-07 |
| That is probably the RIGHT calendar rather than a defect, and leg 4 is what settles it | observed | SPX is the larger gamma pool for the S&P complex, so a dealer hedging flow that moves ES futures is more likely anchored to the SPX expiration than to the CME ES one. This is a plausible reading, not a measured claim, and it is exactly the kind of assertion leg 4 exists to source | 2026-09-07 |
| On the third Friday the AM-settled and PM-settled classes are INDISTINGUISHABLE to the feed, and that is the day the operator cares most about | measured | `cboe_feed.py:372-374` `_is_weekly` is `expiry_date != get_third_friday(...)`, a date comparison and nothing else. Both the AM-settled standard monthly and the PM-settled third-Friday weekly carry that same date, so both classify as monthly | 2026-09-07 |
| The information needed to separate them is present in the data and discarded by the parser | measured | The class lives in the OSI root prefix, and both parsers skip it: `_EXPIRY_RE` is `(\d{6})([CP])` and `_STRIKE_RE` is `\d[A-Z](\d+)\d\d\d` (`cboe_feed.py:56-57`), each applied with `.search()`, so the root before the date is never captured. A prefix test on the same string recovers it | 2026-09-07 |
| Why this matters to the rule set rather than only to the data | mechanism | An AM-settled contract's gamma is gone at the opening print; a PM-settled one holds gamma into the close. Pooling them makes "gamma expiring today" wrong in a direction that changes on opex day itself, which is the single day a calendar rule is most likely to fire | 2026-09-07 |
| The four brief modes are `llm`, `shadow`, `mech_shadow`, `mech`; none is narrative-only | measured | `config.py:338` | 2026-09-07 |
| The mech candidate refuses to run under `llm` or `shadow` | mechanism | `config.py:360-370`, `_validate_mech_combination` | 2026-09-07 |
| Today: brief `mech`, specialists `false`, mech candidate `true`, VALUE_REJECT `true`, all three products | measured | `docker inspect <c> --format '{{range .Config.Env}}{{println .}}{{end}}' \| Select-String` on `booksmart-booksmart-1`, `-es-1`, `-nq-1` after the operator restarted Docker | 2026-09-07 |
| The economic calendar is Forex Factory, high-impact, USD/EUR/GBP/JPY, four hours ahead | measured | `news/calendar.py:22-40`; `context_engine.py:244` `get_upcoming(hours=4)` | 2026-09-07 |
| The session model is four UTC-fixed sessions | measured | `killzones/scheduler.py:124`, `:130-141` | 2026-09-07 |
| Hour of day swings a fixed-distance travel probability from 0 to 100% between adjacent hours on this tape | measured | ledger 8.21, `docs/market-dynamics-ledger.md:5383` | standing |
| The project's "weekly context" resource is a course document, not a measurement | observed | `docs/trader-manual/sources/cpc/04-context-weekly.md`: a day-of-week reversal flowchart, Friday flattening, month and quarter-end rebalancing, gold central-bank month-end buying; no data | 2026-09-07 |
| The timing study measured hour-of-day on our bars and found the killzone multipliers inverted | measured | `docs/trader-manual/findings/timing-study-2026-08-04.md` sections 0 to 2; `source='history'` only, coverage 24 to 45% of clock minutes. ⚠️ **This row said "end-labelled bars" and that half is REFUTED**: bars are start-labelled, measured twice, and the study's control 2 is corrected in place. Its conclusions stand. ⚠️ **2026-09-11: that refutation is itself wrong about the study.** "End-labelled" was true of `minute_bars` when the study ran; migration 0037 re-based every row onto the opening edge on 2026-08-20 (D303), so today's table is start-labelled and the study read its own table correctly. Measured on the archive `minute_bars_pre0037`, recorded in ledger 3.25 and 8.51 | standing, labelling corrected 2026-09-07 and re-dated to migration 0037 on 2026-09-11 |
| ⛔ The course document's Friday claim is REFUTED on our own tape, and it was the claim closest to becoming a rule | measured | Leg 3, `tape-calendar-effects.md` sections 1.2 to 1.6, ledger 8.49. Friday RTH range on GC is 1.03, not the 0.6 to 0.8 of Wednesday the course states. ES and NQ do run a full-session deficit (0.83, 0.81) but it is entirely overnight, so a rule written from the course text would suppress the cash session on evidence about Globex | 2026-09-07 |
| What survives on Friday is narrower and partly gold-specific | measured | Overnight and closing bands 10 to 18% below normal on all three products, mean and median agreeing; GC alone busier in the first cash hour (1.20 volume, 1.12 range) where ES is 0.91 and NQ 0.98; GC within-session tilt +0.34 at t = 2.6, split-half stable over 17 Fridays. Ledger 8.49 | 2026-09-07 |
| ⛔ GC expiry days are QUIETER, which inverts the intuition a rule would have encoded | measured | 0.86 volume, 0.74 daily range, surviving the hour control. Ledger 8.50 | 2026-09-07 |
| The usable sample is far smaller than this task assumed, and that governs what any rule may claim | measured | 89 GC, 37 ES and 39 NQ sessions after filtering, giving 17 GC Fridays and 7 on each index product, and 4 GC expiries against 3 on each index product. The brief had assumed roughly 30 Fridays and 7 expiries per product. ES and NQ draw their 7 from the same dates, so their agreement is one sample and not two. `tape-calendar-effects.md` section 0.6 | 2026-09-07 |
| Three calendar effects cannot be measured on this sample at all, and that is an absence of SAMPLE rather than of effect | observed | Quarter end (1 per product), the day after monthly expiry (1 usable session, one candidate being Juneteenth and another falling in a July data hole), and quad witch as distinct from an ordinary expiry (1 date, which is also the quarterly roll). Month end is unmeasured in either direction once a sample-boundary artifact is removed. Ledger 8.50 | 2026-09-07 |
| On this tape a mean without its median beside it is not a finding | mechanism | Two apparent effects died on it: the Wednesday closing spike reads 1.27 to 1.42 on the mean and 0.85 to 0.97 on the median and is one date firing on all three products, and GC's Friday midday elevation is 1.121 on the mean against 0.961 on the median. This binds how any later measurement in this task is reported | 2026-09-07 |
| The AM/PM settlement root arrives in the payload and survives into memory | measured | `OptionQuote.symbol` at `options/types.py:29`, populated at `cboe_feed.py:277` from `leg["symbol"]`, the raw vendor OSI string. ⚠️ Leg 4 calls the class `OptionStrike`; it is `OptionQuote` | 2026-09-07 |
| It is then discarded twice, so nothing downstream can see it | measured | The gflows regexes at `cboe_feed.py:56-57` capture only date, type and strike; `options_strike_data` (`booksmart_data_models.py:459`) has no `symbol` column, and the three `symbol` columns at `:420`, `:565` and `:616` belong to other tables | 2026-09-07 |
| Therefore the settlement flag is recoverable LIVE with no feed, vendor or schema change, and is NOT recoverable from history | mechanism | Follows from the two rows above: the string is in memory at the point the regexes run, so a prefix test needs no new input; nothing persists it, so no stored row can be re-read for it | 2026-09-07 |
| ⛔ BLOCKER: the holiday table covers 2026 only, so a date-computing rule becomes wrong on 2027-01-01 with no error | measured | `CME_HOLIDAYS_2026` is what all three products pass as `holidays=` (`products/gc.py:61`, `es.py:78`, `nq.py:76`); `products/base.py:34` records that it is concrete 2026 dates | 2026-09-07 |
| ⛔ BLOCKER: the two hardcoded RTH windows disagree by fifteen minutes, and there is no authoritative source to prefer | measured | `cboe_feed.py:63-64` closes 16:15; `research/signal_capture.py:34-35` closes 16:00; `prompt_builder.py:134` and `:142` carry a third as English prose. `MarketHoursSpec` has no cash-session field | 2026-09-07 |
| Leg 3's best finding cannot become a rule until that is resolved | mechanism | The finding is that the equity-index Friday deficit is entirely overnight rather than in the cash session, which is a claim ABOUT the RTH boundary. A rule scoped to a session the system defines three different ways is not deterministic | 2026-09-07 |
| For ES and NQ, "options expire today" is true every weekday and therefore carries no information | measured | Leg 1's per-expiration measurement, carried as leg 4 fact 14. GC is the opposite case at 11 distinct expirations with no daily expiry, fact 15 | 2026-09-07 |
| ⛔ The published opex-week return literature does not support a rule, because two peer-reviewed results disagree on SIGN | observed | Leg 4 section 3 and fact 9. It is also the claim class McLean and Pontiff haircut 58% post-publication, and it sits in Sullivan, Timmermann and White's data-snooping category. This is a SUPPRESSION, not a gap to fill | 2026-09-07 |
| ⛔ A pin-to-strike rule built on our chain is possibly SIGN-INVERTED | observed | Golez and Jackwerth find S&P 500 futures pin toward the futures-option strike and are pushed AWAY from the index-option strike, and the index chain is the one we hold. One paper, 1990 to 2008. Leg 4 fact 6 | 2026-09-07 |
| ⚠️ Leg 3's `pin_own` must NOT be read as confirming the pinning literature | mechanism | `pin_own` measures closeness of the close to the day's own range midpoint, which is a quiet-day statistic. Pinning means closeness to a STRIKE. Leg 4 flags this as the one apparent agreement between our tape and the record that is a trap | 2026-09-07 |
| For ES the CBOE index chain is the right pool and not merely a different one; for NQ this is undetermined | observed | SPX option notional runs 6 to 7x the ES option pool and about 10x on 0DTE, from Cboe's share split cross-checked against CME contract counts and the two multipliers, two sources with opposing incentives landing within 12%. Our contracts are CBOE contracts, which also settles the calendar question leg 2 deferred. No Nasdaq equivalent exists in public after four searches, and leg 4 declines to transfer the S&P ratio | 2026-09-07 |
| Dealer positioning SIGN is structurally unobservable, so every GEX number substitutes an assumption for it | mechanism | Visible only to clearing members. Leg 4 fact 16. Binding consequence: a GEX-derived regime is stated as a computed quantity under a named assumption, never as an observed fact | 2026-09-07 |
| GC has no charm at all, and ES and NQ have it only chain-level | measured | The WP7c guard at `options/engine.py:938-944` carries `net_charm`, `net_vanna` and `zero_delta` only when the snapshot produced them; the Rithmic snapshot never does. For ES and NQ the value is call minus put at spot, not per-expiration | 2026-09-07 |

## 2. Scope

Three parts, in dependency order.

1. **A calendar module** that produces, per product and per pipeline tick, the deterministic
   facts: weekday, session, minutes to the RTH open and close, days to the next weekly, monthly and
   quarterly expiry read off the chain where possible, opex-day and quad-witch-week flags, month-end
   and quarter-end windows, and the gamma expiring per tenor (GEX by expiration as a share of the
   total, with DTE). It reads the exchange calendar off `products.MarketHoursSpec` and the chain off
   the options engine; it carries no second copy of either.
2. **Mech rules** where a fact is deterministic and the evidence supports one, in the shape of the
   existing calendar CAUTION: for example an ES or NQ opex-afternoon pin-risk caution, a
   post-opex un-pinning note, a quarter-end-week pattern caveat. Which rules, and with what effect on
   the directive, is the planner's call on the research and tape legs' evidence; a rule with no
   evidence behind it is not written.
3. **A narrative-only LLM brief mode** that renders the directive and the calendar facts as fixed
   inputs and asks for interpretation only, with a contract that forbids new numbers and directive
   changes, a parser that rejects violations, and a shadow field for the model's proposed
   adjustments.

Out of scope here: the feed-age item (its own plan), the prompt-refresh batches (their own stream,
after this plan), and any change to signal geometry.

## 3. The legs

| leg | scope | report |
|---|---|---|
| research | sourced evidence on gamma expiring by DTE and hedging pressure, the expiration calendars, day-of-week and month-end effects; each claim labelled by source class; a table of fact → candidate rule → inputs → confidence | `research.md` |
| code-map | what exists and where a calendar module plugs in; brief-mode dispatch; DB measurement of the persisted chains per expiration | `code-map.md` |
| tape | day-of-week, month-end and opex-day effects on our own bars, with the timing study's controls | `tape-calendar-effects.md` |

### 3.1 Resume procedure, for a cold reader after an interruption

The three legs run in the background of a session and die with it. Nothing about them survives
except what is on disk, so the record is the three files under
`docs/mech-calendar/2026-09-07/briefs/`, each holding the prompt verbatim and the marker that says
the report is finished. To resume:

1. `ls docs/mech-calendar/2026-09-07/` and open each report that exists. A report is finished when
   it ends with the closing section its brief names: the final source table and a "not found" list
   for `research.md`, a `## Design constraints` section for `code-map.md`, the verdict table and the
   what-a-rule-can-say section for `tape-calendar-effects.md`.
2. A report that is absent or stops short is re-dispatched fresh from its brief file, on Opus,
   `general-purpose`. Do not resume a dead agent: a resume replays the context that killed it.
   Delete or rename the partial file first so the new leg does not read its own predecessor.
3. A finished report is committed path-scoped the moment it is found, before anything else, so a
   second interruption cannot lose it.
4. Then continue at NEXT in the STATUS block, which names the design council as the next step.

## 4. Plan

Written by the planner after the legs land.

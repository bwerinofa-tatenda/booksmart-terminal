# In-flight plans that change what Tower shows, 2026-09-25

## STATUS

- **STATUS:** done. Read-only sweep; this file is the only one written, and the Tower session
  committed it.
- **LAST UPDATED:** 2026-09-25, session 338c365c sub-agent (sweep leg), at HEAD `1e2a84dc`.
- **Reading:** started at HEAD `1e27e6dd` (`docs(strategies): add the strategy library`). Every
  `file:line` below resolves against that commit with `git show 1e27e6dd:<path>`, except the
  2026-09-25 ruling at `1e2a84dc` (see the note under Method) and files that are uncommitted in the
  working tree, which are marked as such.
- **DONE:** orientation read (`tasks/tower-design-2026-09-11.md` sections 1.5, 4, 5;
  `tasks/tower-autodesk-2026-09-23.md` section 2); the STATUS grep over `tasks/*.md`; deployment
  state re-measured (section 1); `docs/work-inventory.md` D580 to D599 and DE-60 to DE-77;
  `tasks/operator-rulings.md` from 2026-09-10 (section 2); the in-flight entries 3.1 to 3.21
  (section 3); what changes no Tower page (section 4); the ranking, wire changes, and era edges
  (section 5); disagreements and stale lines (section 6).
- **NEXT:** nothing in this sweep. The Tower session takes the PLANNED tags from section 5.
- **OPEN:** one read not run, `alembic_version`, because the documented query passes `.env.prod` to
  compose (4.4, Fix B; the records put the database at 0047). One finding outside the sweep: D386's
  staged template edits never landed, so ES and NQ run the CVD badge at GC's 200 (4.4).

## Method

Labels: **measured** (a command ran, here or in the cited record), **mechanism** (read from code or
arithmetic), **observed** (read in a document, not re-measured). An inference gets its own line and
its own label.

HEAD moved to `970e5ab3` during the sweep (`tasks(tower): log the running in-flight sweep agent`);
it changes only `tasks/tower-design-2026-09-11.md`, so every other citation still resolves at
`1e27e6dd`, and citations into the design file are to its `1e27e6dd` text. HEAD then moved to
`1e2a84dc` (`tasks(rulings): record the plan-aware mockup ruling`), which appends 28 lines to
`tasks/operator-rulings.md` at `:8571-8598` and changes nothing else (**measured**, `git diff
--stat 970e5ab3 HEAD`), so earlier register citations hold; the new ruling is cited at `1e2a84dc`.

## 1. What is deployed today (the baseline every plan lands on)

- **measured** 2026-09-25, this sweep, PowerShell: `docker image inspect booksmart-booksmart`
  gives `Created 2026-09-23T09:48:11.854649808Z`; the `booksmart-booksmart-1` container was created
  `2026-09-23T09:48:25.95Z` and started `09:48:41.74Z`.
- **measured**, same run: the Dockerfile's COPY paths derive to
  `alembic,alembic.ini,config,Dockerfile,pyproject.toml,scripts,skills,src`, and
  `git log --since=<image created> -- <paths>` returns **nothing**. The control on the same paths
  since 2026-09-22 returns commits, the newest `6d933cb8 2026-09-23T11:39:01+02:00` (09:39:01Z),
  nine minutes before the image, so the empty result is real and not a dead shell.
- **measured**, same run: `frontend/dist/index.html` was written `2026-09-23T09:47:53Z`; the newest
  commit under `frontend/` is `332c5d69 2026-09-21T12:39:00+02:00` (volume bars under the candles).
- **inference, mechanism:** production (backend image, mounted `config/` and `skills/`, and the
  served frontend) equals `main` as of 2026-09-23 09:48Z. No commit since then touches a path that
  ships. So every Tower change below is still in a plan, a held contract, a branch, or a worktree;
  none is waiting only on a deploy. Two consequences:
  - a STATUS line written before 2026-09-23 that says "landed, not deployed" is stale if the
    commit predates `6d933cb8`. Example: `tasks/ba-fade-plan-2026-09-13.md:4` says "Landed on main
    at `0afe7886`, not deployed"; `0afe7886` predates the 09-23 image, so it is live (**mechanism**,
    from the ancestry above; not re-measured inside the container).
  - Tower's mockup should draw the shipped items in section 3 as already true today.
- **measured** 2026-09-25, this sweep: `git merge-base --is-ancestor 0afe7886 6d933cb8` exits 0,
  so the break-accept fade (D565, the `EPISODE BREAK ACCEPT FADE` header) is inside the deployed
  image, and the plan's "not deployed" line is stale.

## 2. Operator rulings from 2026-09-10 that bear on Tower

Read in `tasks/operator-rulings.md` at `1e27e6dd`. **observed** for each (read in the register, not
re-measured). Only the rulings that change something a Tower page shows, or gate when it lands.

| Ruling (file:line) | What it rules that Tower sees | State |
|---|---|---|
| 2026-09-14 FADE header, `:6392-6429` | a card confirmed from the other side reads `EPISODE BREAK ACCEPT FADE`; the ledger marks `(LONG, counted for SHORT)` | shipped (section 1) |
| 2026-09-14 D563 pinned, `:6739-6753` | the autoheal alerting plan is parked with no trigger | pinned; nothing lands |
| 2026-09-18 eight options decisions, `:6832-6857` | `SHORT_DATED_OTM` label `OTM`; UOA 0d/1d in trading days; P/C dash; 0DTE volume fallback; `SKEW_SHIFT`/`ACCUMULATION` deleted; four OTM severity levels; net GEX change since last snapshot | ruled; build held (packages A and B) |
| 2026-09-20 freeze is data-only, `:6901-6924` | phase B's `days_to_expiry < 5` CRITICAL; GCZ6 first fires about 2026-11-20 | ruled facts; plan held |
| 2026-09-21 every date-range filter counts market-open time only, `:7046-7078` | every dashboard date-range selector, "even in intel with the signals" | ruled; plan written, not built |
| 2026-09-21/22 candlestick specialist, `:7110-7334` | a seventh specialist that VOTES (30m lean) and DENIES (15m candle); its card is Intel's, so Tower inherits it (`:7317-7319`) | ruled; sprint HALTED |
| 2026-09-22 break-accept stops voting, `:7368-7406` | BREAK_ACCEPT keeps its state, loses its side in the bias ledger (D581); R6 gated | shipped 09-23 (D581) |
| 2026-09-22 narrative off, `:7410-7438` | brief body is the mech's sections, no narrative paragraph | live (D587) |
| 2026-09-22 divergence gate, `:7440-7484` | a below-floor timeframe may be `DIVERGENT`, never `TRENDING`/`REWARDED`; the ruling reads 5m to 30m and leaves 1h to the replay (`:7464-7469`), and the later frozen plan puts 1h in (`tasks/divergence-gate-2026-09-22.md:23`, `:119-123`); the SVI `ABSORBING` leg joins | ruled; contract frozen; build held |
| 2026-09-22 item 5 as measurement, `:7486-7524` | "Only four things vote: the collapsed flow duo, plus liquidity, options and large_trades. `volume_profile` is not votable at all" (`:7517-7518`) | fact for CASE's cascade |
| 2026-09-22 finish planning then stop, `:7643-7693` | panel-unblind C1: `STALE_CLOCK` split from `WARMING`, `failure_class` in the 24h digest; B1 counts the delta tie | ruled; build held |
| 2026-09-22 feed lag, `:7717-7741` | GC strike band 120 (D590, live); D592 and D594 planned | D590 live; rest held |
| 2026-09-23 plan hold covers product code only, `:7743-7781` | read-only measurement scripts run without a go; `src/`, `config/`, `skills/`, `frontend/` wait | standing |
| 2026-09-23 net expectancy, `:8002-8022` | the objective is net expectancy per trade after costs, not a hit rate | ruled; shapes PERF |
| 2026-09-23 Flash switch go, `:8067-8078` | `AI_BRIEF_MODEL=deepseek-flash` (D596) | shipped |
| 2026-09-23 two desks, `:8110-8141` | discretionary desk plus automated desk; AI chat; "monitor is the last tab" as a lean | ruled direction |
| 2026-09-24 no build: confirmation round, `:8226-8245` | the D597 confirmation script is not built "for now" | hold |
| 2026-09-24 flag work's three checks, `:8247-8279` | a corpus flag is judged on data, value against complexity, integration; never pass/fail on the concept | ruled; SETUPS flag columns |
| 2026-09-24 timing component, `:8281-8345` | edge results reported by time bucket and 30-minute slot on the exchange clock, plus win/loss runs | ruled; PERF and SETUPS |
| 2026-09-24 options REVERSAL, `:8389-8407` | Phase 3 shape P-b: a REVERSAL state and a bias vote on the confirmed side | recommendation taken; not a go |
| 2026-09-24 combinations, `:8409-8438` | an exhaustive catalog; whatever is screened is a short pre-registered selection | ideas only |
| 2026-09-25 census go, R3, R7, `:8466-8505` | BOOK-1 census goes (read-only); R3's screen stops gating storage; R7 withdrawn in favour of H12 | census go only |
| 2026-09-25 Tower decisions, `:8507-8542` | mockup total redesign; TO2 to TO10 and TO14 decided; TO12 and TO13 open; PERF drawn on row 7's recommended definition, marked pending | ruled |
| 2026-09-25 strategy library, `:8544-8570` | a library holding every strategy with a screen ledger; no build | ruled; docs only |
| 2026-09-25 the mockup draws the plans in flight, `:8572-8598` (commit `1e2a84dc`, after this sweep began) | a plan-changed figure carries a PLANNED tag naming the plan and its state; SETUPS is rebuilt as LIBRARY on `docs/strategy-library.md`, whose vocabulary wins; range presets count market-open time; PERF gets a timing panel | ruled (the Tower session's readings, D298) |

## 3. Plans that change what Tower shows

Each entry gives the plan and its state (STATUS quoted), the change by page, the trigger, and the
evidence. The earlier inventory of this ground is
`tasks/tower-autodesk-2026-09-23/tower-state-and-impacts.md` PART 2 (rows A to U, `:163-185`,
committed `4954f99e` on 2026-09-23); where it still holds, an entry cites its row rather than
repeating it, and section 6 lists where it has gone stale. The ranking is in section 5.

### 3.1 Candlestick specialist (H12 and a fifth vote): halted, contract frozen

- **Plan and state (observed):** `tasks/candlestick-specialist-plan.md:6`, "HALTED at the
  operator's instruction. Revision 2 frozen, worktree cut, step A1 committed and verified. NO agent
  is running and none is queued." NEXT is nothing; A2 resumes from `92223a2b` on the operator's go
  (`:12`), in the held worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles`, branch
  `candles-specialist` (`:13`). Frozen 2026-09-22 (`:21`). The plan's last commit is `d799ac6a`,
  2026-09-22T22:10:11+02:00 (**measured**, `git log`, this sweep).
- **SPECS, the grid (observed):** a seventh card, `candles`, one persisted row per cycle with
  `specialist_key='candles'` (`:27`). Its shipped state is one of nine relation states (`:236-246`):
  `BUYERS_HOLD_BOTH`, `SELLERS_HOLD_BOTH`, `CORRECTION_AGAINST_BUYERS`,
  `CORRECTION_AGAINST_SELLERS`, `PAUSE_UNDER_BUYERS`, `PAUSE_UNDER_SELLERS`, `BUYERS_STEPPING_IN`,
  `SELLERS_STEPPING_IN`, `NO_CONTROL`, with evidence label `CANDLES` (`:248`). Each timeframe's
  candle reads one of nine candle states (`:207-218`: `NO_CONTROL`, `BUYERS_DEFENDED_LOW`,
  `SELLERS_DEFENDED_HIGH`, `BUYERS_IN_CONTROL`, `BUYERS_PUSHED_BACK`, `BUYERS_LEAN`,
  `SELLERS_IN_CONTROL`, `SELLERS_PUSHED_BACK`, `SELLERS_LEAN`) and a flow relation, `FLOW_FLAT`,
  `FLOW_WITH` or `FLOW_AGAINST` (`:222-226`).
- **SPECS, the three states the mockup draws (observed):** *shipped* as above; *defer* is
  `DEFER_STATE = NO_CONTROL` (`:248`) with one of two lines (`:254-255`): `candles_stale`, "The
  candle read is older than two hours, so it is not used this cycle.", or `candles_incomplete`,
  "The candle read is missing a closed 4h or 30m candle, so it names no relation this cycle.";
  *absent* is today, with no row at all.
- **SPECS, the 24h timeline (observed):** a CANDLES row. The plan's O7 (`:3004`) records
  `candles_stale` DEFER rows across the weekend.
- **SPECS, rendering (observed):** the plan's anti-goal puts no file under `frontend/` (`:53`), and
  O4 closed with the card as Tower's (`:3001`). `tasks/tower-inputs.md:7-23` records that the
  terminal's `specialistCycle.ts` is a fixed list, so an unknown key is stored and not rendered.
  Tower draws this card itself.
- **CASE, the cascade (observed):** `_DIM_OF_KEY` gains a fourth entry, dimension CANDLES, weight
  1.0, bias from the closed 30m candle's lean, and `DIMENSION_COUNT` goes from 4 to 5 (`:30`).
  "N of 4 aligned" becomes "N of 5 aligned", and the dimension list gains "5. CANDLES: candles (the
  closed 30m candle's lean; the longer timeframes describe, they do not vote)" (`:396`). Impacts row
  D (`:168`) already marks the old cascade's hard-coded counts OBSOLETE on ship; building the
  cascade from the dimension list stays the right shape.
- **CASE, evidence (observed):** a `[CANDLES]` line in KEY EVIDENCE (`:29`), which the brief also
  carries.
- **PERF, the emit funnel (observed):** a new hard gate, H12 (`:31`): a LONG is denied on a 15m
  `SELLERS_IN_CONTROL` candle and a SHORT on `BUYERS_IN_CONTROL`; the new `EmissionInputs` field
  passes when it is None. **mechanism:** today's enforced order is `H1` to `H11` then `B1`
  (`src/booksmart/signals/emission.py:174-176`), so the funnel gains one cell. I did not read where
  H12 sits in that tuple, so this report fixes no position for it.
- **SIGNALS (observed):** emissions fall by the H12 denials, and `dimensions_aligned` moves by one
  on every cycle where the 30m candle leans (`:59`). **inference (mechanism):** the tier a signal
  carries follows `dimensions_aligned`, so the tier mix on the board shifts.
- **Still open inside the plan (observed):** R-A `size_ratio` is unruled (`:387`); D583 (a tier
  clamp) and D584 (prior-candle levels) are deferred (`:3011-3013`).
- **Trigger:** ruled (rulings `:7110-7334`; the worktree held at `:7616`). It lands only on a go in
  words. The 2026-09-25 ruling withdrew R7 option 1 in favour of H12 (rulings `:8466-8505`), so H12
  is now the only route for that situation.

### 3.2 BOOK-1 census: census go given, route A or B needs its own go

- **Plan and state (observed):** `tasks/book1-screen-2026-09-24.md:5`, "the operator said go on the
  census on 2026-09-25 … the CONTRACT is frozen. The go reaches the census and this file's
  recommendation only. Route A or B is product code and needs its own go in words." NEXT
  (`:27-33`): the census leg stopped on host memory, with two commits on `book1-census`
  (`e4a5cd43` report, `1ee2c641` red, 64 tests) in the worktree
  `C:\Users\Tatenda Bwerinofa\Projects\bs-book1-census`; it restarts only on the operator's word.
  Frozen 2026-09-25 (`:93`). Last commit `6cc896a6`, 2026-09-25T08:56:37+02:00 (**measured**,
  `git log`).
- **SETUPS, corpus flags (observed):** BOOK-1 is a corpus flag judged on the three checks (rulings
  `:8247-8279`), and the census is what fills them. Its results are reported by five firing-hour
  buckets and by 30-minute slots (`:301-326`), the timing ruling's shape (rulings `:8281-8345`).
- **Route B, recommended (observed, `:271-288`):** no new type. STOP_RUN_RECLAIM episodes also open
  from reference probes (prior RTH, overnight, prior week), with the reference name in the row's
  priors, and "same episode type, weight, emission path, and card" (`:227`). **inference:** SIGNALS
  and PERF keep one STOP_RUN_RECLAIM type; a split by reference needs the priors field surfaced.
- **Route A (observed, `:226`):** a new episode type, FAILED_AUCTION, with a new weight and template
  field, a new trigger text and header on the EP card, and a template-key ordering hazard.
  **inference (mechanism):** SIGNALS gains a type value, PERF a per-type row, and the EP card a
  header.
- **Operator-owned (observed):** geometry and card text (`:328`).
- **Replay (observed):** Tower's replay should import `probe_events` (`:397-401`).
- **Trigger:** the census go is ruled (rulings `:8466-8505`); the census decides between B and A;
  either route needs its own go in words.
- **Since this sweep (measured, `git log`):** the census ran, and `d1aef1a7`
  (2026-09-25T14:35:42+02:00) records it and recommends route A, replacing the route B
  recommendation above. Route A still needs its own go.

### 3.3 Edge confirmation round (D597's 15): planned and frozen, held

- **Plan and state (observed):** `tasks/edge-confirmation-2026-09-23.md:151`, "PLANNED and frozen.
  HELD at the plan by operator ruling 2026-09-24 ("no build we stop at planning for now"): nothing
  is built until the operator says to build." Frozen 2026-09-23 (`:21`). The hold commit is
  `32376ae1`, 2026-09-24T05:02:52+02:00, and the last commit is `6924f269`,
  2026-09-24T08:22:38+02:00 (**measured**, `git log`).
- **SETUPS, the confirmation panel (observed):** exactly 15 candidates (`:45-61`), 14 MOMENTUM and
  one svi DRIFT_LONG FADE, each with its `(s, k, H)` geometry. Each accrues complete sessions from
  2026-09-24 toward looks at 16 and 32 sessions; the bar is Bonferroni `t.isf(0.05/30,
  sessions-1)`; the interim table carries no verdict; no edge at look 2 means retired (`:73-84`).
- **SETUPS, dates (observed):** looks projected for 2026-10-17 and 2026-11-07 (`:127`), but the
  hold costs schedule, since the 2026-10-03 interim and look 1 both need the script (`:160-165`).
  **inference:** the mockup shows the round as held with its script unbuilt and the look dates as
  projected, not as scheduled.
- **SETUPS, lifecycle (observed):** a candidate that passes goes live after the holdout,
  recommended (`tasks/tower-autodesk-2026-09-23.md:407-411`; 2.11 row 6, `:651`).
- **PERF (observed):** nothing moves until a candidate goes live. Tower's eras don't affect the
  round (`:187-193`), and D581 needs no era split for it (`:184-186`).
- **Trigger:** ruled and frozen; held by the no-build ruling (rulings `:8226-8245`). Section 6
  covers the autodesk line that gives a different reason.

### 3.4 Volume profile upgrade: layers 1 and 2 await a go; the Tower-visible layers come later

- **Plans and state (observed):** the design, `docs/vp-upgrade-design-2026-09.md` ("final design",
  `:3`; its 2026-09-25 update at `:15-17`); the implementation plan,
  `tasks/vp-upgrade-implementation-2026-09-22.md:9`, "Plan written. **Awaiting the operator's go,
  in words.** Nothing in the Steps section has started", with the CONTRACT not frozen (`:55` reads
  `YYYY-MM-DD`). Layers 1 and 2 are research code and change nothing Tower shows: the anti-goals
  exclude `config/`, `skills/`, `alembic/`, `episodes/` and any deploy, and say "No layer 3 work,
  no F8b, no R7 filter" (`:100-108`).
- **SPECS, the volume_profile card, later (observed):** today every row is degraded with
  `developing_va_unimplemented` (D595). Decision D (F8b, design `:222-241`): option 2 stops the
  deferring, with CONTINUATION, REVERSAL on a reclaim, and BALANCE; the recommendation is option 1
  until the replay, then option 2 on its own go. The card still doesn't vote: "Only four things
  vote" (rulings `:7517-7518`) and "The profile stays a map and not a vote" (design `:72-76`).
- **CASE, rule chips, later (mechanism):** R8 fires only when `_fstate(vp) != "CONTINUATION"`
  (`src/booksmart/ai/mech_directive.py:640-649`), an escape that is dead while volume_profile
  defers. At F8b, a CONTINUATION profile suppresses R8 ("overextension from value — WAIT,
  fade-to-value", `:664-702`). **observed:** the exposure, R8 WAIT fired on 15 of 1,045 cycles
  since 09-01 (ES 2, GC 0, NQ 13) (design `:222-241`).
- **CASE, evidence, later (observed):** the corrected R6 ships as new instances that report state
  and aren't filed (design `:31-36`); reference kinds turn on as state through
  `VolumeProfileTemplate` keys, on a go (design step 4, `:257-267`). A profile state reaches the
  directive through R8's escape and the KEY EVIDENCE and KEY LEVELS sections (design `:72-76`).
- **R3 levels (observed):** a persisted table keyed on the product, lifecycle untested, tested,
  accepted, reclaimed, with a migration, storing every opening type (design `:299-320`); since the
  2026-09-25 ruling the screen orders the types and no longer decides what is stored (design
  `:15-17`). **inference:** no Tower page names this store yet; if CASE lists levels, it gains a
  lifecycle column. Proposed only.
- **R8 pivot ladder (observed):** brief only at first (design `:346`); layer 6, R8 option 2, is the
  first to touch signals (design `:392-402`).
- **R7 (observed):** withdrawn; the candle H12 deny covers it (design `:37-39`; implementation
  `:11-14`, `:68-73`).
- **Trigger:** recommended design. Layers 1 and 2 need a go in words (implementation OPEN 1,
  `:40-41`); layer 3 needs its own plan revision and a deploy go; F8b needs its own go (OPEN 3,
  `:46-47`).

### 3.5 Divergence gate: ready, contract frozen, not built

- **Plan and state (observed):** `tasks/divergence-gate-2026-09-22.md:109`, "READY. The contract is
  frozen at 2026-09-22 and the plan is implementation-ready. Nothing is implemented, no worktree is
  cut and no agent is running." NEXT: "await the operator's go **to implement**, which has not been
  given" (`:130`).
- **CASE, rule lines (observed):** a new `fired.append(...)` line beside R5's, "naming which
  timeframes disagreed" (`:260-262`). It is not R3: it "does **not** join `r3_raw`, because
  `r3_raw` blocks the continuation" (`:258-259`). The mockup draws it as its own modifier line,
  not as an R3 chip.
- **CASE, inputs (observed):** a new input, `delta_price_divergence`, read over 5m, 10m, 15m, 30m
  and 1h (`:23`, `:243-251`). The cumulative_delta leg's `state` doesn't change (`:24-25`,
  `:254`), so SPECS shows no new state.
- **SIGNALS (observed):** a continuation that trips it still emits, one conviction step lower:
  STRONG to MODERATE, MODERATE to WEAK, WEAK and WAIT unchanged (`:26-27`, `:261-262`). The plan
  sets no plan-width value; a wider plan follows from the lower tier (`:88`, `:263-264`).
- **Size (observed):** continuation panels reporting a divergence move from 2 of 31 toward 16
  (`:40-42`; the plan's replay, whose counts are upper bounds per `:72`), and the continuation
  count must not fall (`:43-46`).
- **Trigger:** five decisions recommended and taken (rulings `:7440-7484`); implementation waits
  for a go in words.

### 3.6 D581 BREAK_ACCEPT filing, and the ledger filing direction: live, decision open

- **Plan and state (observed):** `tasks/ba-vote-off-2026-09-22.md:5`, "🔴 **D581 IS LIVE, AND
  NOBODY DECIDED IT.** It went out at 2026-09-23T09:48:25Z". That plan measured inside all three
  product containers at 2026-09-23T20:12:44Z: `file_break_accept False`,
  `fade_promoted_break_accept True`, `weight_break_accept 0.1` (`:8-10`). NEXT: "the operator
  answers C1 and Q1" (`:155`).
- **What Tower shows today (observed):** BREAK_ACCEPT keeps its state and files nothing in the bias
  ledger. Impacts row C (`:167`) marks the old mockup's `BREAK_ACCEPT PROMOTED` credit WRONG.
  **inference (mechanism):** PERF needs an era edge at 2026-09-23 09:48:25Z for everything the
  ledger feeds.
- **If (a) is taken, as recommended (observed):** filing returns. The plan's route is a code
  change: `file_break_accept` defaults back to True in `ledger.py`, C4's arm inverts, and a rebuild
  ships it (`:14-17`). The VP design names a lighter route: "Restoring the filing needs no deploy:
  the `file_break_accept` key in each template's `episodes` section takes effect on the next
  process start" (`docs/vp-upgrade-design-2026-09.md:87-89`). The size: (b) "cuts GC's gate output
  from 49 to 3 and NQ's from 87 to 10 (the plan's own replay)"
  (`tasks/tower-autodesk-2026-09-23.md:646`).
- **Filing direction, finished and not applied (observed, autodesk 2.11 row 19, `:664`):**
  `BiasLedger.filing_side` returns the other side for every FLOW_ABSORPTION verdict and for a
  LEVEL_RESOLUTION whose last transition is RESOLVED_HOLD; "a promoted FLOW_ABSORPTION with side
  LONG raises SHORT by 0.08 and leaves LONG at 0". **inference (mechanism):** CASE's ledger lines
  for those two episode kinds change side, and so does the EP confirmation that reads the case they
  name.
- **Trigger:** the operator's (C1, Q1, row 19); recommended to decide both on one replay (autodesk
  2.10 row 0, `:631`).

### 3.7 Options fixes, package A: plan complete, contract unfrozen, not built

- **Plan and state (observed):** `tasks/options-fixes-a-2026-09-18.md:4`, "complete (revision
  3…)"; the CONTRACT's `**FROZEN:**` line still reads `YYYY-MM-DD` (`:121`). The eight options
  decisions are ruled (rulings `:6832-6857`).
- **measured** 2026-09-25, this sweep (Grep): `src/booksmart/websocket/serializers.py:604` still maps
  `"SHORT_DATED_OTM": "SPIKE"`, so A3 is not built.
- **SPECS options card, CASE options vote (observed, A1 `:125-130`):** GC option roots anchor to the
  calendar, and a chain subscribe missing a requested monthly root logs a WARNING and "makes
  `current_options_status` report degraded, on feeds where `trade_only` is False". The DOWNSTREAM
  note says A1 "changes GC's root anchoring, which feeds the options regime and walls" (`:114`).
  **inference:** on GC the options card can show a new degraded reason, and its regime and walls
  (the GEX wall annotation of design `:536`) can move at the deploy.
- **SPECS options evidence (observed, A2 `:131-134`):** the `all` bucket's hedging, which "shows the
  specialists", carries the composite's `oi_shift_score`. **inference:** an OI-shift figure the card
  reads as zero today becomes non-zero.
- **UOA labels (observed, A3 `:135-137`):** `SHORT_DATED_OTM` gets its own wire value, `"OTM"`,
  instead of `"SPIKE"`. Tower shows it only where it draws a UOA label; the autodesk drops UOA as a
  trigger (`tasks/tower-autodesk-2026-09-23.md:302`).
- **Time display (observed, A5 `:141`):** "`fmtTs` pins `Africa/Harare`, like every other time
  surface in the app." **inference:** the mockup draws clock times in Harare time, except the timing
  buckets and 30-minute slots, which the 2026-09-24 ruling puts on the exchange clock (rulings
  `:8281-8345`).
- A4 (`:138-140`, the zero-gamma marker on the ladder's row axis) is a terminal chart change.
- **Trigger:** ruled 2026-09-18; review, freeze, then a go in words (`:112-113`). Its deploy restarts
  options-reversal's Phase 2 count (`:114-116`).

### 3.8 Options fixes, package B: plan complete, implementation not started

- **Plan and state (observed):** `tasks/options-fixes-b-2026-09-19.md:5`, "plan complete, review
  round 1 applied; implementation not started"; the CONTRACT is undated (`:68`).
- **SPECS options card and evidence (observed, deliverables `:72-104`):**
  - B1: DTE counts trading days, so "the `0dte`/`1dte` buckets, the UOA `dte` field, the
    `0 / <=1 / <=7 / >7` chips and the `0d`/`1d`/`7d` row labels all move together. On a Friday,
    1 DTE is Monday's expiry."
  - B2: P/C renders a dash, not 1.00, when call volume is zero, and "the PC TREND component reads
    `n/a` instead of `+0.00`".
  - B3: an empty 0DTE bucket is "published unavailable carrying the expiration ledger's own reason
    string, and 0DTE FOCUS renders that reason instead of gauges built on nothing".
  - B4: `SKEW_SHIFT`, its wire name `UNUSUAL_RATIO`, and `ACCUMULATION` are deleted end to end,
    frontend vocabulary and three `skills/*/options_flow.md` sentences included. **inference:** no
    Tower legend, filter or event line may carry these three labels.
  - B5: `SHORT_DATED_OTM` severity spreads over four levels. B6: NET GEX shows its change since the
    previous snapshot. B8: the vol/OI ratio renders a dash when OI is zero, and the event gains
    `session_volume`, so a row reads `13 lot · 281/1 (281.0×)`; migration 0048 (impacts row U,
    `:185`).
- **Every product (observed, DOWNSTREAM `:62-64`):** "the GEX weight change moves `total_gex`, the
  regime, and the walls on all three products". **inference (mechanism):** the options card's state
  and the options vote can change on all three products at this deploy, so anything options-derived
  on PERF needs an era edge there.
- **Trigger:** ruled 2026-09-18; freeze and a go in words.

### 3.9 Options REVERSAL: plan written, stopped under the 2026-09-24 ruling

- **Plan and state (observed):** `tasks/options-reversal-2026-09-24.md:5-9`, "plan written. The work
  stops here under the operator's ruling of 2026-09-24"; the CONTRACT is undated (`:59`).
- **Today (mechanism):** `src/booksmart/ai/mech_dimensions.py:745-747`, "CONTINUATION when the book
  is MOMENTUM (short gamma) AND spot has CLEARED a wall … BALANCE otherwise. REVERSAL is unreachable
  by design." So the options card shows two states today.
- **SETUPS (observed):** three candidates, `FLIP_TO_MR`, `FLIP_TO_MOM` and `WALL_HELD` (`:77-89`),
  reported over five named buckets, OVERNIGHT, CASH_OPEN, MIDDAY, CASH_CLOSE, and AFTER_CLOSE
  (`:108-115`), a family of 54 (`:116-117`), and 30-minute slots (`:121-127`). Phase 2 looks at 16
  and 32 sessions and restarts its count at an A or B deploy (`:280-296`).
- **SPECS and CASE, Phase 3 (observed):** P-b adds a REVERSAL state to the options card and a bias
  vote on the confirmed side (`:311-316`); not before about 2026-11-06 (DECIDED `:27-50`).
- **Trigger:** P-b is a recommendation the operator took (rulings `:8389-8407`), not a go.

### 3.10 Mech placement path, and the EP signals' missing geometry: planned, not built

- **Plan and state (observed):** `tasks/placement-path-parse-plan.md:4`, "STATUS: complete" (a
  plan, revision 1, 2026-09-07, `:11`). D1 (`:7`): "point zone from signal["entry_price"] as the
  fallback inside _init_placement_path".
- **measured** 2026-09-25, this sweep (Grep): `src/booksmart/ai/orchestrator.py:4277-4279` still
  reads `bounds = _reparse_entry_zone_bounds(raw_response or "")` then `if bounds is None: return`,
  with no `entry_price` fallback, so D1 is not built.
- **SIGNALS, the live board (observed):** D5 (`:7`), "the dashboard Placement section becomes
  visible on mech cards"; `PlacementSection.tsx` renders only when the payload carries the key
  (P22, `:53`). After the fix a mech card's path leaves `PENDING_ENTRY` for `ACTIVE` or `TERMINAL`
  within 60 minutes (criterion 5, `:23`). Today no mech row carries a path (P16, `:47`).
- **PERF (observed, impacts row A `:165`):** every KPI except Emitted, and P1, P2, P4, P5, P7 and
  P8, have no mech population until this lands. **inference, superseded 2026-09-25:** the mockup
  doesn't draw those KPIs as pending. It draws PERF on autodesk 2.4's single definition, which the
  offline scorer computes without the placement path, under a PENDING banner for 2.11 row 7; only
  the SIGNALS board's entry touch and live MFE wait on this plan (`docs/tower-mockup.html` at
  `b3dceb55`).
- **Coupled fix (observed, criterion 6 `:24`):** "D573 activates a defect here", so the
  tracker-intra-second F1 fix lands with this plan, or stopped and closed signals keep a live path.
- **EP signals (observed):** they carry no entry, stop or targets and no `signal_events` or
  `signal_attempts` rows (impacts row B, `:166`). Autodesk 2.10 row 4 records type and trigger
  inputs on every signal and attempt, and row 5 gives EP signals a stop and targets
  (`tasks/tower-autodesk-2026-09-23.md:635-636`); both are `src/` and need a go. **inference:** the
  board's entry, stop, T1 and T2 cells stay blank on EP rows until row 5, and PERF's per-type split
  needs row 4.
- **Trigger:** plan written, never dispatched; a go in words.

### 3.11 Plan geometry (the ATR stop floor and the H4 tolerance): frozen, nothing implemented

- **Plan and state (observed):** `tasks/plan-geometry-2026-09-22.md:153`, "STATUS: complete", and
  `:177-181`, "NOTHING IS IMPLEMENTED … implementation starts only on an explicit go in words".
  Frozen (`:35`).
- **SIGNALS (observed, DECIDED B `:213-215`):** "The floor becomes max(0.5 * ATR / tick,
  min_t1_ticks), so it never fails open, and _stop_candidates gains a min-size candidate appended
  only when a real candidate already exists. Raises the emission count." NEXT names the operator
  item that "this change makes stops WIDER" (`:188-189`). **inference:** new signals show wider
  stops and a lower R per point, and a stop-source value `min_size` (deliverables `:47-71`) appears
  wherever the adjudication panel names the stop's source.
- **PERF (observed, impacts row F `:170`):** P1, P3 to P8 and the funnel's gate counts; a range
  across the deploy needs an era split.
- **The feed-age emission gate (observed):** OPEN item 1 (`:263-266`); "All 11 born-decided rows
  were emitted while the bridge's own feed was 140 to 2,484 seconds stale" (P43, `:326`); a gate
  "would suppress 32 of 141 signals at 60 s and 25 at 300 s" (P47, `:330`). It is not in this plan;
  it goes to the operator. **inference:** if taken, PERF's funnel gains one gate and MONITOR's
  bridge feed age becomes an emission input.
- **The gate that already ships (observed):** #150 declines a slot when
  `NatsFeed.last_tick_age_seconds()` passes 120 s and writes a skipped attempt with its reason
  (`tasks/todo.md:4649-4663`). **mechanism:** that method returns seconds since the last ACCEPTED
  tick on the Python side (`src/booksmart/feeds/nats_feed.py:918-922`), not the bridge's
  `feed_age_seconds`, and the 2026-08-31 feed record found it at 0.01 to 0.2 s on every product
  while the tape ran late (`tasks/feed-latency-2026-08-31.md:55`, observed). **inference:** that is
  how the 11 rows passed it; the 11 rows themselves weren't re-measured.
- **Trigger:** frozen; the operator's two items first, then a go in words.

### 3.12 Panel unblind: frozen, nothing implemented

- **Plan and state (observed):** `tasks/panel-unblind-2026-09-22.md:76-90`, "PLAN WRITTEN. Contract
  frozen. Nothing implemented"; frozen 2026-09-22 (`:12`).
- **SPECS, the flow duo (observed, deliverables `:16-24`):** a stale clock reads
  `agreement="STALE_CLOCK"` instead of `"WARMING"`, still direction NEUTRAL and vote 0.
  **mechanism:** today both arms return `FlowVote(direction="NEUTRAL", vote=0, agreement="WARMING")`
  (`src/booksmart/ai/specialists/fusion.py:231`, `:238`). The frontend passes `agreement` through as
  a bare string (P7, `:59`), so the mockup draws both values.
- **Digest and degraded cards (observed):** `degraded_by_failure_class` gives one line in the 24h
  digest (`:16-24`); impacts row K says degraded cards "could name their class" (`:175`).
- **CASE (observed):** `_FLOW_DOCTRINE` goes to 3 (`:16-24`). **inference:** an era marker for what
  the flow vote feeds. The anti-goals rule out any vote or emission change (`:37-44`).
- **Trigger:** ruled C1 (rulings `:7643-7693`); a go in words.

### 3.13 MONITOR: D580 live, freeze phase B planned, D563 pinned, feed lag partly live

- **D580, live (observed):** `docs/work-inventory.md:616`, a tape-stall detector against the peers,
  with metrics `tape_dark_against_peers` and `tape_own_age_seconds` and a CRITICAL routed to
  `monitoring_critical`. The impacts report doesn't list it. **inference:** MONITOR shows a
  per-product "dark against peers" tile and its CRITICAL row.
- **Platform freeze (observed):** `tasks/platform-freeze-fix-plan-2026-09-18.md:4`, complete; its
  APPLIED note (`:5-17`) says only deliverable 1 shipped (D576, `f2cdba07`, ESZ6:CME and NQZ6:CME
  pinned in compose), and that `push_disagreement`, `days_until_roll_for` and `roll_start` have no
  match in `src/`. Phase B (`:161-168`) publishes `contract.days_to_expiry` as a CRITICAL rule and
  `contract.push_disagreement` as a WARNING each cycle, with a per-rule cooldown; GCZ6 would first
  fire about 2026-11-20 (rulings `:6901-6924`). Phase D (`:179-184`) adds WebSocket disconnect
  logging, close codes, a longtask observer, and a churn sampler. **inference:** MONITOR gains a
  contract and days-to-expiry tile per product and two alert rules. CONTRACT undated (`:144`).
- **D563 (observed):** `tasks/d563-autoheal-alert-2026-09-13.md:10`, "PINNED … No trigger". Impacts
  row T (`:184`): the page goes out from the host, and `monitoring_alerts` can never hold it.
  **inference:** MONITOR isn't the whole alert surface; a stack-down page reaches Telegram only.
- **Feed lag (observed):** `tasks/feed-lag-2026-09-22.md:3`, "Band 120 LIVE in the GC process …
  D592 and D594 planned, waiting for a go." GC was recreated with the band at 2026-09-22 20:20:40Z
  (`:16-19`). **inference (mechanism):** GC's chain covers strikes within $120 of the subscription
  spot (`:30-34`), so no GC wall outside that window can reach SPECS or CASE while D590 holds.
  Impacts row M (`:177`): born-decided signals affect PERF outcomes and MONITOR's feed age. The
  STATUS was last updated 2026-09-23 05:43Z (`:4`), before the discriminator was due (`:66-84`), so
  the band's removal trigger isn't known from this file.
- **Trigger:** D580 shipped; phase B needs a freeze and a go; D563 needs the operator to raise it;
  D592 and D594 need a go (section 4 on why they don't touch Tower).

### 3.14 Range presets in market time: plan written, not implemented

- **Plan and state (observed):** `tasks/range-presets-market-time-2026-09-21.md:5`, "complete (plan
  written; **not implemented**)"; NEXT (`:24-27`): the operator rules on D-RP1 to D-RP3. CONTRACT
  undated (`:36`). The ruling covers every date-range selector, "even in intel with the signals"
  (rulings `:7046-7078`).
- **Every range picker (observed, RP1 to RP4 `:40-56`):** HELLO carries `product.market_hours`;
  presets count 1, 3, 5, 21 and 63 sessions; `end` clamps to the last close; with no calendar the
  presets are disabled. D-RP3 (`:113-118`) greys them with the title "market calendar not loaded".
  D-RP1 (`:99-104`) lets 1M reach 32 calendar days; D-RP2 (`:106-111`) clamps it on the 30-day
  pickers. Eleven files import `RangePicker`, among them `SpecialistsPage.tsx`, `SignalBoard.tsx`
  and `RegimeTransitionsRibbon.tsx` (P1, `:133`).
- **inference:** Tower's pickers on SPECS, PERF, SIGNALS and MONITOR draw session-counted presets
  and a greyed state.
- **Trigger:** ruled direction; three decisions open, then a go.

### 3.15 Shipped since the old mockup: draw these as true today

Each is inside the 2026-09-23 image or older (section 1); rows cite
`tasks/tower-autodesk-2026-09-23/tower-state-and-impacts.md`.

- **D548 floor rejection (row G, `:171`), 2026-09-12:** a new gate name in PERF's funnel; P9 moves.
- **D573 intra-second crossing (row H, `:172`):** the board's T1 and T2 times come from a different
  instrument after 2026-09-23 09:48Z, so outcomes need an era split there.
- **O4 re-emission (row I, `:173`):** every mech signal carries `reemission_class`,
  `reemission_seconds_since_flip` and `reemission_suppressed`; a first-loop re-emission, and a LOW
  signal while `AI_BROADCAST_LOW_SIGNALS` is off, are stored but not sent, and the dashboard keeps
  showing them. **inference:** SIGNALS needs a delivered or withheld mark, and PERF's "Emitted"
  counts signals the trader never received.
- **Mech calendar (row N, `:178`), 2026-09-14:** calendar lines in the directive digest.
- **D596 (row O, `:179`):** `deepseek-flash` writes the briefs and `parseBrief.ts` finds sections by
  their headers.
- **O2 and Q1 (row P, `:180`), 2026-09-07:** a `CLOSED` status once the ladder is spent, and a
  reason column for ATR nulls; the board's state chip knows only ACTIVE (`mockup:637`, per row P).
- **D565 FADE header (section 1):** `EPISODE BREAK ACCEPT FADE` (rulings `:6392-6429`).
  **inference:** with D581 live, BREAK_ACCEPT files nothing and the fade's `filing_side` is moot
  (row C, `:167`), so whether a card shows this header now depends on D581's answer (3.6).
- **D580 (3.13)** and **D581 (3.6)**.

### 3.16 ATR null at reopen: diagnosed, parked

- **Plan and state (observed):** `tasks/atr-null-daytime-2026-09-11.md:3`, "DIAGNOSED"; NEXT
  (`:9-16`): the fix waits on the operator; the 2026-09-14 correction (`:17-20`) says item 12 isn't
  implemented and "is not shown to end the 3h45m blackouts" (`:38-39`).
- **CASE and PERF (observed, impacts row Q `:181`):** ATR is blank for 3 h 45 min after the reopen,
  so every ATR-derived figure is blank then, with Q1's reason (3.15). Nothing lands.

### 3.17 AI prompt refresh: decided, not started

- **Plan and state (observed):** `tasks/ai-prompt-refresh-2026-09-06.md:14-21`, "DECIDED, NOT
  STARTED … A1 to A6 with A6 (feed age) first and as its own plan, B1 to B21, and C1 to C9 … Nothing
  on the list is applied … No plan exists for A6 or for the batches". A6 is "render a feed-age field
  into the prompt, or gate emission on it" (`docs/ai-prompt-refresh/2026-09-06/findings.md:165`).
- **inference:** B and C rewrite `skills/` prose, so they change the text an LLM path writes (the
  brief, and the chat if it reads the skills), not a page's structure; the narrative is off (D587).
  A6's gate form is the same instrument as the feed-age gate in 3.11.

### 3.18 MT5 journal (JOURNAL): live, one dated operator item

- **observed:** the pipeline is built (`tasks/todo.md:2495` onward) and holds the trader's 18 GC
  trades (`tasks/tower-autodesk-2026-09-23.md:228`). D536 rules the broker zone `Europe/Athens`
  with a removal trigger, "confirm the broker's DST calendar before 2026-10-25"
  (`tasks/todo.md:2869-2873`); H7, the operator's, is still open (`:2881`).
- **measured** 2026-09-25, this sweep (names only): `booksmart-booksmart-1`, created
  2026-09-23T09:48:25Z, carries `JOURNAL_PROVIDER`, `JOURNAL_ACCOUNT`, `JOURNAL_EXPORT_PATH` and
  `JOURNAL_SERVER_TIMEZONE`, so H6's staged key is live.
- **inference (mechanism):** if the broker runs the US DST calendar, deal times from 2026-10-25 to
  2026-11-01 read one hour off until `ingest_journal.py --rebuild` re-applies the zone
  (`tasks/todo.md:2870-2873`). The pre-trade record that JOURNAL joins (autodesk `:472`; 2.11 row
  11, `:656`) has no plan outside Tower's own.

### 3.19 Strategy library: the source SETUPS is rebuilt on (now LIBRARY)

- **State (observed):** `docs/strategy-library.md:14-15`, "Nothing here is built or run"; ruled
  2026-09-25 (rulings `:8544-8570`). The ruling given to the Tower session at 08:47Z, committed
  after this sweep began (`1e2a84dc`), reads: "**SETUPS is rebuilt as LIBRARY** on
  `docs/strategy-library.md` … The library's vocabulary wins; the mapping is recorded in 2.3"
  (rulings `:8589-8591`), and a plan-changed figure carries "a PLANNED tag naming the plan file and
  its state (held, halted, frozen, or waiting for a go)" (`:8583-8586`). Section 5 gives each entry
  that tag.
- **LIBRARY's columns (observed):** the library owns each strategy's status (`:10-12`), from
  fourteen statuses (`:25-40`: live, recommended, selected, assigned, queued, candidate, idea,
  context, management, control, blocked, dropped, ruled out, operations) and four tracks (`:44-49`:
  edge, flag, review, confirmation). The autodesk's lifecycle, "candidate, discovery, holdout,
  confirmation, live, retired" (`tasks/tower-autodesk-2026-09-23.md:379-381`), is the one mapped
  onto it.
- **What LIBRARY can show today (observed):** section 3 (`:142-159`, measured 2026-09-25), the live
  families, 259 signals from 2026-09-01 06:10Z to 2026-09-25 07:40Z, by trigger and product; the
  screen ledger (`:413-426`), each screen with its test count, which is the multiple-comparison bar;
  section 7, the confirmation round's candidates (`:294`); section 8, the corpus flags (`:322`);
  section 9, the automated desk's triggers (`:365-380`); section 10, the ruled-out cells
  (`:382-411`).
- **How the in-flight plans move LIBRARY rows (inference, mechanism):** a row's status is edited
  when its plan moves (`:17-19`). The confirmation round (3.3) turns candidates into live or
  dropped at look 2; the census (3.2) fills BOOK-1's flag checks; a first screen (3.20) moves F1,
  F4, A4 and A5 off "recommended"; options REVERSAL (3.9) and the VP value area fade (3.4, library
  E4 at `:372`) add rows when their screens run.

### 3.20 Proposed only: no plan, or ideas only

- **Combination ideas (observed):** `tasks/combination-ideas-2026-09-24.md:5-6`, "Ideas and research
  only; nothing is built, screened, or deployed"; NEXT (`:25-27`) waits on the operator's selection.
  The recommended first screen is F1, F4, A4 and A5, 132 tests (library `:75-80`, `:122-124`).
- **Autodesk 2.10 rows 6 and 9 (`:637`, `:640`):** a passing setup goes live as its own emitter, per
  setup; the chat after its provider, data and cost are ruled.
- **Autodesk 2.11 row 14 (`:659`):** F1 and F2 are written and not applied. F1: the WebSocket
  `generate_brief` "runs the LLM brief path even in mech mode, broadcasts the result to Telegram
  and resets the bias tracker"; F2: it "never replies, so a client's RPC would time out after
  15 s". **inference:** CHAT must not draw a working brief action until both are applied.
- **Autodesk 2.11 row 18 (`:663`):** the sweep channel fails DE-28 on all three products, and
  VALUE_REJECT is on with no VALUE_* terminal. **inference:** a funnel cell for VALUE_* terminals,
  or a rule chip fed by sweeps (R2, R7), reads zero today because of a defect, not a quiet market.
- **The narrative, additive (observed):** the shape is agreed, a narrative paragraph on top of the
  full mech brief, but building it is product code that needs a go in words, and the flag "stays off
  until the operator makes the call" (rulings `:8031-8034`, `:8042`). The 2026-09-22 ruling revisits
  the narrative "only when the signal itself has an edge" (as cited at
  `tasks/tower-autodesk-2026-09-23/ai-chat-and-procedures.md:229`), and D597 found none. DE-74 and
  DE-75 fall due before the flag goes on (`docs/work-inventory.md:842-843`). **inference:** if the go
  and the flag both come, SPECS' brief reader gains a first paragraph above the mech sections. Today
  it has none (D587, `docs/work-inventory.md:610`), and `frontend/src` doesn't read
  `narrative_envelope` (`tasks/tower-autodesk-2026-09-23/from-tower-session.md:87-88`).

### 3.21 The quarterly roll: every product pinned by hand, phase B and C planned

- **Pins (mechanism, Grep this sweep):** `docker-compose.yml:26` `RITHMIC_CONTRACT_OVERRIDE:
  "GCZ6:COMEX"`, `:111` `"ESZ6:CME"`, `:172` `"NQZ6:CME"`. The override has absolute precedence
  over the roll gate, which isn't armed for GC (`tasks/gold-roll-date-research-2026-09-20.md:71`).
  So no product rolls itself.
- **Dates (observed, research `:5-15`, `:65-67`):** GCZ6's exchange first notice is 2026-11-30; the
  repo's `expiry_date` is 2026-11-25, and phase B's CRITICAL would first fire 2026-11-20. The repo's
  `get_front_month` names GCG7 from 2026-10-30, dormant while the override holds (`:71`).
- **Phase B (observed, `tasks/platform-freeze-fix-plan-2026-09-18.md:161-168`):** the boot line and
  `ActiveInstrumentInfo` carry the served contract, `days_to_expiry` and `days_until_roll`;
  `contract.push_disagreement` warns when the bridge's pushed front month disagrees with the
  confirmed contract (`:165-167`). **Phase C (`:172-175`):** `RollGate` rolls ES and NQ on a
  calendar deadline and removes their pins; GC is excluded and keeps its pin.
- **Tower (inference):** MONITOR shows each product's served contract and, with phase B, its days
  to expiry; each hand roll (GC out of December before about 2026-11-25; ES and NQ out of December
  later) changes the contract code on every page, and price-based PERF figures need an era edge at
  each roll.
- **Trigger:** the roll itself is the operator's, by hand; phases B and C need a freeze and a go
  (3.13).

## 4. Checked, and not changing a Tower page

One bullet per plan, row, ruling or branch: its state, why no Tower page changes, and what I read.
No bullet rests on a grep zero. The impacts report keeps its own "checked, and no Tower change" list
(`tasks/tower-autodesk-2026-09-23/tower-state-and-impacts.md:187-196`: D587 and the narrative
guidance, DE-53, DE-54, DE-60, DE-37 and DE-41, DE-12, hc1b-stage1, regime-vol-ladder, and the R1
to R8 chips and attempt outcomes). Of those I re-read D587, DE-60 and the two branches' merge state
only; the rest stand on that report.

### 4.1 Decision rows D580 to D599 that section 3 doesn't cover

- **D585** (`docs/work-inventory.md:609`): forces `file_break_accept=True` inside a research scorer;
  "Nothing under `src/booksmart/` imports `scripts.score_ledger_output`". Read: the row.
- **D586** (`:611`): the validator fix ships in the image and can't run while
  `AI_NARRATIVE_ENABLED` is false. Read: the row.
- **D587** (`:610`): the narrative is off, which Tower draws as it is; its possible return is the
  last item of 3.20. Read: the row and impacts `:188`.
- **D588** (`:608`): one `.gitignore` line. Read: the row.
- **D591** (`:605`): WSS compression on the bridge, designed and not built, held on the feed-lag
  discriminator; bridge internals, which no page draws. Read: the row.
- **D592** (`:604`): shutdown ordering. `tasks/plan-shutdown-feed-order-2026-09-22.md:3`, "PLANNED.
  Not started"; its deliverables (`:16-24`) touch `main.py` and one test. Read: the row and the plan.
- **D593** (`:603`): "No change made." Read: the row.
- **D594** (`:602`): `bbo_quotes` keeps every price change and one size-only row per second. The
  row's reader census names research and soak scripts, no page; the change does add a semantics
  boundary that any LIBRARY screen reading `bbo_quotes` would have to cite.
  `tasks/plan-bbo-sampling-2026-09-22.md:3`, "PLANNED. Not started" (deliverables `:17-26`). Read:
  the row and the plan.
- **D598** (`:598`): deployed 2026-09-23T09:50Z, inert while the narrative flag is off; the wording
  is the operator's to ratify. Read: the row.
- **D599** (`:597`): a one-off cancel of an orphaned query; no code, config, or schema moved. Read:
  the row.

### 4.2 Deferred evaluations DE-60 to DE-77 that section 3 doesn't cover

Each read in its row of `docs/work-inventory.md`.

- **DE-60** (`:828`), the AM SETTLED line: in the impacts report's checked list.
- **DE-61** (`:829`): the planner agent's shell; agent tooling.
- **DE-62** (`:830`): the read cost of the options baseline; cost work.
- **DE-63** (`:831`): whether the contract freeze and the review cap cut overhead; process.
- **DE-64 to DE-68** (`:832-836`): the contract-freeze gate's own gaps; repo tooling.
- **DE-69** (`:837`): struck through.
- **DE-71** (`:839`): a cross-review of mech calendar steps 5 to 9, which shipped on 2026-09-14
  (3.15, row N); nothing is planned from it.
- **DE-72** (`:840`): the CBOE settle-time stamp, with no plan. If a plan is written it can move
  when ES and NQ show a settled line, and it belongs beside 3.7 and 3.8.
- **DE-73** (`:841`): a status request launches nothing; process.
- **DE-74 and DE-75** (`:842-843`): the narrative shadow path; unreachable while the flag is off, and
  due before it goes on (3.20).
- **DE-77** (`:845`): the instruction-cost audit; instruction files only.
- DE-70 is a stale line (section 6) and DE-76 became the net expectancy objective (section 2).

### 4.3 Rulings about process, routing, instructions, or cost

Each read in `tasks/operator-rulings.md`.

- 2026-09-23 routing, the review correction and reviews at critical points (`:7783-7889`): who
  implements, plans, and reviews.
- 2026-09-23 VP process (`:7890-7952`): how the VP work runs and where the diagnosis's VP fixes go;
  the content is 3.4.
- 2026-09-23 corpus flags (`:7953-7978`): the content is LIBRARY's section 8 (3.19).
- 2026-09-23 narrative walls to prompt guidance (`:7979-8001`): D598, inert.
- 2026-09-23 commits and pushes (`:8080-8109`), agents log from their first step (`:8143-8173`), the
  four stale plans corrected (`:8174-8191`, whose corrected STATUS lines are what section 3 quotes),
  and the Tower design changing session (`:8192-8225`).
- 2026-09-24 overhead cut (`:8347-8388`) and home-file versioning (`:8440-8465`).

### 4.4 Terminal chart plans, and investigations

Tower draws no chart, so a chart plan changes no Tower page. Where a STATUS line says "not
deployed", I checked ancestry against `6d933cb8`, the newest shipped-path commit under the
2026-09-23 image (section 1); each check is **measured** with `git merge-base --is-ancestor`, this
sweep.

- **D555 candle legibility** (`tasks/candle-legibility-d555-2026-09-10.md:3`, "OPTION A CLOSED …
  NOT DEPLOYED"): terminal chart. Code commits `68c245cf` and `4feaaa75` are ancestors, so option A
  shipped in the 2026-09-23 frontend build (mechanism, section 1).
- **CVD header badge, D386** (`tasks/cvd-badge-calibration-2026-08-24.md:5`): the terminal Flow
  page's DELTA module (`frontend/src/features/flow/modules/DeltaModule.tsx`). `delta_state` has one
  reader, the 30m row in `serialize_delta` (`src/booksmart/websocket/serializers.py:163`), and no
  Tower document names it. Both code halves are ancestors: `29e90e46` (backend), `ce06c232` and
  `d11d30a6` (frontend). The staged half is the three template edits (plan `:486-511`), and they
  never landed (**measured**): no `config/templates/*.yaml` carries `directional_30m` while all
  three carry `reward_floors:` (the control), `git log -S directional_30m -- config/templates` is
  empty, and the golden fixture has no `reward_directional_30m`.
  **inference (mechanism):** `configure_reward_floors` rebinds the floor only when the key is set
  (`src/booksmart/products/templates.py:526-527`), so all three products run the badge at the
  in-code 200 (`src/booksmart/indicators/delta/reward.py:53`), and ES (calibrated 480) and NQ (290)
  read GC's value. The plan's gate, an image that carries the field, has cleared by the ancestry
  above. Outside this sweep: the edit is written out at plan `:497-511`, and applying it is a
  `config/` deploy that needs its own in-container ordering check.
- **Fix B, `minute_bars` on the opening edge** (`tasks/fix-b-bar-axis-rebase-2026-08-20.md:3`,
  "BUILT AND REHEARSED, NOT DEPLOYED"): a stored-bar re-base, and Tower draws no bars. `c140041`,
  `6cb9911` and `fc51ec2c` (the last commit on migration 0037) are ancestors. The chain runs 0036 to
  0041 one step at a time (**mechanism**, each file's `down_revision`), and the database read 0041
  on 2026-08-25 (`tasks/cvd-badge-calibration-2026-08-24.md:55-56`) and 0047 after the 2026-09-14
  deploy (`tasks/usage-close-2026-09-14.md:129`) (**observed**). **inference:** 0037 has run.
  `alembic_version` wasn't queried in this sweep: the documented read passes `.env.prod` to compose,
  which this read-only brief rules out.
- **News mark** (`tasks/news-mark-plan.md:20`, "DEPLOY DEFERRED BY THE OPERATOR 2026-08-31"): part
  A is a chart mark, part B the actuals and headlines feed. Chart commit `969f22fc` is an ancestor,
  and so is every commit under `src/booksmart/news/` on main (**measured**): `git log
  6d933cb8..main -- src/booksmart/news` is empty, and the newest such commit, `a42c143c` (D478, the
  last part B fix), is an ancestor. **inference (mechanism, section 1):** both parts are in the
  2026-09-23 image and frontend build.
- **Resting column floor, D483** (`tasks/resting-column-display-floor-plan.md:4`, "NOT deployed"):
  the terminal's order-book column. `95e23ff1` is an ancestor.
- **Resting column window and cap** (`tasks/resting-column-window-and-cap-plan.md:9`, "PLANNED, not
  implemented"): the same column.
- **Heatmap work** (`tasks/todo.md:14`; `tasks/heatmap-zoom-bins-2026-09-04.md:3`;
  `tasks/heatmap-price-per-row-2026-09-10.md:3`; `tasks/heatmap-phase-3-2026-08-27.md:5`;
  `tasks/heatmap-continuity-2026-09-07.md:1`): the terminal heatmap.
- **NQ options poll** (`tasks/nq-options-poll-thin-2026-09-10.md:9-12`): log strings naming the
  failed CBOE leg; the thin poll's cause is still open and nothing in flight changes the NQ options
  card. `c193589c` and `2a0c5fa3` are ancestors.
- **Closed-market filter census** (`tasks/closed-market-filter-census-2026-09-21.md:1-11`): partial
  and read-only, "no changes recommended" (`:11`); the ruling it served is 3.14's.
- **Monitoring criticals** (`tasks/monitoring-criticals-2026-08-31.md:21-24`): "COMPLETE in the
  tree", to ride the 2026-09-01 batch; Telegram routing and alert tiers, which MONITOR draws as they
  are. The green commit `f9344157` is an ancestor, and `monitoring_critical: 24088` is in all three
  profiles since `563760be` (2026-09-06), with no uncommitted change under `config/profiles`
  (**measured**). **inference (mechanism):** profiles are read at process start, so the critical
  topic has been in force since the 2026-09-23 09:48:41Z start at the latest.
- **Signal redesign** (`tasks/signal-redesign-implementation-plan-2026-08-22.md:8466-8478`):
  "RECOMMENDATION DELIVERED, AWAITING THE OPERATOR" since 2026-09-01; no plan is in flight.
- **Signal diagnosis** (`tasks/signal-diagnosis-2026-09-20.md:13-23`): delivered; its open items
  live in 3.1 and 3.4.
- **Brief model switch** (`tasks/brief-model-flash-switch-2026-09-23.md:30`) and **narrative
  guidance** (`tasks/narrative-guidance-2026-09-23.md:44`): done and deployed (D596 in 3.15, D598
  in 4.1).
- **Resource review** (`tasks/resource-review-2026-09-10.md:5-6`) and **usage close**
  (`tasks/usage-close-2026-09-14.md:10`): cost and usage work.
- **Week-37 signal desk** (`tasks/signal-week-37-artifact-2026-09-14.md:15`, "CLOSED 2026-09-15"):
  its own artifact; the uncommitted HTML belongs to another session.
- **Gold roll research** (`tasks/gold-roll-date-research-2026-09-20.md:1`): complete; its dates are
  in 3.21.

### 4.5 Branches and worktrees

**measured** 2026-09-25, this sweep: `git branch --no-merged main` and `git worktree list`.

- Worktree branches merged into main: `ba-fade-promoted`, `ba-vote-off`, `hc1b-stage1`,
  `o4-reemission-split`, `regime-vol-ladder`, `tracker-intra-second`. Their work is in section 1's
  baseline or in the impacts report's checked list.
- Not merged, and covered: `candles-specialist` (3.1) and `book1-census` (3.2).
- `mech-calendar-p2-fixes`, `mech-calendar-step12`, `mech-calendar-rev89-fixes` and
  `script-fixes-2026-09-14`: `git cherry` finds every patch already in main.
- `mech-calendar-step12-dry` (5 commits) and `mech-calendar-p2-fixes-dry` (6): `git cherry` finds
  none in main by patch, but each commit's subject has a commit in main (for example `a688dd2e`,
  `c3e067f2`). They are other implementations of shipped work, not work in flight.
- `oc-test-run` (worktree `booksmart-oc`, 2 commits, no subject match in main): a Dnnn
  integrity-check script and its test; repo tooling.

## 5. Ranking: how much each change alters a Tower page

Ranked by how many pages a change reaches and how structural it is: a new card, count, or page ranks
above a changed value. The tag column is the PLANNED tag the 2026-09-25 ruling asks for, the plan
file and its state (`tasks/operator-rulings.md:8583-8586`); "plain" means draw it as true today.
The kind column says whether the trigger is ruled, a recommendation (taken or pending), a plan's own
decision, or proposed.

| # | Change (entry) | Pages and elements | PLANNED tag: plan file, state | Kind |
|---|---|---|---|---|
| 1 | Candlestick specialist (3.1) | SPECS: a seventh card, its three states, a 24h row. CASE: "N of 5 aligned", a fifth dimension, a `[CANDLES]` evidence line. PERF: an H12 funnel cell. SIGNALS: fewer emits and a new tier mix | `tasks/candlestick-specialist-plan.md`, halted, contract frozen | ruled |
| 2 | LIBRARY replaces SETUPS (3.19) | The whole page: 14 statuses, 4 tracks, the screen ledger with test counts, 259 live signals by family, confirmation candidates, corpus flags, the automated desk's triggers, ruled-out cells | The page is plain (`docs/strategy-library.md`, ruled, docs only); each row carries its own plan's tag | ruled |
| 3 | Mech placement path, and EP geometry (3.10) | SIGNALS: a Placement section on mech cards. PERF: most KPIs go from pending to populated. EP rows gain entry, stop, T1, and T2 | `tasks/placement-path-parse-plan.md`, waiting for a go. EP rows: `tasks/tower-autodesk-2026-09-23.md` 2.10 rows 4 and 5, waiting for a go | plan decisions; EP rows recommended |
| 4 | D581 filing, and the filing direction (3.6) | CASE: BREAK_ACCEPT files nothing today; under (a) its ledger lines return, and the filing fix flips the side of FLOW_ABSORPTION and RESOLVED_HOLD lines. PERF: the arms differ by GC 49 to 3 and NQ 87 to 10 at the gate | Today's arm (b) plain. (a) and the filing fix: `tasks/ba-vote-off-2026-09-22.md`, waiting for the operator's decision (C1, Q1, row 19) | (a) recommended |
| 5 | Edge confirmation round (3.3) | LIBRARY: 15 candidates with their geometry, sessions counted toward looks at 16 and 32, an interim table with no verdict | `tasks/edge-confirmation-2026-09-23.md`, frozen, held | ruled |
| 6 | Options fixes A and B (3.7, 3.8) | SPECS options card: trading-day DTE, a P/C dash, PC TREND `n/a`, a 0DTE reason, three event types gone, four OTM severities, the NET GEX change, `session_volume`, an `OTM` label, and on GC a new degraded reason. CASE: the options vote can move on all three products | `tasks/options-fixes-a-2026-09-18.md` and `tasks/options-fixes-b-2026-09-19.md`, waiting for a go (contracts not frozen) | ruled |
| 7 | Volume profile upgrade (3.4) | SPECS: volume_profile stops deferring at F8b (CONTINUATION, REVERSAL on a reclaim, BALANCE). CASE: R8's escape goes live. R3 levels with a lifecycle | `tasks/vp-upgrade-implementation-2026-09-22.md`, waiting for a go; layers 1 and 2 show nothing, F8b needs its own go | recommended |
| 8 | Divergence gate (3.5) | CASE: a modifier line naming the diverging timeframes. SIGNALS: one conviction step lower | `tasks/divergence-gate-2026-09-22.md`, frozen, waiting for a go | recommended, taken |
| 9 | Plan geometry (3.11) | SIGNALS: wider stops and a `min_size` stop source. PERF: an era edge | `tasks/plan-geometry-2026-09-22.md`, frozen, waiting for a go | plan decisions |
| 10 | Range presets in market time (3.14) | Every range picker on SPECS, PERF, SIGNALS and MONITOR: session-counted presets, and a greyed state reading "market calendar not loaded" | `tasks/range-presets-market-time-2026-09-21.md`, waiting for a go (D-RP1 to D-RP3 first) | ruled direction |
| 11 | BOOK-1 census (3.2) | LIBRARY: BOOK-1's three checks by bucket and slot. Route A only: a FAILED_AUCTION type on SIGNALS, PERF, and the EP card | `tasks/book1-screen-2026-09-24.md`, frozen; census done (`d1aef1a7`, after this sweep); route A recommended, waiting for a go | census ruled; route A recommended |
| 12 | Options REVERSAL (3.9) | LIBRARY: three candidates, five buckets, 54 tests. SPECS and CASE: a REVERSAL state and vote, not before about 2026-11-06 | `tasks/options-reversal-2026-09-24.md`, held | recommended, taken |
| 13 | Panel unblind (3.12) | SPECS: the flow duo reads `STALE_CLOCK` apart from `WARMING`; a failure-class line in the 24h digest | `tasks/panel-unblind-2026-09-22.md`, frozen, waiting for a go | ruled |
| 14 | MONITOR (3.13) | D580's dark-against-peers tile and CRITICAL (plain). Phase B: a contract and days-to-expiry tile, two rules. D563: a stack-down page reaches Telegram only | Phase B: `tasks/platform-freeze-fix-plan-2026-09-18.md`, waiting for a go. D563: `tasks/d563-autoheal-alert-2026-09-13.md`, held | plan decisions |
| 15 | Quarterly roll (3.21) | MONITOR: the served contract and days to expiry. Every page's contract code at each hand roll. PERF: an era edge per roll | Pins plain. Phases B and C: `tasks/platform-freeze-fix-plan-2026-09-18.md`, waiting for a go | plan decisions |
| 16 | Shipped since the old mockup (3.15) | D548's gate name, D573's era, O4's fields and a withheld mark, calendar lines, D596, `CLOSED` and the ATR reason, the D565 header, D580, D581 | plain | shipped |
| 17 | Proposed only (3.20) | Combination screen rows, per-setup emitters, the chat, `generate_brief` (F1, F2), VALUE_* reading zero, a narrative paragraph | `tasks/combination-ideas-2026-09-24.md`, waiting for the operator's selection; the rest have no plan | proposed |
| 18 | ATR null at reopen (3.16) | CASE and PERF: ATR blank for 3 h 45 min after the reopen | Plain today; the fix is `tasks/atr-null-daytime-2026-09-11.md`, held | diagnosed |
| 19 | MT5 journal (3.18) | JOURNAL: deal times one hour off between 2026-10-25 and 2026-11-01 if the broker runs US DST | Plain; H7 (`tasks/todo.md:2881`) is the operator's, due before 2026-10-25 | live |
| 20 | Prompt refresh (3.17) | Text an LLM writes, not a page's structure | `tasks/ai-prompt-refresh-2026-09-06.md`, waiting for a go (no plan for the batches) | decided |

### 5.1 Wire and client changes the mockup's data layer will meet

- HELLO gains `product.market_hours` (3.14, RP1).
- UOA sends `SHORT_DATED_OTM` as `"OTM"`, not `"SPIKE"` (3.7, A3); **measured** still `"SPIKE"` at
  `src/booksmart/websocket/serializers.py:604`.
- Options B: `pc_ratio` is null at zero call volume; the 0DTE bucket goes out unavailable with the
  ledger's reason string; `SKEW_SHIFT`, `UNUSUAL_RATIO` and `ACCUMULATION` leave the wire and the
  frontend vocabulary; the UOA event gains `session_volume`, and the vol/OI ratio renders a dash at
  zero OI (3.8).
- The flow duo's `agreement` gains `"STALE_CLOCK"` (3.12).
- Mech rows carry `placement_path` (3.10). **mechanism:** the serializer already passes the key
  through (`serializers.py:386`, `_PASSTHROUGH_KEYS`, with `placement_path` at `:389`).
- Specialist rows with `specialist_key='candles'` (3.1); the terminal's `specialistCycle.ts` is a
  fixed list, so Tower renders that card itself.
- New values: a stop source `min_size` (3.11), an options state `REVERSAL` (3.9, Phase 3), and an
  episode type `FAILED_AUCTION` (3.2, route A only).
- Phase B puts the served contract, `days_to_expiry` and `days_until_roll` on the boot line and on
  `ActiveInstrumentInfo` (3.21). **mechanism:** HELLO sends `product.contract` and `roll_epoch` from
  the provider, not that object (`src/booksmart/websocket/hello.py:69-72`), so the served contract
  is on the wire today and a days-to-expiry figure reaches Tower through phase B's
  `contract.days_to_expiry` metric (3.13) unless the plan adds a HELLO field.
- Already shipped: `reemission_class`, `reemission_seconds_since_flip` and `reemission_suppressed`
  on every mech signal (3.15, O4).
- The WebSocket `generate_brief` action runs the LLM brief path and never replies until F1 and F2
  are applied (3.20).

### 5.2 Era edges PERF needs

- 2026-09-12: D548's floor rejection (impacts row G).
- 2026-09-14, two deploys 41 minutes apart. The image of 15:53:45Z from `434905ec` (containers
  15:54:03Z) brought the mech calendar lines (impacts row N;
  `tasks/signal-week-37-artifact-2026-09-14.md:35-44`). The image of 16:34:44Z from `af81482a`
  (containers 16:34:57Z) brought D565's fade on all three products (`docs/work-inventory.md:615`;
  `docs/signal-review/2026-09-20/past-week.md:10`). **measured:** the fade commits `7770a8fc` and
  `0afe7886` are ancestors of `af81482a` and not of `434905ec`.
- 2026-09-22 20:20:40Z: GC's options chain narrowed to $120 around spot (D590); GC's
  options-derived figures only.
- 2026-09-23 09:48:25Z: D573's intra-second crossing, D581's filing off, and O4's re-emission
  split.
- Still to come, each at its own deploy: candles, placement path, plan geometry, divergence, panel
  unblind, options A and B, VP F8b, and every hand roll of a contract.

## 6. Disagreements and stale lines

Where two documents disagree, each item says which one I trust and why.

1. **Why the edge confirmation script waits.** `tasks/tower-autodesk-2026-09-23.md:459-461` (and
   its summary at `:80`) says the script "waits on the Go quota", citing the plan's `:151`, and
   impacts row E (`tower-state-and-impacts.md:169`) agrees. The plan's `:151` now reads "HELD at the
   plan by operator ruling 2026-09-24", and the register holds that ruling
   (`tasks/operator-rulings.md:8226-8245`). **measured** (`git log`): the hold commit `32376ae1` is
   2026-09-24T05:02:52+02:00, the autodesk commit `a04ce2c4` is 05:17:50+02:00, and the plan's last
   commit, `6924f269` at 08:22:38+02:00, keeps the hold. I trust the plan and the register: the
   hold is the operator's word, and the plan is the later file. The quota was refusing as well
   (plan `:157-159`), but it no longer decides when the script is built.
2. **"Not deployed" lines that are stale.** Each commit below is **measured** as an ancestor of
   `6d933cb8` (section 1), so the work is in the 2026-09-23 image or frontend build:
   `tasks/ba-fade-plan-2026-09-13.md:4` (`0afe7886`; D581's row also found the fade live from the
   2026-09-14 image); `tasks/candle-legibility-d555-2026-09-10.md:3` (`68c245cf`, `4feaaa75`);
   `tasks/cvd-badge-calibration-2026-08-24.md:5`, both code halves (`29e90e46`, `ce06c232`,
   `d11d30a6`), though its staged template half is still unapplied (4.4);
   `tasks/fix-b-bar-axis-rebase-2026-08-20.md:3` (`c140041`, `6cb9911`, `fc51ec2c`, with the
   database observed past 0037, 4.4); `tasks/news-mark-plan.md:20`, both parts (`969f22fc`,
   `a42c143c`); `tasks/resting-column-display-floor-plan.md:4` (`95e23ff1`);
   `tasks/nq-options-poll-thin-2026-09-10.md:21` (`c193589c`, `2a0c5fa3`);
   `tasks/monitoring-criticals-2026-08-31.md:21-22` (`f9344157`, and the profile line since
   `563760be`). Also `tasks/tracker-intra-second-2026-09-18.md:89-90`: impacts row H measured its
   ancestry, and this sweep measured its branch merged.
3. **DE-70** (`docs/work-inventory.md:838`) says `ba_flip_promoted` "is the live definition". Since
   2026-09-23 09:48:25Z the running images file nothing for BREAK_ACCEPT
   (`tasks/ba-vote-off-2026-09-22.md:8-10`), and D589's C2 found fade-on with filing-off emitting the
   same 324 as `ba_off` (`docs/work-inventory.md:607`). So the live definition is filing off. The
   impacts report cites DE-70 at `:837`, which is DE-69's line now.
4. **Divergence at 1h.** The ruling reads 5m to 30m and leaves 1h to the replay
   (`tasks/operator-rulings.md:7464-7469`); the frozen plan reads 5m to 1h
   (`tasks/divergence-gate-2026-09-22.md:23`, `:119-123`). The plan came after the ruling and is
   frozen, so the mockup follows it.
5. **How D581's filing comes back.** `tasks/ba-vote-off-2026-09-22.md:14-17` routes (a) through a
   code default and a rebuild; `docs/vp-upgrade-design-2026-09.md:87-89` says the template key
   "takes effect on the next process start". **mechanism:** D581 put the key on `EpisodesTemplate`
   (`docs/work-inventory.md:615`), and its commit `d138f098` is in the running image (D589's row,
   `:607`), so the template route exists. Both routes need the operator's decision; for Tower the
   only difference is when it shows, a process start rather than a deploy.
6. **What the impacts report leaves out.** Older than the report and not in it: D580; options A;
   options B beyond migration 0048 (row U); the roll's pins and dates, since row R covers phase B
   only (`:182`). Newer than the report: BOOK-1, options REVERSAL, LIBRARY and every 2026-09-25
   ruling. The filing direction is in the autodesk's 2.11 row 19
   (`tasks/tower-autodesk-2026-09-23.md:664`), not in the impacts rows.
7. **Range presets' reach.** Impacts row S (`:183`) names "the PERF and MONITOR range pickers". The
   ruling covers every date-range selector, "even in intel with the signals"
   (`tasks/operator-rulings.md:7046-7078`), and the plan counts 11 importers of `RangePicker`,
   `SpecialistsPage.tsx` and `SignalBoard.tsx` among them
   (`tasks/range-presets-market-time-2026-09-21.md:133`). I trust the ruling and the plan, which
   measured the importers.
8. **Divergence and the cumulative_delta card.** Impacts row J (`:174`) lists "SPECS: the
   cumulative_delta card"; the plan keeps that leg's state unchanged (`:24-25`, `:254`) and puts
   the visible change in CASE's rule lines (`:258-262`). The card changes only if it draws the new
   input, so the mockup tags the CASE line, not the card's state.
9. **Line drift in impacts row R** (`:182`): it cites the platform-freeze CONTRACT at `:130` and
   phase B at `:147-154`; after the APPLIED block they sit at `:144` and `:161-168`.
10. **Feed lag's STATUS is older than its own gate.** Last updated 2026-09-23 05:43Z
    (`tasks/feed-lag-2026-09-22.md:4`), before the discriminator was due (`:66-84`), so the file
    doesn't say whether D590's band stays or whether D591 is built.
11. **"complete" is the plan, not the build**, for `tasks/placement-path-parse-plan.md:4` (**measured**:
    `orchestrator.py:4277-4279` has no `entry_price` fallback), `tasks/options-fixes-a-2026-09-18.md:4`
    (**measured**: `serializers.py:604` still maps `SPIKE`) and `tasks/plan-geometry-2026-09-22.md:153`
    (its own `:177-181` says nothing is implemented).

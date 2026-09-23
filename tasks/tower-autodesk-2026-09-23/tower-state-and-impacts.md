# Tower: state of the design, and the work that changes it

Research leg 1 of the Tower two-desk design task. Base commit `cf56b9b4`; line citations are
against that revision unless a file is untracked, in which case they are against the file on disk
at the LAST UPDATED stamp. `git diff --stat cf56b9b4 HEAD -- src alembic frontend
docs/tower-mockup.html tasks/tower-inputs.md tasks/intel-app-design-2026-09-01.md` was empty at
13:15Z, so the product anchors below also hold on `fba9e876`. Labels: **measured** (a command or
read I ran, cited), **mechanism** (what the code or document does, read from source), **observed**
(seen, not tested).

## STATUS

- **STATUS:** complete
- **LAST UPDATED:** 2026-09-23T18:25:36.1798164Z
- **DONE:** report file created; PART 1 written (tab map, plan status, open questions and owners,
  what Tower reads, the textbook). Reconciled with `from-tower-session.md` (cited, not
  re-derived): section 1.7. PART 2 written (re-dispatch 3): 21 rows A to U against `1f868eb3`,
  a checked-no-change list, and two design consequences (eras, population). PART 3 written
  (390 words). Summary written (389 words). Nothing committed, by the brief.
- **NEXT:** none for this leg. One check no leg has run: PART 2 row A's refuting query, which needs
  the database route this leg doesn't have.
- **OPEN:** the operator's five questions at the close of PART 3. None of this leg's own.

## PART 1. Tower as designed today

### 1.1 What Tower is

Tower is a planned, read-only single-page app that takes the Intel tab out of the terminal and adds
monitoring and signal performance. Shape S1: a second SPA on the existing WebSocket contract plus
four read-side additions in booksmart (`tasks/intel-app-design-2026-09-01.md:244`, ruled
2026-09-02 as D496). The name was ruled on 2026-09-02 (`:246`, `:254-256`). The 2026-09-11 redo
keeps both halves of the request, building Tower and removing Intel from the terminal
(`tasks/tower-design-2026-09-11.md:42-48`), and its TD1 revises the packaging: same repo, no npm
workspace, `apps/tower` and `packages/kit` under `frontend/` resolved by path aliases (`:27-32`).
Nothing of it is built: Glob `frontend/{apps,packages}/**/package.json` returns nothing.
**measured** (the Glob) and **observed** (the documents).

### 1.2 The tab and page map

The rail today is CASE, SPECS, MONITOR, PERF, then a spacer and SETUP (`docs/tower-mockup.html:295-301`).
The design brief names the second tab SPECIALISTS (`tasks/intel-app-design-2026-09-01.md:191`); the
mockup abbreviates it (`:297`). The top bar carries the product switch, a SAMPLE DATA chip and the
connection state, `LIVE · /ws/gc · contract v2` (`:289-290`). Every figure in the mockup is sample
data (`:289`, `:552`). **observed**

| # | Tab | Purpose | Panels (mockup lines) | Data it reads | On the wire today? |
|---|---|---|---|---|---|
| 1 | **CASE** | "The argument about the tape" (`intel-app-design:174`): long case against short case, who leads, how the directive was built, whether an open thesis is failing | Strip: regime, bias, conviction, gate state, session and killzone, ledger freshness (`:307-314`). Long and short case: score, 6-hour sparkline against the threshold, evidence rows (episode type, verdict, level, signed weight, age with decay fade), the ledger's changelog sentence (`:317-333`, `:353-367`). Adjudication: lead margin, gate BALANCED / LONG LEADS / SHORT LEADS / ARMED / EMITTED, freshness, last emit (`:335-351`). Cascade: six finding tiles, four dimension votes, directive with regime, bias, conviction, primary and two alternatives, invalidation, R1 to R8 chips (`:370-409`). Thesis under attack: own and opposing case since entry, INTACT / UNDER ATTACK / REVERSAL SETTING UP / REVERSED, "never an order" (`:411-430`) | Bias ledger gate rows (`ledger_gate_decisions`, `:336`); `pattern_episodes`; `specialist_findings`, `fusion_panels`, `mech_directives`; `signal_events` for the open signal | Partly. Episodes, findings, fusion and signal events are domains. The ledger is not, and `mech_directives` serializes a lean subset, so the scales, the adjudication and the directive's hypotheses and rules need additions 2 and 1 (section 1.5) |
| 2 | **SPECS** | The per-cycle specialist view, reworked to the cascade reading (`intel-app-design:191-194`) | Cycle navigator with time travel; six specialist tiles with state, bias, confidence, trajectory, the arithmetic one-line, and "sees" provenance chips (`:435-449`). Dimensions and fusion: the four votes, long and short alignment, dominant side, shared level, cache counts (`:452-468`). 24-cycle heatmap of bias per specialist (`:470-474`). Health tiles moved to MONITOR (`:473`) | `staging_specialist_findings`, `staging_fusion_panels`, `mech_directives`, briefs | Yes. "Redesign only" (`intel-app-design:231`) |
| 3 | **MONITOR** | Shared across products: what went wrong, ranked by severity, over a date range (`intel-app-design:195-198`) | Range picker; alerts ranked CRITICAL, WARNING, time, with metric, value, threshold, product, fired, thread (`:479-506`); severity by day (`:509-513`); specialist health tiles (`:514-524`); component grid of feed, bridge, DB, options, recorder, event loop and memory per product (`:528-540`) | `monitoring_alerts`, 365-day retention (`:484`), which does not exist; `system_metrics` gauges (`:529`); `staging_specialist_findings` for health (`:521`) | No. All of it is addition 3 |
| 4 | **PERF** | Signal performance under the locked P1 to P10, every figure with n and an evidence label (`intel-app-design:199-203`, `:272-274`) | Range with a LIVE preset (`:545-551`); KPI row: emitted, activated, T2 hit rate, loss and scratch, expectancy, median MFE and MAE, time to T2 (`:554-563`); funnel by `signal_attempts.outcome` (`:566-578`); breakdowns by product, tier, recipe and session, regime later (`:579-606`); cumulative modelled R (`:610-614`); MFE and MAE histogram (`:615-619`); timing (`:620-629`); live board, the SignalBoard rehomed (`:632-642`); episode verdict rates by type (`:645-658`); the P1 to P10 definitions (`:659-672`) | `signals`, `signal_attempts`, `signal_events`, `placement_path`, 730-day retention (`:550`); `pattern_episodes` | Rows yes (`signal_attempts`, `signal_events`, `pattern_episodes` are domains); the aggregates no. That is addition 4 |
| 5 | **SETUP** | Settings, not content | Appearance: theme, product tint, up/down palette. Connection: LIVE or MOCK source, endpoints `/ws/gc /ws/es /ws/nq`, contract v2, retention, session token (`:677-697`) | None | n/a |

### 1.3 Status of the plan

| Artifact | State | Evidence |
|---|---|---|
| Request and assessment, `tasks/intel-app-design-2026-09-01.md` | Tracked. Its sections 1 to 3 are superseded by the 2026-09-11 brief, but only the untracked brief says so: the SUPERSEDED line was taken out of the tracked file on 2026-09-11 so the deploy gate would pass, to be put back when the new brief is first committed | `tasks/tower-design-2026-09-11.md:16-21`, `:52-54`; the tracked file's STATUS (`:3-42`) carries no SUPERSEDED line. **observed** |
| The nine rulings of 2026-09-02 (D496) | Ruled. S1, same repo, the name, specialists UI out and runtime dormant, five terminal rail sections, reversal as a displayed state, alerts persisted at the fire site, n and a label on every figure, mockup before plan. All nine were recommendations, so they stay the recommender's (D298) | `tasks/operator-rulings.md:3885-3924`; `intel-app-design:242-261`. **observed** |
| P1 to P10 | Locked 2026-09-02, HIT on T2 (the operator's change); NO T2 handling is an assumption, overrulable (TO4) | `intel-app-design:263-287`; `operator-rulings.md:3967-3993`. **observed** |
| Mockup, `docs/tower-mockup.html` | Written and published 2026-09-02 (`907c684b`). "The VISUAL CONTRACT, not a build", pending the operator's read (TO1) | `intel-app-design:18-27`; `tower-design:63-64`; `git log --diff-filter=A`. **measured** |
| Design brief, `tasks/tower-design-2026-09-11.md` | UNTRACKED, 92 lines, STATUS IN PROGRESS. Only the TD1 notice and section 1 exist; sections 2 to 9 are not written; rows 1.3 and 1.4 declare themselves stale (`:7-9`); no artifact published (`:25`). The two Cline checkpoint commits that carry the file, `97f572e9` (2026-09-15) and `908e22cc` (2026-09-19), hold the same 92 lines, so no fuller version exists anywhere. The session that wrote it was stopped from resuming sections 2 to 9 on 2026-09-13 and did not come back to it | `git show --stat` of both checkpoints; `tasks/lessons.md:10137-10150`. **measured** |
| Implementation plan | NOT written. The Codex plan leg (`tasks/tower-plan-codex-brief-2026-09-11.md`, untracked, 192 lines) was never launched (`tower-design:5-6`), and no `tasks/tower-plan-*.md` exists. The leg is now impossible: Codex has been gone since 2026-09-12 | `operator-rulings.md:5947-6007`. **measured** (Glob) |
| Review | None. No plan exists to review | as above |
| Frozen | No. No `## CONTRACT` block exists in either file; the freeze rule (2026-09-12) postdates the brief and applies forward | Grep of both files. **measured** |

### 1.4 Open questions and who owns them

| Id | Question | Owner | State |
|---|---|---|---|
| TO1 | The operator's read of the mockup | Operator | Open since 2026-09-02 (`tower-design:63-64`; codex brief `:45`) |
| TO4 | NO T2: signals with fewer than two targets counted apart and left out of the rates | Operator may overrule; the assumption is the design author's | Open (`tower-design:60-62`; `intel-app-design:39-41`, `:268-270`) |
| TO11 | Plan leg 2: `opus-planner` at max or `fable-planner` at xhigh | Operator | Closed 2026-09-11 as Codex plus Fable (`tower-design:22`), then overtaken: Codex left on 2026-09-12 and the council became `opus-planner` max plus `fable-planner` xhigh (`operator-rulings.md:5998-5999`); since 2026-09-23 reviews route to Opus 5.5 at high (`AGENTS.md`, routing bullet). **OBSOLETE** as written |
| TO2, TO3, TO5 to TO10 | Unknown | Operator ("Product, visual, and wording calls", `tower-design:92`, "Section 5") | Numbers only. The codex brief says "Section 5, TO1 to TO11, belongs to the operator" (`codex brief:23`), but section 5 was never written, so eight TO questions have no text on disk. **observed** |
| TD1 | Placement under `frontend/` with path aliases | Design author's recommendation; operator can overrule (`tower-design:27-32`) | Written |
| TD2 to TD14 | Unknown | Design author | "Decided" per the codex brief (`:20`), which cites TD13 (`:102`) and TD14 (`:118`), but section 3 was never written. Treat as undecided (addendum). **observed** |

Two further rows in the brief are stale by its own account and are now wrong in a second way:
1.3's implementer row (Muse) and 1.4's plan legs (Codex, Muse building). Since 2026-09-23
implementation runs on DeepSeek V4.1 Flash through opencode Go and reviews on Opus 5.5 at high
(`AGENTS.md`, the implementation-routing bullet). **OBSOLETE.**

### 1.5 What Tower reads

Transport is the existing WebSocket contract, `/ws/gc`, `/ws/es`, `/ws/nq` behind caddy (mockup
`:691`), and history arrives through `get_history` domains registered in `DOMAINS`
(`src/booksmart/websocket/history_api.py:819-1002`). **mechanism**

| Need | Store | Today | Evidence |
|---|---|---|---|
| Specialist findings, fusion panels, staging briefs, briefs | `booksmart_data` staging tables, `market_briefs` | Domains exist | `history_api.py:918`, `:935`, `:943`, `:951`; wire columns `:1008-1026`. **mechanism** |
| Mech directive | `staging_mech_directives` | Domain exists, LEAN: seven fields only (generated_at, cycle_id, panel_id, brief_mode, bias, brain_bias, match_bias) | `:775-794`, `:961`. **mechanism** |
| Addition 1: directive's conviction, primary_p, alternatives, rules_fired, digest | same table | **Not built**. The cascade and the CASE strip's conviction need it | `intel-app-design:151`; normalizer above. **measured** |
| Signal attempts (funnel), signal events (outcomes), regime transitions, pattern episodes | `booksmart_data.signal_attempts`, `signal_events`, `regime_transitions`; `public.pattern_episodes` | Domains exist | `:910`, `:972`, `:983`, `:994`; `pattern_episodes` wire columns `:1033-1046`. **mechanism** |
| Addition 2: ledger gate rows and a live `LEDGER` topic | `ledger_gate_decisions` | Table EXISTS (migration 0043, `c5b21979`, 2026-09-01), written by `_store_gate_decision` from `_flush_ledger` (`src/booksmart/episodes/runner.py:726`, `:786`); **no domain and no topic** | `DOMAINS` has no ledger key; Grep `"LEDGER"` over `src` and `frontend` returns nothing. **measured** |
| Addition 3: alerts persisted at the fire site, their domain and topic, and a `system_metrics` domain | `monitoring_alerts` (new), `system_metrics` | **Nothing exists**. The migration number the design names is taken twice over: 0042 (`intel-app-design:153`), then 0047 (`tower-design:79`); the chain at `cf56b9b4` ends at `0047_narrative_shadow_envelope.py` (`190ef5b1`, 2026-09-14), so the next is 0048. **WRONG** | Grep `monitoring_alerts`, `MONITORING_ALERT` over `src`, `alembic`, `frontend`: zero; `git ls-tree cf56b9b4 alembic/versions/`. **measured** |
| Addition 4: `get_signal_performance` computing P1 to P10 server-side from `attempts.summarize()`, `outcomes.summarize_signal_events()` and `placement_path` | existing tables | **Not built** | Grep zero. **measured** |

Two rules Tower inherits and must keep under any redesign: it never evaluates the ledger, because
`emission_check` spends a confirmation, and it never re-implements the ledger arithmetic in
TypeScript (`intel-app-design:156-159`). **mechanism**

### 1.6 The textbook folder

`docs/booksmart terminal textbook/` is untracked (`docs/*` is ignored) and is a PLAN for a
BookSmart textbook: 68 chapters in 9 parts with 52 system rows (its
`tasks/booksmart-tower-plan-status.md:3-8`). Its tower files, all dated 2026-09-11, add Part VIII,
"BookSmart Tower: cases, evidence, monitoring and performance", chapters 59 to 64
(`booksmart-textbook-plan.md:550-594`), and system rows S45 to S52 (`:697-704`). They teach the
SAME Tower, sourced from `tasks/tower-design-2026-09-11.md`, `docs/tower-mockup.html` and
`intel-app-design` section 3.1 at HEAD `649f34ca`, and label it "intended design", never shipped
(`:72-74`, `:106-110`). It is not a design authority and not a second product. Two things to know:
its inventory puts the live board and the health tiles under SPECS (`docs/booksmart-tower-inventory.md:22-26`)
where the mockup puts them on PERF and MONITOR, and its Part VIII is built on the four-tab
single-desk shape, so the two-desk direction makes that part stale. **observed**

### 1.7 Reconciled with the Tower session's answer

The Tower session answered in `from-tower-session.md` (committed `c166e03c`, read in full). It
carries decisions that exist only in that session's transcript, so they are cited here, not
re-derived. Where it and sections 1.1 to 1.6 differ, the table says which reading stands. What it
calls CONTEXT-ONLY lives in transcript `2d38f8b0` at lines 5154 and 5393 (`from-tower-session.md:7-9`)
and binds nothing until a plan writes it down, so the addendum's rule still holds for the design
file itself: its unwritten sections are not decided.

| Topic | What the Tower session says | Effect on PART 1 |
|---|---|---|
| TD2 to TD8 | Kit contents; one vitest config; copy, deploy, verify, then remove; a Caddy `/tower/*` route to a new read-only mount; a deploy that keeps both rollbacks; sign-in unchanged; hand-drawn SVG charts and no chart library (`:19-21`). CONTEXT-ONLY | Replaces "Unknown" in 1.4's TD2-TD14 row. TD8 also retires the uPlot fallback (`intel-app-design:207`) |
| TD9 | Items 1 to 4, none built (`:22-27`) | The same four as 1.5's additions 1 to 4, in the same order. One detail 1.5 lacks: item 1 is a `_WIRE_COLUMNS["mech_directives"]` entry that keeps `inputs_json` off the wire (none today at `history_api.py:1007`), so widening the directive domain names its columns rather than passing the row |
| TD10 to TD14 | Design system, the removal's scope, browser checks, test resilience, integration (`:28`). CONTEXT-ONLY | Replaces "Unknown" in 1.4 |
| Phases P0 to P7 | P0 kit prefactor; P1 copy CASE and SPECIALISTS; P2 hosting and deploy; P3 Intel removal; P4 TD9 items 1 and 2; P5 CASE and SPECIALISTS redesign; P6 MONITOR, needing item 3; P7 PERFORMANCE, needing item 4 (`:29-31`) | New to this report. The names collide with the performance definitions P1 to P10, so from here "phase P6" is a phase and a bare "P6" is a definition |
| F1 to F44, an 18-item contract | Premises measured 2026-09-11 (`:32`). CONTEXT-ONLY | Twelve days old and on no disk; a restarted plan re-measures them |
| TO1 to TO11 | All eleven are the operator's. Four carry a recommendation: TO3, direction-only colour with a word or shape on every coloured state; TO6, a Caddy 308 from `/{gc,es,nq}/intel` to `/tower/<product>/case`; TO9, accept the separate-tab passphrase; TO10, a same-tab link in each rail (`:34-52`) | Replaces 1.4's "TO2, TO3, TO5 to TO10: Unknown" row. The owner is unchanged, the four recommendations are the Tower session's (D298), and TO11 is the only one closed |
| Stale list | `design:5-24`, the review cadence, `design:74` (CONTRACT), `design:79` (0047), `intel` sections 1 to 3 unmarked, the mockup's age, SETUP is settings (`:61-78`) | Agrees with 1.3 to 1.5 and adds two things this report lacked: the Muse and Codex routes named at `design:73`, `:87`, `:90`, and the unruled question of whether the 2026-09-12 build split survives the 2026-09-23 routing (`:63-66`) |
| State of the plan | Paused until the operator restarts it; this report's delta lands in its files then (`:123-124`) | Agrees with 1.3 |

Three corrections to the answer, measured today:

1. **Two `intel` citations are off.** Migration 0042 is at `intel-app-design-2026-09-01.md:153`, not
   `:156`, and the uPlot fallback is at `:207`, not `:208-210` (`from-tower-session.md:75-76`).
2. **"0048 is free" is true of files only** (`:70-71`), and so is 1.5's "the next is 0048".
   `tasks/options-fixes-b-2026-09-19.md` B8 already names `0048` for a `session_volume` column on
   `public.uoa_events` (`:95-101`), and that plan renumbers itself if the number is taken first
   (`:4001-4003`). Neither plan is frozen, so the Tower session's rule stands: allocate at freeze.
3. **"The other five worktrees" (`:91-92`) are eight, and six of them are already in `main`.**
   `git worktree list` shows eight besides `main`. `git branch --no-merged main` lists two of their
   branches: `candles-specialist`, one commit ahead (`refactor(hilo)`, its step A1), and
   `oc-test-run`, two ahead (a D-number collision checker, not Tower). `ba-fade-promoted`,
   `ba-vote-off`, `hc1b-stage1`, `o4-reemission-split`, `regime-vol-ladder` and
   `tracker-intra-second` are merged, so their Tower impact is read off `main` in PART 2.
   **measured**

## PART 2. Work that changes what Tower shows

Cites `1f868eb3`. `git diff --stat cf56b9b4 1f868eb3` over PART 1's paths, and `git diff --stat
1f868eb3 ca0e9c85` over every file cited below, were both empty at 18:17Z, so PART 1's anchors hold
here too. **measured.** Ancestry is `git merge-base --is-ancestor <sha> 7d3fe6ae`, where `7d3fe6ae`
is the commit leg 3 found running in all three containers (created 2026-09-23T09:48:25Z,
`forks/feature-inventory-planned-and-in-progress.md` §1). Leg 3 observed the containers; I measured
the ancestry. `rulings` is `tasks/operator-rulings.md`, `mockup` is `docs/tower-mockup.html`, `wi`
is `docs/work-inventory.md`, and `intel` is `tasks/intel-app-design-2026-09-01.md`.

| # | Item and plan file | Status | What it changes | Tower tab, panel or definition | Verdict |
|---|---|---|---|---|---|
| A | Mech placement path. `tasks/placement-path-parse-plan.md` (rev 1, 2026-09-07) | **Planned.** Its D1 point-zone fallback isn't in `src/` | No mech signal can carry `placement_path`. The only writer is `orchestrator.py:4292`, in `_init_placement_path`. That function returns when `_ENTRY_RE` (`^\s*ENTRY\s+ZONE\s*:`, `:201-204`) matches nothing (`:241-245`). The mech `raw_response` is the directive block (`:3648`, `:3657`), and no code in `src/` writes an `ENTRY ZONE` line. **mechanism** | PERF: every KPI except Emitted (`mockup:554-563`). Live board: its state comes "from placement_path" (`:633`), so State, "touched" and MFE/MAE (`:637`) all fail. Definitions: P1, P2, P4, P5, P7, P8, and P3's HORIZON_60M scratch. `signal_events` still records hits and stops, which is what the weekly review scores, but that is not P3 | **WRONG** against production. These figures have no mech population. Refuting query (not run; this leg has no database route): `select payload->>'ai_provider', count(*) filter (where payload ? 'placement_path'), count(*) from booksmart_data.signals where generated_at >= '2026-09-01' group by 1;`. This qualifies `signals-and-edge.md:289` |
| B | EP family outcomes. No plan (`signals-and-edge.md` §1.9, §1.11) | **Shipped** as it stands | EP signals carry `trigger` and `payload.episode_type`. They have no entry, stop or targets, no `signal_events` and no `signal_attempts` rows (leg 2, cited) | PERF KPIs, the funnel, the live board, P1 to P9. Only P10 covers episodes | **Different.** The design never counted EP signals. P9's emission rate leaves them out by construction. **mechanism** |
| C | Break-accept files nothing. D581 in `tasks/ba-vote-off-2026-09-22.md` (merge `d138f098`). D565 in `tasks/ba-fade-plan-2026-09-13.md` | **Shipped.** Containers run `file_break_accept False` and `fade_promoted_break_accept True` (leg 3, observed). D589 had held this deploy on the operator's C1 and Q1 (`wi:606`, per leg 3) | `_signed_weight` returns None for every BREAK_ACCEPT event (`ledger.py:551-552`). That makes the fade's `filing_side` (`:346-354`) moot: no case moves on BA. The plan's replay: emits fell 595 to 324 and T3 went -0.01 to -0.30 R. The 301 removed emits carried +0.30 R, z +3.2 (`ba-vote-off-2026-09-22.md:232-251`, measured by that plan) | CASE: the evidence table (`mockup:323-328`), the long-case score and its changelog. PERF: which EP signals exist. P10 is unaffected, because detection continues | **WRONG.** `:327` credits `BREAK_ACCEPT PROMOTED 3,405.0 +0.06` to the long case, and production can no longer file BA on either side. **mechanism.** DE-70 says `ba_flip_promoted` "is the live definition" (`wi:837`), and that has also been false in production since 09:48Z |
| D | Candles specialist. `tasks/candlestick-specialist-plan.md` rev 2 | **Held.** FROZEN 2026-09-22 and HALTED. The worktree is held at `92223a2b` (`rulings:7616`) | Three changes. A seventh finding row every cycle (`:27`). A CANDLES vote, which takes `DIMENSION_COUNT` from 4 to 5 (`:30`). A hard gate, H12, that denies on the 15m control state (`:31`) | SPECS: needs a seventh card (`tasks/tower-inputs.md:18-23`). CASE cascade: "six findings → four votes" (`mockup:371`), the tiles (`:374-379`), the votes (`:383-386`) and "2 of 4 aligned" (`:387`). PERF: the funnel's gate list | **OBSOLETE on ship.** The cascade hard-codes its counts and a 4-point alignment scale. Build them from the dimension list instead. **mechanism** |
| E | After-cost objective and the confirmation round. `tasks/edge-confirmation-2026-09-23.md` (frozen at `d31bbc98`), DE-76 (`wi:843`), `rulings:8009-8010` | **Shipped** (the ruling). **Planned** (the build, which waits on the Go quota). Its looks come at 16 and 32 sessions from 2026-09-24, projected 2026-10-17 and 2026-11-07 | The objective is now net expectancy per trade after costs. No edge has been found yet: D595, and D597's 15 discovery passes with 0 holdout passes. **measured** by those rounds | P4 and P5 are modelled R with no cost term (`intel-app-design-2026-09-01.md:281-282`), and so is the KPI "expectancy +0.35R". P6 sets an n floor only (`:283`) | **OBSOLETE** as the headline: P5 measures a gross figure the objective no longer uses. Redefining it is doctrine, so it is the operator's call. P6 is **different**: it lacks the "no pass mark until a pre-registered look" rule (`from-signal-diagnosis-session.md:52-53`) |
| F | Geometry and the H4 tolerance. `tasks/plan-geometry-2026-09-22.md` | **Held** | Changes the stops and which signals survive | PERF: P1, P3 to P8, and the funnel's gate counts (`mockup:567-577`) | **Different.** A PERF range that crosses its deploy needs an era split |
| G | D548 floor rejection. `tasks/d548-floor-rejection-2026-09-10.md` | **Shipped** 2026-09-12T19:14Z (alembic 0046) | Rejects the geometry where the min-T1 floor binds, labels the achieved multiple, and records the rejected cohort (D545) | PERF: the funnel gets a new gate name; P9's emission rate | **Different.** The mockup's top-gates list predates it |
| H | D573 intra-second crossing. `tasks/tracker-intra-second-2026-09-18.md` | **Shipped.** `6bab4e30` is an ancestor of `7d3fe6ae`. **measured** | `check_signal_levels` crosses levels on every print. The sampler still keeps the first print of each second | The live board's T1 and T2 times; `signal_events` timing; P8 | **Different.** Outcomes before and after 2026-09-23 09:48Z come from different instruments, so they need an era split |
| I | O4, D517 first-loop re-emission. `tasks/o4-reemission-split-plan.md` rev 7 | **Shipped.** `fe8f34a5` is an ancestor of `7d3fe6ae`. **measured** | Each mech signal gets `reemission_class`, `reemission_seconds_since_flip` and `reemission_suppressed` before it is saved (`main.py:829-847`, `:890-892`). A first-loop re-emission is persisted but not sent (`:906-914`). A LOW signal is persisted but not sent when `AI_BROADCAST_LOW_SIGNALS` is off (`:915-919`). The plan rules that the dashboard keeps showing withheld signals (`o4-reemission-split-plan.md:295`) | PERF: "Emitted", the live board, P9 | **Different.** EMITTED now includes signals the trader never received, and the design has no delivered/withheld split. **mechanism** |
| J | Divergence gate. `tasks/divergence-gate-2026-09-22.md` | **Held** (frozen) | Divergence fires on 16 of 31 continuation panels instead of 2 | SPECS: the cumulative_delta card. CASE: the directive. P9 era | **Different** |
| K | Panel unblind. `tasks/panel-unblind-2026-09-22.md` | **Held** (frozen) | Adds `failure_class` counts, with no change to behaviour | SPECS: degraded cards could name their class | **Different** (additive) |
| L | VP upgrade. `tasks/vp-upgrade-implementation-2026-09-22.md` | **Held** until a go in words. Layers 1 and 2 are research with no product path. Layer 3 needs its own revision and D589's answer | Acceptance counting, and later the product VP read | SPECS: the hollow volume_profile tile (`mockup:374-379`) and the R8 chip. The automated desk's value area fade | **Different** (future) |
| M | Feed lag. `tasks/feed-lag-2026-09-22.md` | **Held** | Fixes born-decided signals. Every one of the 15 stale-entry rows had a feed age between 145 and 2,483 s | PERF outcomes; MONITOR feed age | **Different.** PERF figures from before the fix include born-decided rows |
| N | Mech calendar, opex and DTE. `tasks/mech-calendar-plan-2026-09-08.md` | **Shipped** 2026-09-14 (image from `434905ec`, alembic 0047) | The directive digest carries calendar lines (`mech_directive.py:1117`). The narrative layer is shadow-only | SPECS: the directive and digest panel | **Different** (additive). The mockup of 2026-09-06 predates it |
| O | D596 brief model | **Shipped** 08:24Z | `deepseek-flash` writes the briefs. `parseBrief.ts` finds sections by their headers (`from-tower-session.md:84-86`) | SPECS: the brief reader | **Different.** The new model's headers decide what parses. **mechanism** |
| P | Signal options O2 and Q1. `tasks/signal-options-2026-09-06.md` | **Shipped** 2026-09-07 (`:10`) | O2 records a `CLOSED` status once the ladder is spent (`orchestrator.py:1229`, `core/types.py:854`). Q1 adds a reason column for ATR nulls (`:557-558`) | The live board's State chip (`mockup:637` knows only ACTIVE); any ATR-based figure | **Different** |
| Q | ATR null at reopen, DE-17. `tasks/atr-null-daytime-2026-09-11.md` | **Held** (parked) | ATR is blank for 3 h 45 min after the session reopens | Any ATR-derived figure in CASE or PERF | **Different** |
| R | Platform freeze, contract expiry. `tasks/platform-freeze-fix-plan-2026-09-18.md` | **Planned.** The CONTRACT is unfrozen (`:130`), and `push_disagreement` has no match in `src/` | Phase B publishes `contract.days_to_expiry` (a CRITICAL rule) and `contract.push_disagreement` (a WARNING rule) every cycle (`:147-154`) | MONITOR: its metrics and its alerts | **Different** (additive) |
| S | Range presets in market time. `tasks/range-presets-market-time-2026-09-21.md` | **Planned.** The CONTRACT is undated | RP1: HELLO carries the product's `MarketHoursSpec` | The PERF and MONITOR range pickers | **Different** |
| T | D563 autoheal page. `tasks/d563-autoheal-alert-2026-09-13.md` | **Held.** Pinned 2026-09-14 | A host Telegram page when Docker is down, sent from outside the stack | MONITOR | **Different.** `monitoring_alerts` can never hold this page, so MONITOR isn't the whole alert surface |
| U | Migration 0048. `tasks/options-fixes-b-2026-09-19.md` B8 | **Planned** | Already names 0048 (`:95-101`) | TD9 item 3's migration | **Different.** Allocate the number at freeze (§1.7, correction 2) |

**Checked, and no Tower change.**
- D587, and the narrative guidance: `AI_NARRATIVE_ENABLED` stays off, which also covers DE-74 and DE-75.
- DE-53: closed 2026-09-04 as "leave the 0.05" (`wi:820`). The mockup's 0.55, 0.25 and 0.15 sum to 0.95.
- DE-54: the mockup shows no stand-aside probability.
- DE-60: the line was cut.
- DE-37 and DE-41: the `threshold 0.36` at `mockup:319` is GC's live value. ES runs 0.40 and NQ 0.32 (leg 2, §0), so CASE shows it per product.
- DE-12: this is the heatmap sampler's tier ladder, not the signal tier.
- `hc1b-stage1`: heatmap divergence.
- `regime-vol-ladder`: merged 2026-07-11 (`fea679c9`), before the mockup.
- Rule chips R1 to R8 (`mech_directive.py:664-702`) and the attempt outcomes (`attempts.py:37-49`) match the mockup.

**What this means for the design.**
1. **Eras.** D548 (09-12) and D573, D581 and O4 (all in the 09-23 image) change which signals exist or
   how they resolve. So will the held geometry, divergence, candles and feed-lag work. P1 to P10 have
   no era dimension, so a PERF range that crosses 2026-09-12 or 2026-09-23 mixes populations. The
   measurement design's rule 7 asks for exactly this split (`from-signal-diagnosis-session.md:54`).
   **mechanism**
2. **Population.** PERF's outcome KPIs have no mech population today (row A), and EP signals never
   had one (row B). What PERF can show now is Emitted, the funnel, and P10.

## PART 3. What the two-desk direction changes

`tasks/tower-design-2026-09-11.md` holds sections 1.1 to 1.4 only, so nothing here treats TD2 to
TD14 or the phases as decided.

**Where Monitor sits today.** Third on the rail (`mockup:298`), with SETUP after a spacer
(`:300-301`). Its panels (`:478-543`) watch the feeds, specialists and components both desks share.
The ruling's discretionary desk is "Case, Specs, Perf", and Monitor last is a lean
(`rulings:8115-8117`). Its data, TD9 item 3, is unbuilt, so a move is free. **mechanism**

**The trade shape against today's pages**

| Step | Today | Desk |
|---|---|---|
| CONTEXT | CASE cascade and directive (`:371-405`); SPECS | Both |
| POSITIONING | CASE long and short cases over six hours (`:318-366`) | Both |
| TRIGGER | None. EP's `episode_type` is closest; mech has no setup label (row B) | Automated, new |

**What belongs to the automated desk instead**
- CASE Adjudication (`:336-350`): the ledger gate's arm and emit states, which fire EP signals.
- CASE Thesis under attack (`:412-427`): an active signal's reversal state. The mockup already
  leaves "whether it trades" to PERF (`:427`).
- All of PERF (`:544-676`): it measures the system's signals. TD9 item 4 and phase P7 move with
  it.

That leaves the discretionary Perf with nothing to score. P1 says BookSmart records no trades
(`intel:278`), but an MT5 journal ingest landed six days later (D536, `wi:564`). **observed**

**P1 to P10 under per-setup measurement**

| Definition | Per setup |
|---|---|
| P1, P2, P7, P8 | Reuse. P1 needs a geometry per setup, and EP signals have none |
| P3 | Reuse. On minute bars, a minute touching both stop and target is a loss |
| P4, P5 | Replace with the screen's after-cost R from the emission minute, against random-minute and momentum controls, with session-clustered SE (`from-signal-diagnosis-session.md:47-50`). Doctrine, so the operator's call |
| P6 | Reuse per setup cell, with no pass mark before a pre-registered look (`:52-53`) |
| P9 | Reuse, adding setup type; recipe is the precedent (`intel:286`) |
| P10 | Reuse. Per-type verdict rates already treat episodes as setups |
| New | An era split at every deploy that changes a setup's inputs (`:54`) |

Two instruments collide: P2 and P3 read the live sampler, the screen reads `minute_bars` offline,
and each figure needs one. **mechanism**

**Questions for the operator**
1. What does the discretionary Perf score?
2. One expectancy, after costs?
3. Do Adjudication and Thesis under attack move, or show on both desks?
4. Monitor after both desks, before SETUP?
5. The setup taxonomy, and where the type persists?

## Summary

Cites `1f868eb3`. Row letters are PART 2's.

| Tab | Today | Fed today | Desk (ruling, else my read) | What changes |
|---|---|---|---|---|
| CASE | Long and short cases, adjudication, cascade, thesis under attack | Partly (TD9 items 1, 2) | Discretionary: CONTEXT, POSITIONING. Adjudication and thesis go automated | BA evidence row WRONG (C); cascade OBSOLETE once candles ships (D) |
| SPECS | Cycle, dimensions and fusion, heatmap, briefs | Yes | Discretionary | A seventh card with candles; D596's headers decide what parses |
| MONITOR | Alerts, severity, specialist health, components | No (item 3) | Shared, after both desks (a lean) | D563's page never reaches it |
| PERF | KPIs, funnel, breakdowns, R, excursions, timing, live board, episodes | Rows yes, aggregates no (item 4) | Automated | Outcome KPIs WRONG (A, B); expectancy OBSOLETE as headline (E) |
| Discretionary Perf | None | n/a | Discretionary | No subject yet |
| AI chat | None | n/a | Discretionary | Cost, data and passphrase questions |
| SETUP | Settings | n/a | Shared | None |

**Top impacts, ranked**
1. **PERF has no production population for its outcomes.** No mech signal carries
   `placement_path`, and EP signals have no geometry or outcomes. So P1, P2, P4, P5, P7, P8 and the
   live board's state are WRONG today (mechanism; row A holds the refuting query). Each setup needs
   a geometry and one outcome instrument: the live sampler or the offline minute-bar scorer.
2. **The objective is after-cost expectancy** (`rulings:8009-8010`). P4 and P5 are cost-free, so
   they're OBSOLETE as the headline, and P6 needs a pre-registered look. Doctrine, so the
   operator's.
3. **The automated desk takes all of PERF**, plus Adjudication and Thesis under attack. That leaves
   the discretionary Perf without a subject; an MT5 journal exists (D536).
4. **Eras.** D548, D573, D581 and O4 are live and change which signals exist or how they resolve.
   P1 to P10 have no era split, so a range across 2026-09-12 or 2026-09-23 mixes populations.
5. **BREAK_ACCEPT files nothing in production** (`ledger.py:551-552`), so CASE's BA row is WRONG.
   Leg 3 found D581 live although D589 held its deploy.
6. **TRIGGER has no home.** Mech carries no setup label, though `signals.trigger` and `payload`
   could hold one without a schema change (leg 2).
7. **Candles (held)** makes the cascade's fixed counts OBSOLETE and adds gate H12.
8. **O4 is live:** EMITTED includes signals the trader never received.

**Operator questions:** what the discretionary Perf scores; one after-cost expectancy; where
Adjudication, Thesis under attack and Monitor sit; the setup taxonomy and where it persists.

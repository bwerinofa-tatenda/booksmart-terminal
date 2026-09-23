# Tower: state of the design, and the work that changes it

Research leg 1 of the Tower two-desk design task. Base commit `cf56b9b4`; line citations are
against that revision unless a file is untracked, in which case they are against the file on disk
at the LAST UPDATED stamp. `git diff --stat cf56b9b4 HEAD -- src alembic frontend
docs/tower-mockup.html tasks/tower-inputs.md tasks/intel-app-design-2026-09-01.md` was empty at
13:15Z, so the product anchors below also hold on `fba9e876`. Labels: **measured** (a command or
read I ran, cited), **mechanism** (what the code or document does, read from source), **observed**
(seen, not tested).

## STATUS

- **STATUS:** in progress
- **LAST UPDATED:** 2026-09-23T13:54:31.8288899Z
- **DONE:** report file created; PART 1 written (tab map, plan status, open questions and owners,
  what Tower reads, the textbook). Reconciled with `from-tower-session.md` (cited, not
  re-derived): section 1.7.
- **NEXT:** PART 2. Run `Get-ChildItem tasks -File | Where-Object LastWriteTime -gt '2026-09-11'`
  in PowerShell from the repo root; drop every file already covered by
  `forks/feature-inventory-planned-and-in-progress.md` or section 4 of
  `from-signal-diagnosis-session.md`; skim the rest by STATUS block only; check
  `docs/work-inventory.md` for open `DE-` rows (Grep `^\| \*\*DE-` then Read 10-15 rows at a time);
  write the PART 2 table (item, plan file, status, what it changes, Tower tab/panel/definition,
  WRONG/OBSOLETE/different). Then PART 3 (two-desk direction), then the summary.
- **OPEN:** none of this leg's own. The operator's questions are listed at the close of PART 3
  once it is written.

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

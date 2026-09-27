# Intel becomes a standalone application: design brief

```
STATUS        MOCKUP DELIVERED. Awaiting the operator's read of it. No implementation.
LAST UPDATED  2026-09-02 (session 2d38f8b0, planning only)
SUPERSEDED    2026-09-11: sections 1 to 3 by tasks/tower-design-2026-09-11.md. The section 3
              rulings and the P1 to P10 locked in section 3.1 carry over there; the section
              3.2 routing does not.
DONE          - Read docs/regime-cascade.html (prose + structure), the signal-redesign plan
                status (P0 to P7 shipped, P8 pending), the bias-surface plan (closed), the
                frontend design system, the v2 mockup memory, the deploy batch of 2026-09-01.
              - Agent A (Explore, read-only) mapped the frontend Intel surface. Report:
                Appendix A below, cited against HEAD 5f29deb4.
              - Agent B (Explore, read-only) mapped the backend data the app would read.
                Report: Appendix B below, same revision.
              - Section 1 (assessment), section 2 (what exists) and section 3 (questions)
                written; both appendices stitched in; the brief committed path-scoped.
              - 2026-09-02: the naming ruling recorded (e9b5685b); the nine rulings recorded in
                section 3, tasks/operator-rulings.md and D496 (the commit carrying this line).
              - 2026-09-02: P1 to P10 locked with HIT on T2 (section 3.1, register, D496).
              - 2026-09-02: the four-page mockup written and published. Source
                docs/tower-mockup.html (tracked through a .gitignore negation, the same shape
                as docs/regime-cascade.html); artifact
                https://claude.ai/code/artifact/593d8655-c99e-4ec8-87ad-35e826c9523c. It is the
                VISUAL CONTRACT, not a build: sample GC figures, real vocabulary throughout
                (STATE_ENUMS, DEFER_STATE, episode types, the four dimension votes, R1 to R8,
                the gate columns, the outcome enums). Rail is CASE / SPECS / MONITOR / PERF,
                abbreviated the way the terminal abbreviates STRUCT. Palette and fonts are
                transcribed from frontend/src/theme/tokens.css and base.css, so Tower and the
                terminal are one system; three-state theming, dark default, product tint.
NEXT          The operator reads the mockup and rules on it. Then the plan spec in
              tasks/todo.md (max), then implementation on Opus at high, one session per phase,
              phase 0 being the kit extraction. Redeploys of the artifact read
              docs/tower-mockup.html, so edit that path rather than a scratch copy.
DECIDED       All nine questions, operator 2026-09-02, each "R" on my recommendation (D496):
              S1 shape; same-repo workspace; the name TOWER; specialists UI out, runtime
              dormant; five terminal rail sections with the chart pins kept; reversal as a
              displayed state; alerts persisted at the fire site; n plus an evidence label on
              every figure; mockup before plan. The interim label "Intel and Monitoring" is
              retired by the name. P1 to P10 LOCKED 2026-09-02, with HIT defined on T2 rather
              than T1 (the operator's own change, replacing T1 with T2 throughout).
OPEN          The NO T2 handling in P3 (signals with fewer than two targets are counted apart
              and excluded from the rates): my assumption, overrulable. Model routing for the
              build (section 3.2) stands as recommended until the operator says otherwise.
```

The operator's request, 2026-09-01: take the Intel tab out of `booksmart-terminal` and make it
its own application, dependent on booksmart as a subproject. It carries the specialists (only),
a live bull-case versus bear-case dashboard with an adjudication on which is stronger and a view
of a thesis failing and the reverse setting up, monitoring folded in (alerts ranked by severity,
with a date range picker), a performance tab for the signals, and visibility over signal
construction as `docs/regime-cascade.html` describes it. Professional, crisp UI: clean charts,
graphics and icons. Token-efficient build. FX desk is out of scope entirely.

Two tasks were named: removing Intel from the terminal, and creating the standalone app. The
operator asked to talk it through first: the best way to do both, the subproject structure,
whether specialists leave booksmart entirely, what to call it, and what it will look like.

## 1. Assessment

Written after both maps landed. The reply of 2026-09-01 in the session is the short form; this is
the full form, so the file stands alone.

### 1.1 The shape: a second SPA on the existing WebSocket contract, plus four read-side additions in booksmart

Three facts decide it, all measured in the appendices.

- **There is no HTTP API.** Every read the terminal makes is WebSocket RPC (`get_history` over a
  domain registry, `list_signals`, `get_brief`) behind a scrypt/HMAC handshake, one server per
  product process, proxied by caddy at `/ws/{gc,es,nq}` (B1.1 to B1.4, `deploy/Caddyfile:75-83`).
- **The frontend already has a complete, tested transport kit** for that protocol, and the
  contract is pinned on both sides to `frontend/contract/ws_contract.json`
  (`tests/websocket/test_frontend_contract.py`, `frontend/src/services/mock/fixtures/contract.test.ts`).
- **The data the new app needs is almost all persisted and about half of it is published** (table
  in section 2). The gaps are publication gaps, not persistence gaps, with one exception:
  monitoring alerts are persisted nowhere (B5.3).

So the recommended shape, call it **S1**: the new app is a second single-page app that speaks the
existing protocol to the three product servers, and booksmart gains four small read-side
additions (section 1.4). No second server, no second auth, no second database role, one contract.
The app "depends on booksmart" in the concrete sense that it cannot run without booksmart's
servers and it consumes the contract as a workspace package.

The alternative, **S2**, is the literal reading of "subproject": a fourth compose service in Python
that imports `booksmart.core.{database,booksmart_data,booksmart_data_models}` read-only (B6.1
names the clean import set and the trap: never import `booksmart.config` or `booksmart.products`),
serves its own API, and the SPA talks to it. Its one real advantage is deployment independence:
none of its backend changes would recreate a product container, and a product recreate costs tape
here. Its costs: a second auth implementation or a shared secret, a second server and image, a
read-only Postgres role that nothing in the codebase enforces at the application layer, a CSP and
Origin-allowlist change, and it still needs the product servers or NATS for anything live, so the
SPA would hold two connections. It rebuilds a slimmer copy of the server that already exists.

Recommendation: S1, with the four backend additions batched into one or two booksmart deploys so
the product containers are recreated once, not four times. The SPA itself deploys with a dist
swap and a caddy recreate only, never a product recreate, so UI iteration never touches the feed.

### 1.2 Where it lives: the same repository, as a workspace

- **R1, recommended: same repo, npm workspaces.** `apps/<name>/` beside `frontend/`, and
  `packages/kit/` holding what both apps share: the transport stack (`services/ws/*`,
  `services/datasource/*`, `shell/AuthGate.tsx`), the contract mirrors (`types/events.ts`,
  `types/history.ts`, `types/hello.ts`, `types/guards.ts`), `lib/guard.ts`, `lib/historyRow.ts`,
  the six primitives (`Badge`, `Chip`, `Seg`, `EmptyState`, `ModuleCard`, `RangePicker`,
  `SummaryStrip`), `theme/*`, `products/*`, `store/connection`, `store/collapse`, and
  `store/signals` with `useSignalFeed` (A4: shared infrastructure that happens to live in the intel
  folder; the chart's pins need it). One working tree, which three sessions already share; one
  contract file; one `deploy.ps1` with a second `dist.next` swap of the same shape as the first.
  The cost is a one-time mechanical import rewrite in the terminal, verified by `npx tsc -b`, the
  vitest suite and the headless gates, and a root `package.json` so `npm ci` runs at the root.
- **R1-lite: a path alias from the new app into `frontend/src`.** Zero churn in the terminal, but
  the terminal's files then feed two builds with two tsconfigs, and a refactor there breaks the
  sibling silently. Under the design principles this is a stopgap and would need a recorded
  removal trigger. Not recommended.
- **R2: a separate repository.** For S1 it means vendoring the contract JSON and the kit, which
  makes a second allocator of the contract, the same failure the `Dnnn` rule exists to prevent.
  For S2 it means `pip install -e ../booksmart-terminal`, which works but drags the episodes,
  indicators and options packages in through `core/models.py:22-40` (B6.1), and the editable
  install on this host already points at the predecessor repo `Projects/booksmart`, a trap on
  record. Either way the Caddyfile that would serve it lives here, so "separate" still edits this
  repo to ship. Not recommended.
- **R3: a git submodule.** Pointer churn on a tree three sessions share. Rejected.

Hosting: same origin, under a path prefix (`/<name>/*`), from a second read-only bind mount in
`deploy/docker-compose.caddy.yml`, with a `handle /<name>*` block placed before the SPA fallback in
`deploy/Caddyfile:87-90`. Same origin means the CSP `connect-src` (`Caddyfile:64`) and the server's
Origin allowlist (`server.py:1272-1273`) are untouched, and the session login is the same one.
Vite gets `base`, react-router gets `basename`. The new dist is a second live mount with the same
rule as the first: never a bare `npm run build`.

### 1.3 Specialists: the UI leaves the terminal entirely; the runtime is already out of the decision path

Measured (B2.4, `main.py:3365-3370`, `orchestrator.py:2451-2469`, `ledger.py:402-442`):
production runs `AI_SPECIALIST_ENABLED=false` and `AI_MECH_DIMENSIONS_ENABLED=true`, so every
hourly panel row is `provider="mech"`, the directive is a pure function over the mechanical panel,
the brief is the directive's arithmetic digest, and the episode emission gate reads only the
ledger. The LLM specialist runtime is dormant in production today. Three consequences:

- The specialists **UI** leaves the terminal completely and is redesigned in the new app; the
  question of whether "the remaining specialists tab" needs a redesign is moot because nothing
  remains. The terminal goes from six rail sections to five and keeps its chart pins.
- The specialist **runtime** (`ai/specialists/runtime.py`, `skills/specialists/*.md`, the provider
  plumbing) stays where it is, dormant. Moving dead code between projects buys nothing, and the
  mechanical cascade that replaced it (`mech_dimensions.py`, fusion, the directive) is the signal
  path's bias source and cannot leave.
- A later option, not now: the new app becomes the place LLM narrative is generated on demand over
  the mechanical findings ("explain this cycle"), which needs a backend with model credentials.
  That is an S2-shaped addition and should be decided on its own when there is a reason.

### 1.4 The four backend additions, all read-side, each a contract bump and a `Dnnn`

| # | Addition | Serves | Size |
|---|---|---|---|
| 1 | Widen `_WIRE_COLUMNS` for `mech_directives` to carry `conviction`, `primary_p`, `alt1_*`, `alt2_*`, `rules_fired`, `digest_text` (B3.4b) | The cascade view and the brief reader | Small |
| 2 | A `ledger_gate_decisions` history domain and a `LEDGER` topic published from `_flush_ledger` (B3.5, `runner.py:725-775`) | The live bull-vs-bear scales and their history | Small |
| 3 | A `monitoring_alerts` table written at `broadcast_monitoring` (migration 0042), a history domain, a `MONITORING_ALERT` topic, and a `system_metrics` domain for the gauges (B5) | The monitor page | Largest: a migration and a write site in a live service |
| 4 | A `get_signal_performance` RPC action computing aggregates server-side from `attempts.summarize()`, `outcomes.summarize_signal_events()` and the `placement_path` MFE/MAE blobs (B4) | The performance page | Medium, and it carries doctrine |

Two rules the app inherits from the shipped ledger. `emission_check` spends a confirmation
(`ledger.py:416-419`), so the app never evaluates; it reads published rows. And the ledger
arithmetic (weights, decay, thresholds per product in the templates) is not re-implemented in
TypeScript: publishing the gate-decision rows is what keeps one implementation.

Monitoring, the choice inside item 3: persist alerts at the source, not reconstruct them. Agent B
notes reconstruction from `system_metrics` is viable, but it means re-implementing the sustain,
cooldown, ceiling and delta state machines of `_THRESHOLDS` and hoping they match what Telegram
said. A row written at the fire site is also the audit trail Telegram lacks.

Item 4 carries doctrine: what counts as a hit, what R is, what expectancy means with n this small.
Those definitions are text the operator reads and come back to the operator; the plan proposes
defaults and labels every figure the way the manuals do.

### 1.5 What it looks like

One family with the terminal: the same tokens through the kit, dark by default, Inter and
JetBrains Mono, flat surfaces, Lucide icons, a top bar with the product switch and connection
state, a left rail. The terminal is the tape; this app is the argument about the tape.

Rail, four sections plus settings:

1. **CASE**, the headline page. Strip: regime, bias, conviction tier, gate state (BALANCED /
   LONG LEADS / SHORT LEADS / ARMED / EMITTED n min ago), killzone. Row one, the scales: LONG CASE
   and SHORT CASE side by side, each with its score as a large mono number, a six-hour sparkline
   against the threshold line, the evidence rows (episode type, level, signed weight, age with the
   decay shown as fade), and the changelog sentence the ledger already writes. Between them the
   adjudication: which side leads and by how much, and the freshness clock. Row two, the cascade:
   six finding tiles (DEFER drawn hollow, never blank) into four dimension votes into the directive
   (regime, bias, conviction, primary and two alternatives with activations, the R1 to R8 chips
   with the fired ones lit). Row three, thesis under attack: while an emission or signal is
   active, the own case and the opposing case since entry as two lines, the crossover flagged, the
   reversal regime from the directive, invalidation level against price. Reversal is displayed as
   a state, never as an order; whether it is tradeable is a question the performance page answers
   from stored tape, not one the design answers.
2. **SPECIALISTS**: the existing four panels reworked to the cascade reading. The finding tiles
   match CASE's, the fusion strip folds into the dimensions row, the cycle heatmap stays (it is
   good), time travel stays, health tiles move to MONITOR, and each tile links to what the
   specialist saw (`OWN_PAYLOAD_KEYS` is the provenance map, B2.6).
3. **MONITOR**, shared across products: date range picker; alerts ranked CRITICAL then WARNING
   then time, each row with metric, value against threshold, product, fired at, and the thread it
   went to; a severity histogram over the range; a component grid (feed, bridge, DB, options,
   recorder, event loop, memory) from the gauges; the specialist health tiles.
4. **PERFORMANCE**: date range; a KPI row (emitted, hit rate, T2 capture, mean MFE and MAE in R,
   expectancy in R, each with n and an evidence label); the funnel (attempts, gated, vetoed,
   emitted); breakdowns by tier, recipe, session bucket and regime; a cumulative R curve; the
   lifecycle board (today's SignalBoard) as the LIVE range; and the episode table, verdict rates by
   type, because a log carrying only the episodes that worked has no denominator.

Charts are four hand-rolled SVG components in the kit (sparkline, bars, histogram, step line).
The terminal has no chart library and neither should this; the look stays crisp and the bundle
small. uPlot is the fallback if the R curve ever needs one.

### 1.6 Order of work, grown in layers

0. Kit extraction and workspace; terminal green on `npx tsc -b`, vitest and the headless gates;
   no behaviour change. Reviewed as a phase.
1. New app at parity with today's Intel: CASE with what is on the wire today (episodes and
   emissions), SPECIALISTS moved, the board and briefs and gated attempts rehomed as above. Runs
   offline on the mock data source, so the look is settled before the live stack is touched.
2. Cutover: remove `features/intel` from the terminal (three import lines, `sections.ts`, the
   `intel` topic entry, two tests), keep `useSignalFeed` and `store/signals` in the kit, add the
   caddy handle and the second dist swap, deploy both.
3. Backend additions 1 and 2 in one booksmart deploy (CASE goes live, the cascade fills in).
4. Addition 3 (MONITOR), then 4 (PERFORMANCE), each with its surface.

Token-efficient by construction: a mockup of the four pages before any code; the plan at max by
the Opus planner into `tasks/todo.md`; implementation by Opus high sessions per phase; the 24 Intel
tests and the mock generators move with the code; `opus-phase-reviewer` at each phase close and a
council only at the cutover deploy.

## 2. What exists today, in one table

| Requested surface | What already serves it | Gap |
|---|---|---|
| Specialists | `features/intel/specialists/*` (PanelNow, FusionStrip, CycleTimeline, HealthTiles) over `get_history` domains `specialist_findings`, `fusion_panels`, `mech_directives`, `market_briefs` | Redesign only |
| Bull vs bear case, adjudicated | P4 bias ledger (`src/booksmart/episodes/ledger.py`): per-product long-case and short-case scores, decay, changelog line; P6 streams episodes and ledger over WS and serves a history route | See Appendix B |
| Signal construction visibility | The regime cascade doc; live inputs are the fusion panel, the mech directive preamble values, the emission decision (gates H1 to H11, B1) already parsed in `features/intel/decision.ts` | Presentation |
| Monitoring, severity-ranked, date range | Nothing in the frontend today (Appendix A, section 6) | See Appendix B |
| Performance | Nothing aggregated in the frontend; per-signal MFE/MAE only. P5 outcome scorer is offline (`outcomes.py`) | See Appendix B |

## 3. Questions for the operator

Each carries my recommendation. A ruling on any of them gets an entry in
`tasks/operator-rulings.md` and its substance recorded here, in the turn it is given.

| # | Question | Recommendation |
|---|---|---|
| Q1 | Shape: S1 (second SPA on the existing contract plus read-side additions in booksmart) or S2 (own Python backend service)? | S1, with the backend additions batched into one or two product deploys |
| Q2 | Placement: same repo as an npm workspace (`apps/<name>` plus `packages/kit`), or a separate repo? | Same repo, workspace |
| Q3 | Name. Operator, 2026-09-02: Intel is NOT the final name, because the app is monitoring as well as intel; the interim label in prose is "Intel and Monitoring" until a final name is ruled | **Tower** (`apps/tower`, `/tower/`): an airport has a terminal, where the tape lands, and a tower, where everything is watched and judged. One role covering the case, the specialists, the monitor and the scorecard; zero occurrences in the tree (whole-word, case-insensitive grep, 2026-09-02). Runner-up **Casebook**, my first pick: it names the argument and misses the monitoring half, which is the operator's objection. Also clean: Argus, Cockpit (implies control; the app is read-only). Rejected: Console (about 457 hits, browser and script vocabulary), Bench (the heatmap bench rows), Watch and Sentinel (monitoring only), Desk (reads as the FX desk's sibling). The name gates phase 0: the workspace directory, the URL prefix and caddy handle, the package name and the second dist all carry it, and the interim label never enters a path |
| Q4 | Specialists: UI leaves the terminal entirely; dormant LLM runtime stays in booksmart; narrative-on-demand deferred? | Yes to all three |
| Q5 | The terminal after cutover: five rail sections, chart pins kept, nothing else of Intel stays? | Yes |
| Q6 | Reversal after thesis failure: shown as a ledger state on CASE, measured on PERFORMANCE before any doctrine? | Yes; the design never turns it into an order |
| Q7 | Monitoring: persist alerts at the fire site (table, domain, topic) rather than reconstruct from gauges? | Persist |
| Q8 | Performance definitions (hit, R, expectancy, minimum n): the plan proposes defaults and the operator rules? | Yes; every figure carries n and an evidence label |
| Q9 | Next step: a mockup of the four pages before the plan is written? | Yes, it is the cheapest way to settle the look |

**Ruled 2026-09-02, verbatim:** *"R means go with recommendation. 1. R, 2. R, 3. R - i like that
name, 4. R, 5. R, 6. R, 7. R, 8. Sure makes sense, but I want to lock these decisions in now, list
them and their recommendations. 9. R - yes: let me know if I need to change model and effort level
to get this done, im thinking opus at max effort works here but you will let me know"*. Every
recommendation in the table was mine, so per D298 all nine stay mine; the operator ratified. Q8 was
changed by the ruling: the definitions come forward to be locked now (section 3.1) rather than
being left to the plan. Q9's question is answered in section 3.2. Register entry:
`tasks/operator-rulings.md`, 2026-09-02, second entry. Decision row: D496.

### 3.1 Performance definitions, LOCKED 2026-09-02 (Q8)

**Locked, verbatim:** *"ill go with your recommentations except, we will define hit as T2 instead
of T1, replace all t1 above with t2. lock this in and start the mockup"*. All ten stand as
recommended with T2 in place of T1 throughout (P3, P4, P5, P8). The T2 definition is the
operator's own change and is theirs; the other nine stay mine per D298. One consequence is taken
as an assumption of mine and is overrulable: a signal with fewer than two targets cannot be a HIT
under this definition, so it is reported as its own count and excluded from the rates (P3).

Every figure on PERFORMANCE carries its n and one of the four evidence labels. Hit, loss and
scratch rates are *measured* from stored tape. Modelled R and expectancy are *convention*, because
the exit model is a choice. The reversal score is *not measured and it matters* until it has an n.

| # | Definition | Recommendation |
|---|---|---|
| P1 | Unit of account | R = planned risk, entry to stop, in ticks, from `placement_path.planned_risk_ticks`. No currency and no size: BookSmart records no trades |
| P2 | Population and activation | Denominator = emitted signals in the range. Activated = entry touched inside the sampler's 60-minute activation window. `ENTRY_NOT_TOUCHED` is its own rate, never a loss. Rates are over activated signals |
| P3 | Outcome buckets | Three, always shown together: HIT = T2 crossed before the stop; LOSS = stop hit before T2; SCRATCH = neither inside the 60-minute horizon (`HORIZON_60M`, `INVALIDATION`, `REVERSED`). No two-bucket win rate anywhere. The horizon is the sampler's; changing it is a new path version and out of scope. A signal with fewer than two targets is reported as its own count, NO T2, and excluded from the rates, the same treatment as `ENTRY_NOT_TOUCHED` (assumption of mine, taken on the T2 ruling; overrulable) |
| P4 | Modelled R per signal | First-touch model: HIT = +T2 reward in R (T2 against entry, over planned risk); LOSS = -1.0R; SCRATCH = the terminal mark in R (terminal price against entry, over planned risk). Labelled "modelled, first touch" on every figure; never called P&L |
| P5 | Expectancy | Mean modelled R over activated signals, with its standard error and n. T2 capture = HIT share of activated |
| P6 | Minimum n | A rate prints in colour at n >= 20 and expectancy at n >= 30; below that the figure is greyed with its n and its interval. At n = 20 the standard error of a 50% rate is 11 points, and below that a rate is noise dressed as a number. Today's n is single digits, so the page will be grey for a while, and that is the honest state |
| P7 | Excursions | MFE and MAE in R at the horizon; median and interquartile range, histogram in 0.25R bins. No means: excursions are skewed |
| P8 | Time to T2 | From entry touch, not from emission. Emission-to-touch is shown separately, as latency |
| P9 | Breakdowns and funnel | By product, tier, recipe and session bucket; regime added when the plan confirms the payload carries it. Emission rate = EMITTED / (EMITTED + GATED + VETOED). `NO_SIGNAL`, `SKIPPED` and `PIPELINE_ERROR` are shown but never in that denominator |
| P10 | Episodes and reversal | Verdict rate by type = PROMOTED / (PROMOTED + INVALIDATED + EXPIRED), with EXPIRED as its own bucket. A reversal event = during an active signal, the opposing case crosses its threshold with a fresh confirmation while the own case is under its own threshold. It is counted, and scored offline from stored minute bars over 60 minutes in the original signal's R |

### 3.2 Model and effort routing for the build (Q9's question)

No switch now. The mockup and the plan are design, text and pictures a human reads, and they stay
in this session on Fable at max, which is what the ruling of 2026-08-28 (the plan is refined on
Fable at max) already says. Implementation goes to Opus at **high**, one session per phase, per
the rulings of 2026-08-31 (implementation at Fable max is forbidden; code gets folded into plans)
and 2026-09-01 (implementation runs at high; hand back before xhigh work). Opus at max is not the
implementation routing; max is for planning. Reviews: `opus-phase-reviewer` at each phase close,
and the two-model council only at the cutover deploy (phase 2). The switch happens when phase 0
starts, and the plan will say so at its top.

Queued and untouched by this conversation: P8 fits and evaluations (awaiting an Opus high
session), the band-collision plan (planned, not started), and tonight's deploy batch, which the
peer session owns.

## Appendix A: frontend Intel map (Agent A, Explore, 2026-09-01, HEAD 5f29deb4)

### A1. Rail / section structure

**Rail**: `frontend/src/shell/Rail.tsx:6-28`. Renders `SECTIONS.map(...)` as `<NavLink to={/${product}/${s.id}}>` with a lucide `<Icon size={15} strokeWidth={1.6}/>` plus `<span>{s.railLabel}</span>`. Product comes from the URL param, defaulting to `gc`. Active state is a CSS class (`rail-btn active`).

**Sections**: `frontend/src/app/sections.ts:22-115`. Six, all real pages (no stubs remain; `router.test.tsx:16` says so explicitly):

| id | railLabel | route | component | icon | status |
|---|---|---|---|---|---|
| `chart` | CHART | `/{product}/chart` | `features/chart/ChartPage` | ChartCandlestick | real |
| `flow` | FLOW | `/{product}/flow` | `features/flow/FlowPage` | Activity | real |
| `orderflow` | EVENTS | `/{product}/orderflow` | `features/orderflow/TapePage` | Zap | real |
| `structure` | STRUCT | `/{product}/structure` | `features/structure/StructurePage` | Layers | real |
| `options` | OPTIONS | `/{product}/options` | `features/options/OptionsPage` | ChartPie | real |
| `intel` | INTEL | `/{product}/intel` | `features/intel/IntelPage` | Sparkles | real |

`SectionRoute.tsx:27-33` dispatches these; `PlaceholderSection` (`SectionRoute.tsx:38-58`) is dead code in practice, since every section short-circuits before it.

**Detail routes**: `frontend/src/app/DetailRoute.tsx:18-25`: `flow/delta`, `flow/svi`, `structure/profile`, `structure/reactions`, `options/uoa`, `options/hedging`, **`intel/specialists`**. Anything else redirects to `/gc/chart`.

**Router**: `frontend/src/app/router.tsx:46-97`. Single `BrowserRouter`. Non-section routes: `/{product}/settings`, plus four DEV-only lazy routes stripped from prod by `import.meta.env.DEV` (`/dev/golden`, `/dev/tape-perf`, `/dev/heatmap`, `/dev/kitchen-sink`). Catch-all redirects to `/gc/chart`.

**Shell**: `frontend/src/app/App.tsx:31-57`: `Providers > AuthGate > DataSourceProvider > ProductProvider > Shell`; Shell = `TopBar` + `Rail` + `<Outlet/>` + `PeekDock`.

### A2. The Intel feature in full

**Root page, `features/intel/IntelPage.tsx`.** `IntelPage` (line 120) reads the active product and renders `<IntelDashboard key={active} product={active}/>` (remount per product). Layout (`IntelPage.tsx:86-117`): `<section class="page"><div class="dash">`; a sticky `SummaryStrip title="INTEL"` containing, in order: `IntelTabs`, `Chip LATEST BRIEF` (`{age} · {briefType}`), `Chip ACTIVE` (count), `Chip LAST OUTCOME` (HIT/INVALIDATED/—), `KillzoneChip`. Chips carry `goto="m-briefs"` / `goto="m-signals"` scroll anchors. Then a 12-column `<div class="grid">` with `BriefsReader` (span 7), `SignalBoard` (span 5), `GatedAttempts` (span 12). A 1 s `setInterval` clock (`IntelPage.tsx:52-56`) drives brief-age labels. `ACTIVE` / `LAST OUTCOME` are computed off `derivedStatus` and explicitly exclude `episodeEmission` cards (`IntelPage.tsx:66-82`).

**Tabs, `features/intel/specialists/IntelTabs.tsx`.** Only two tabs, and they are router `<Link>`s, not local state: `INTEL` to `/{product}/intel`, `SPECIALISTS` to `/{product}/intel/specialists`. Rendered at strip level on both pages. Styling `.spc-tabs` / `.spc-tab.on` at `specialists/specialists.css:6-12`.

**Panels on the INTEL tab.**

- `BriefsReader.tsx` (`#m-briefs`, span 7): 240 px list pane + reader pane. List rows: brief type (uppercase), killzone, relative age. Reader renders `parseBrief` output as section cards (`PRIMARY HYPOTHESIS` / `ALTERNATIVE HYPOTHESES` / `KEY EVIDENCE` / `KEY LEVELS & TRIGGERS` / `ACTION WINDOW`, `parseBrief.ts:37-43`) with `CONVICTION` / `P` badges, falling back to raw `react-markdown` when no canonical header matches. Controls: click a list row to select.
- `SignalBoard.tsx` (`#m-signals`, span 5): the lifecycle board. Controls: a `RangePicker` (LIVE / 1D / 3D / 1W / 1M / 3M / custom, `maxDays={null}`) and a BIAS toggle (`SignalBoard.tsx:388-397`) which writes `overlaySettings.pinsGear.bias`, the same key the chart's bias overlay reads. Columns: optional `BIAS` (only when the toggle is on and emissions exist), then `ACTIVE · WAITING` / `HIT` / `INVALIDATED`, bucketed by `derivedStatus`. Per card: side badge, conviction (a `ConvictionMeter` fill-vs-gate bar for emissions, a `%`/tier string otherwise), recipe-id chip, status badge, ENTRY/STOP (or LEVEL for emissions), targets with a tick, creation date in CAT (`Africa/Harare`, `SignalBoard.tsx:68-75`), `decided {aiProvider}` + `{aiModel}` tags, collapsible Decision (`DecisionPanel`), PLACEMENT section (`PlacementSection`), collapsible View reasoning, and the per-signal event timeline (TARGET_HIT / STOP_HIT / INVALIDATION). Distinct states for error / loading / empty-live / empty-range, plus a `truncated` notice and a "N sessions in range · oldest stored DD MMM" depth note.
- `DecisionPanel.tsx`: shared by the card and the gated list. Renders EMIT/BLOCKED badge + tier badge + `declared {tier}` when it differs, `net`, primary blocked reason, gate chips (H1 to H11, B1, `decision.ts:28`) as PASS/FAIL/SKIP, signed component bars (E1/E3/E4/P1/P2 core + populated extras, `decision.ts:30-32`), and a net-vs-floor scale with LOW/MED/HIGH bands anchored at `2.5 / 4.0 / 6.5` (`decision.ts:20-22`).
- `PlacementSection.tsx`: MFE/MAE telemetry: state badge (PENDING ENTRY / ACTIVE / TERMINAL: reason), activation price+time or "entry never touched", a CSS excursion bar `stop | entry | farthest target` with MFE/MAE/target ticks, and `MFE pts (nR) · MAE pts · T1 capture %`.
- `GatedAttempts.tsx` (`#m-gated`, span 12): default collapsed, header badge shows the in-range count regardless. Rows: time, side badge, `failed_gate`, `net`; expanding a row renders the same `DecisionPanel`. Shows a RANGE label when the page ctx is RANGE.

**The specialists sub-page, `features/intel/specialists/SpecialistsPage.tsx`.** Route `/{product}/intel/specialists`. Strip: title `INTEL · SPECIALISTS`, `IntelTabs`, spacer, `RangePicker` (`maxDays={null}`). Body, all span 12 top to bottom: PanelNow, FusionStrip, CycleTimeline, HealthTiles. Time travel: clicking a timeline column sets `selectedKey`, which retargets PanelNow + FusionStrip; the live dot or ESC returns to newest (`CycleTimeline.tsx:155-162`).

A "cycle" in the UI (`specialistCycle.ts:130-140`) is one hourly specialist-runtime run, grouped by `cycle_id` (fallback `panel_id`), carrying `findings: Map<specialistKey, SpecialistFinding>`, one `fusion: FusionPanel`, one `brief: CycleBrief`, one `mech: CycleMech`. Cycles are sorted ascending by `generatedAt` so newest sits last/right.

Fields displayed per specialist (`SpecialistFinding`, `specialistCycle.ts:55-74`): `bias`, `state`, `oneLine`, `primaryLevel` + `primaryLevelRole`, `degraded` + `failureClass`, and (in health) `latencyMs`, `retryCount`, `provider`, `model`. `trajectory` and `confidence` are parsed but not rendered.

- PanelNow (`#m-panel-now`): one FLOW super-card fusing `svi` + `cumulative_delta` sub-cells under a `flow_vote` badge, then four dimension cards: BOOK-LIQUIDITY / VOLUME-PROFILE / LARGE-PRINTS / OPTIONS-GAMMA (`specialistCycle.ts:30-35`). Degraded findings fade and show a `DEGRADED · {failure_class}` badge; the special case `failure_class === 'developing_va_unimplemented'` renders a quiet `NOT BUILT` badge and is exempt from the fade (`specialistCycle.ts:49-53`, `PanelNow.tsx:69`).
- FusionStrip (`#m-fusion`): `dominant_side` badge, 4 alignment pips, a two-sided long/short alignment bar, the flow `agreement` label, a `VP·BOOK CO-LOCATED` badge when `shared_level_weight > 1`, a directive badge (ok / repaired / failed) with `MECH n / code n` or `LLM n / code n`, reddened on mismatch.
- CycleTimeline (`#m-panel-history`): a heatmap. Rows FLOW / LIQ / VP / PRINTS / OPTIONS, a separator, then FUSION / DIRECTIVE, and a MECH row that is absent entirely unless the hydrate returned mech rows (`CycleTimeline.tsx:168-169`). Columns = hourly cycles, newest right, capped at `MAX_COLUMNS = 24`. Cell colour = bias; opacity = 0.12 absent / 0.5 unproven / 1 proven, unproven also hatched; MECH cells get a cross on `match_bias === false`. Whole-row "not built" is labelled on the row.
- HealthTiles (`#m-spec-health`): per specialist over the last 24 cycles (not 24 h): `DEGRADE %` (red at >= 25 %), `AVG LAT` in seconds, `MAX RETRY`, plus latest provider/model tags. Aggregation is client-side (`aggregateHealth`, `specialistCycle.ts:350-379`).

**Caching.** `specialists/specialistCache.ts` is a tiny zustand store `{ entries: Record<string, SpecialistCyclesResult>, put, clear }`, keyed `${product}|LIVE` or `${product}|${sinceS}-${beforeS}` (`useSpecialistCycles.ts:142`). Not persisted. It exists because `IntelTabs` navigates with `<Link>`, which unmounts the page; the cache makes a remount stale-while-revalidate: cached cycles paint on frame 1, the refresh runs behind them, and a hard run over a warm cache does not blank (`useSpecialistCycles.ts:159-171`). A failed refresh keeps the last good cycles and only paints `error` when there was nothing to fall back to (`:218`). `useSpecialistCycles.ts` also implements single-flight with one trailing coalesced re-run (`:161-166`, `:219-225`), serialized (not `Promise.all`) domain fetches (`:176-190`), and a `MAX_PAGES = 5` / `PAGE_LIMIT = 1000` backwards pager with boundary-row dedup for RANGE (`:93-134`).

### A3. Data dependencies of Intel

**There are no HTTP endpoints.** A repo-wide grep for `fetch(` / `/api/` / `http` returns zero app calls; every read is WebSocket RPC via `ds.request(product, action, params)` or a WS subscription via `ds.subscribe`.

**WS topics** (`services/ws/topics.ts`): `intel: ['MARKET_BRIEF']` (`topics.ts:58`) is the only section topic Intel adds, and nothing else in the app subscribes it. `SIGNAL_CREATED` + `SIGNAL_UPDATED` are in `BASE_TOPICS` (`topics.ts:20-29`), deliberately global so the shell-level feed and the chart pins stay live off-Intel.

**Frames Intel consumes:** `MARKET_BRIEF` (`useBriefs.ts:112`, `useSpecialistCycles.ts:232`), `SIGNAL_CREATED` (`useSignalFeed.ts:121`, `useGatedAttempts.ts:94`), `SIGNAL_UPDATED` (`useSignalFeed.ts:125`, `useSignalEvents.ts:82`).

**RPC actions:** `list_signal_sessions`, `list_signals`, `get_signal`, `get_brief`, `get_history`.

**`get_history` domains used by Intel** (all declared in `types/history.ts:17-59`): `market_briefs`, `signal_events`, `specialist_findings`, `fusion_panels`, `staging_market_briefs`, `mech_directives`, `signal_attempts` (with `params: { outcome: 'GATED' }`).

**TS type files defining the payloads:** `frontend/src/types/events.ts` (`ContractEventType` union `:34-56`, `SignalCreatedEvent` `:254`, `SignalUpdatedEvent` `:263`, `MarketBriefEvent` `:271`, `WireEventMap` `:564-566`); `frontend/src/types/history.ts` (`CONTRACT_HISTORY_DOMAINS`, `ContractHistoryDomain`, `HistoryReply`, `HistoryRequest`); `frontend/src/store/signals.ts` (`SignalCard`, `SignalTarget`, `SignalStatus`, `SignalUpdate`); `features/intel/specialists/specialistCycle.ts` (`SpecialistFinding`, `FusionPanel`, `CycleBrief`, `CycleMech`, `SpecialistCycle`, `FlowVote`, `HealthRow`, `Bias`); `features/intel/decision.ts` (`EmissionDecisionView`, `GateStatus`, `ComponentBar`); `features/intel/gatedAttempt.ts` (`GatedAttempt`); `features/intel/placementPath.ts` (`PlacementView`, `ExcursionTick`); `features/intel/useBriefs.ts` (`BriefSummary`, `BriefsState`); `features/intel/useSignalEvents.ts` (`SignalEventRow`, `SignalEventsMap`); `features/intel/useSignalRange.ts` (`SignalRangeResult`); `frontend/src/types/hello.ts` (`ProductFacts`: `price_decimals`, `root_symbol`).

**Store slices Intel reads:** `store/signals.ts` (read + written by `useSignalFeed`), `store/overlaySettings.ts` (`pinsGear.bias` read/write), `store/connection.ts` (indirectly, via `connectionGate`), `store/collapse.ts` (indirectly, via `ModuleCard`), `specialists/specialistCache.ts` (own).

**`services/mock/history.ts`** is the offline row generator. For Intel it synthesizes `market_briefs`, `signal_events`, `specialist_findings` (a full 6-key panel per cycle sharing one `generated_at`/`cycle_id`), `fusion_panels` (with `flow_vote` as a JSON string), `staging_market_briefs` (content carrying a real `<brief_directive>` block), `mech_directives` (hourly, same cursor as the cycle), and `signal_attempts` (with server-side `params.outcome` filtering at `:856-858`). `ISO_CURSOR_DOMAINS` (`:127-152`) forces every one of these to serialize its cursor as an ISO string, mirroring the real backend, so the client's `lib/historyRow` coercion is exercised offline. Related mock helpers: `services/mock/signalIds.ts`, `services/mock/emissionDecision.ts`, `services/mock/placement.ts`, `services/mock/fixtures/events.ts`.

**`services/datasource/connectionGate.ts`**: `onEachConnect(ds, product, fn)` defers a hydrate until the product's WS reports `connected` and re-fires on every reconnect. Every Intel hydrate uses it: `useSignalFeed.ts:111`, `useSignalRange.ts:171`, `useSignalEvents.ts:76`, `useBriefs.ts:103`, `useGatedAttempts.ts:93`, `useSpecialistCycles.ts:231`. Without it, a live cold start silently loses the load.

### A4. Reverse dependencies (removal blast radius)

Real dependencies: exactly three files, three import lines.

| File | Line | Import | Nature |
|---|---|---|---|
| `frontend/src/app/SectionRoute.tsx` | `:11`, `:32` | `IntelPage` | route wiring |
| `frontend/src/app/DetailRoute.tsx` | `:9`, `:24` | `SpecialistsPage` | route wiring |
| `frontend/src/app/App.tsx` | `:10`, `:43` | `useSignalFeed` | the one structural entanglement: the shell mounts Intel's feed hook so the chart's pins stay live on every section |

Word matches or comments only, not dependencies: `store/signals.ts:3,114-115` (comments naming Intel as a consumer; the store is Intel-agnostic but genuinely shared, the chart reads it too); `features/chart/chart.css:415` (comment cross-referencing `intel.css:58-60`); `features/heatmap/engine/uploadRange.ts:17` and `uploadRange.test.ts:298` ("Intel Iris Xe", the GPU); `features/flow/regimeTransition.ts:146` (comment citing `intel/format.ts:ageLabel`; it has its own copy); `services/datasource/connectionGate.ts:12` (comment); `services/ws/topics.ts:58` (`intel: ['MARKET_BRIEF']`, a real data coupling that moves with the app); `services/mock/history.ts:96,103` (comments); `app/shellIntegration.test.tsx:33` and `app/router.test.tsx:40` (assert the rail renders the six labels; test-only, both need editing on removal); `app/router.test.tsx:15-18` (asserts `/gc/intel` renders a strip titled INTEL); `app/sections.ts:13,102-104` (the section definition itself).

The one non-obvious real coupling: `features/chart/useOverlayData.ts:22,496,522` imports `getSignalsFor` / `useSignalStore` / `SignalCard` from `store/signals` and calls `deriveSignalPins` to draw signal pins and bias marks on the chart. Combined with `SignalBoard.tsx:353` writing `pinsGear.bias`, the chart and the Intel board share one on/off switch by design (bias-surface plan section 4.5, "never disagree"). Removing Intel does not remove this, but it does remove the UI that populates `store/signals` (`useSignalFeed`), so the chart's pins would go dark unless that hook stays behind.

### A5. Forward dependencies (what a standalone app must take)

Complete list of shared modules imported by `features/intel/**` (production code; test-only marked):

- Components (`src/components/`): `Badge`, `Chip`, `EmptyState`, `ModuleCard`, `RangePicker` (+ its `TimeContext` / `rangeBounds`), `SummaryStrip`, `Toast` (test only). `RangePicker` transitively pulls `Chip` and `Seg`; `ModuleCard` transitively pulls `store/collapse` and `react-router`'s `useParams`/`Link`.
- Shell (`src/shell/`): `useMarketState` (+ `marketStripProps`), `KillzoneChip`.
- Products (`src/products/`): `registry` (`ProductId`, `isRoutableProduct`), `productContext` (`useProduct`, `useProductFacts`), `format` (`fmtPrice`, `fmtTs`).
- Store (`src/store/`): `signals`, `overlaySettings` (`pinsGear.bias`), `connection` (via connectionGate), `collapse` (via ModuleCard).
- Services: `app/dataSourceContext` (`useDataSource`), `services/datasource/DataSource` (the interface), `services/datasource/connectionGate` (`onEachConnect`), `services/ws/protocol` (`isoToEpochSeconds`), `services/mock/history` (test only), `services/mock/fixtures/events` (test only).
- Lib: `lib/guard` (`isObject`, `isArray`, `str`, `finiteNumber`, `bool`), `lib/historyRow` (`normalizeHistoryRows`, `historyRowKey`, `nextHistoryCursor`).
- Types: `types/history` (`ContractHistoryDomain`), `types/events` (test only, `ContractEventType`).
- Test harness: `src/test/shellHarness` (used by 11 of the 24 test files).
- CSS: `features/intel/intel.css` + `specialists/specialists.css` are self-contained files but consume tokens from `theme/tokens.css` (`--bg0..3`, `--line`, `--line-soft`, `--ink`, `--ink-mid`, `--ink-low`, `--accent`, `--bull`, `--bear`, `--warn`, `--chip-bg`, `--font-mono`) and layout classes from `shell/shell.css` (`.page`, `.dash`, `.grid`, `shell.css:81-84`), `components/SummaryStrip.css` (`.strip`, `.strip .title`) and `components/ModuleCard.css` (`.mod`, `.mod>header`, `.mod>.body`, `.mbtn`, `.sp`). `GatedAttempts.tsx:69-90` hand-rolls the `.mod` markup rather than using `ModuleCard`, so it depends on `ModuleCard.css` without importing the component.
- npm: `react`, `react-dom`, `react-router`, `zustand`, `lucide-react`, `react-markdown`, `date-fns` (via RangePicker), `@fontsource*`.

### A6. Monitoring and performance today

**Monitoring / alerts UI: none.** `monitoring` has zero hits in `frontend/src`. `severity` exists only in the options UOA feed (`features/options/UoaFeed.tsx:48-49,83,87`, `optionsLogic.ts:88,111,171,178`) and in `types/events.ts:310`; `features/orderflow/tapeFilter.ts:3` documents that no tape event carries it. `alert` hits are almost all the `SVI_ALERT` topic / `svi_alerts` history domain, consumed once at `features/flow/detail/SviDetail.tsx:129` as a transitions table. No alerts inbox, no alert list, no severity-ranked feed. The closest thing to operational monitoring is `HealthTiles.tsx` on the specialists page plus the DEGRADED / NOT BUILT badges: Intel-internal, per-cycle, client-computed.

**Signal performance / outcome UI: essentially none.** `pnl` / `P&L` / `win rate` / `hit rate` / `winRate`: zero hits anywhere in `frontend/src`. `outcome` as a word appears in `features/structure/reactionsMatrix.ts` (a level-reaction matrix), `types/events.ts:427`, and the mock's `signal_attempts.outcome` filter. Intel's only outcome surface is the `LAST OUTCOME` chip (`IntelPage.tsx:97-99`) and the HIT/INVALIDATED bucketing on the board. No aggregate: no win rate, no expectancy, no per-recipe or per-tier breakdown, no R curve. `PlacementSection` shows MFE/MAE/R per signal only. `sections.ts:107` advertises "Signal lifecycle + outcomes" as a chip, but no aggregate outcome view was ever built. The data (`signal_events`, `signal_attempts`, `placement_path`, `emission_decision`) is already on the wire and already parsed into typed view models; nothing sums it.

### A7. Design system and stack

`frontend/package.json` dependencies: `react` 19.2, `react-dom` 19.2, `react-router` 7.18 (`BrowserRouter`/`Routes`/`Route`), `zustand` 5.0 (plain `create()`, several with persist), `lucide-react` 1.24, `react-markdown` 10.1, `date-fns` 4.4 (RangePicker), `@msgpack/msgpack` 3.1 (WS binary codec), `@tanstack/react-virtual` 3.14 (tape only; Intel does not use it), `@fontsource-variable/jetbrains-mono` + `@fontsource/inter`.

**No charting library.** Every chart is hand-rolled canvas or plain CSS. Intel specifically uses zero canvas: everything is CSS (`PlacementSection.tsx:11`).

**CSS approach:** plain global CSS files, one per feature, no modules, no Tailwind, no CSS-in-JS.

**Theme tokens:** `frontend/src/theme/tokens.css`: a `:root` block plus three mirrors (`@media (prefers-color-scheme: light)`, `:root[data-theme="light"]`, `:root[data-theme="dark"]`). Accent pairs (`--gold-d/-l`, `--ice-*`, `--violet-*`, `--slate-*`, `--green-*`), semantic `--bull-*`/`--bear-*`, surfaces `--bg0..--bg3`, `--line`/`--line-soft`, ink ramp `--ink`/`--ink-mid`/`--ink-low`, `--accent`, `--warn`, `--chip-bg`, `--shadow`/`--shadow-float`, an SVG cursor per theme. A `data-scheme="custom"` MetaTrader palette exists alongside. `theme/base.css` holds resets + `--font-mono`.

**Dark/light:** `theme/theme.ts`: `applyThemeAttrs` stamps `data-theme` / `data-scheme` / `data-accent` / `data-updown` / `data-chtext` on `<html>`; `system` deletes `data-theme` and falls through to `prefers-color-scheme`. `applyStoredTheme()` runs before `createRoot` (`main.tsx:15`). A `MutationObserver` reflects host-driven attribute toggles back into the store; `useThemeVersion()` is a `useSyncExternalStore` trigger for canvas consumers. Product tint maps `gc` to gold, `es` to ice, `nq` to violet. Dark is the default.

**Fonts:** self-hosted (`main.tsx:1-5`), JetBrains Mono Variable for `.num` / mono surfaces, Inter 400/500/600 for UI.

**Vite:** `frontend/vite.config.ts`: single entry (`frontend/index.html`), React plugin only, a `define` stamping `__APP_VERSION__`, a dev-only `/ws` proxy to `https://localhost` that rewrites `Origin` for the server's handshake allowlist. No path aliases; every import is relative, which makes extraction mechanical.

**tsconfig:** project references; `tsconfig.app.json` covers `src` with `strict`, `noUnusedLocals`, `noUnusedParameters`, `erasableSyntaxOnly`, `verbatimModuleSyntax`, `moduleResolution: bundler`, `jsx: react-jsx`. TypeScript `~6.0.2`. Single app, one entry.

**Tests:** vitest 3.2, `environment: 'jsdom'`, `setupFiles: ['./src/test/setup.ts']` (`frontend/vitest.config.ts:13-15`), `@testing-library/react` + `jest-dom`, run via `npm test`. Playwright headless gate scripts per phase (`headless:p9`, `headless:p12`, `headless:p13`, `headless:p15` are Intel's). **Intel test count: 24 files** (18 at `features/intel/*.test.ts(x)`, 6 under `specialists/`). For scale: chart 45, heatmap 26, intel 24, flow 14, orderflow 8, structure 5, options 4.

### A8. Frontend v2 mockup

`docs/frontend-v2-mockup.html` exists and is the appearance authority the code defers to (`sections.ts:11`, `Rail.tsx:20`, `tokens.css:1-2`), but it contains no Intel design. The rail button is there (`:293`, `data-page="ai"`, INTEL label + Sparkles path), and the page (`:477-482`) is a placeholder card: heading, one-line description, four chips, and the note `SPECCED IN THE SPRINT PLAN, NOT PART OF THIS MOCKUP`. `features/intel/intel.css:1-2` says the same. The mockup's chip says "Six-dimension vote view" while `sections.ts:110` says "Four-dimension vote view"; the shipped `FusionStrip` uses `PIP_COUNT = 4` (`FusionStrip.tsx:17`), so the code is right and the mockup is stale. **No design contract exists for the Intel page.** Every layout decision lives in component docstrings (`IntelPage.tsx:1-11`, `SpecialistsPage.tsx:1-9`, `CycleTimeline.tsx:1-20`).

### A9. Agent A's assessment

`features/intel` lifts out cleanly, cleaner than any other section in the app. The blast radius is three import lines in `app/`, and the feature has zero imports from `features/chart`, `features/flow`, `features/orderflow`, `features/structure`, or `features/options`; nothing in those features imports Intel either. The one genuine structural coupling is `app/App.tsx:43` mounting `useSignalFeed` at shell level, a deliberate inversion so the chart's pin overlay (`features/chart/useOverlayData.ts:496,522`, reading `store/signals` imperatively) stays live on every section. That hook and `store/signals.ts` are shared infrastructure that happens to live in the intel folder; on extraction they either stay behind in the terminal (and are duplicated in the standalone app) or are promoted into a shared package consumed by both. The second-order coupling is the BIAS switch: `SignalBoard.tsx:353` and the chart both read `overlaySettings.pinsGear.bias` by design, so a standalone Intel either forks that flag or loses the guarantee that the two surfaces agree.

What a standalone app must take is a well-defined, fairly small kit: the transport stack (`DataSource` interface + `WebSocketDataSource`/`MockDataSource` + `ConnectionManager` + `connectionGate` + `services/ws/protocol` + the msgpack codec + the `types/events` and `types/history` contract mirrors), the six shared UI primitives (`Badge`, `Chip`, `EmptyState`, `ModuleCard`, `RangePicker`, `SummaryStrip`), `lib/guard` + `lib/historyRow`, the `products` triple, the `theme/` token system, and the two shell bits the strip uses (`useMarketState`, `KillzoneChip`), the latter two being the only awkward ones since they are shell-flavoured and would probably be simplified away rather than extracted. The mock `history.ts` generators for the seven Intel domains are worth carrying too: they make the app runnable offline, and their ISO-cursor discipline is load-bearing. No mockup constrains the Intel page and no aggregate performance surface exists yet, so a standalone app inherits a complete data plane and a blank slate above it.

## Appendix B: backend data map (Agent B, Explore, 2026-09-01, HEAD 5f29deb4)

Agent B's report, verbatim, stitched from two deliveries (the first arrived truncated at section
2.2; the head was resent). Paths are under the repo root; line numbers are anchored to identifiers
that can be re-grepped.

### B1. Transport

**B1.1 The WebSocket server.** `src\booksmart\websocket\server.py`: `class WebSocketServer` at server.py:224. This is the only WS server in the repo. Bind: `HOST = "127.0.0.1"` (server.py:227), overridable by `WS_HOST`; port `self._port = int(os.getenv("WS_PORT", "8765")) if port is None else port` (server.py:344). Subprotocols: `booksmart-binary-v1` (MessagePack) / `booksmart-json-v1` (JSON), plus an auth subprotocol `booksmart-auth.<token>`. Auth (`src\booksmart\websocket\auth.py`): scrypt-hashed passphrase in `WS_AUTH_PASSPHRASE_HASH` (format `scrypt$N$r$p$<salt>$<dk>`), HMAC-SHA256 session tokens signed with `WS_AUTH_SECRET`, default TTL 12h (`issue_session_token`). Fail-closed at startup: `raise RuntimeError("WS_AUTH_PASSPHRASE_HASH and WS_AUTH_SECRET must be set")` (server.py:479). Setting `WS_AUTH_ENABLED=false` does not disable auth; it refuses to start the server at all (server.py:474). Per-IP `LoginRateLimiter(free_attempts=3, base_lockout=5.0, max_lockout=900.0)`.

**B1.2 Topics.** `VALID_TOPICS` (server.py:149), 29 entries: `TRADE, PRICE_TICK, DEPTH_SNAPSHOT, DELTA, SVI, SVI_ALERT, ABSORPTION, SWEEP, LIQUIDITY_MARKER, LIQUIDITY_KEY_LEVEL, HEDGING_PRESSURE, ECONOMIC_CALENDAR, SIGNAL_CREATED, SIGNAL_UPDATED, MARKET_BRIEF, MARKET_HOLIDAY, UOA, LARGE_TRADE, LARGE_TRADE_FT, VOLUME_PROFILE, COB_SNAPSHOT, REGIME_UPDATE, LEVEL_REACTION, OPTIONS_LADDER, KILLZONE_UPDATE, REGIME_TRANSITION, EPISODE, NEWS_STATE, HEAT_COLUMN`. `TOPIC_FILTER_BYPASS = frozenset({"REPLY", "HELLO", "OPTIONS_STATUS", "UOA_STATUS"})` (server.py:147) are delivered regardless of subscription. Delivery classes: `_LATEST_ONLY_TYPES` (server.py:250) coalesce to newest-wins; `_HISTORY_TYPES` (server.py:274) are replay rings with per-type caps (TRADE 500; ABSORPTION/SWEEP/LIQUIDITY_KEY_LEVEL/LARGE_TRADE/LARGE_TRADE_FT/LEVEL_REACTION 100; LIQUIDITY_MARKER 200; SIGNAL_CREATED/SIGNAL_UPDATED/SVI_ALERT/UOA/ECONOMIC_CALENDAR/REGIME_TRANSITION/EPISODE 50).

Signal payload shapes (`src\booksmart\websocket\serializers.py`): `serialize_signal_generated` to `SIGNAL_CREATED`: entry_price, targets, stop_loss, status, bias_reasoning, ai_provider, ai_model, plus `_PASSTHROUGH_KEYS` (serializers.py:~385): `emission_decision, declared_confidence, placement_path, episode_emission, episode_type, confirming_at, level_price, conviction, conviction_threshold`. `serialize_signal_updated` to `SIGNAL_UPDATED`: only `signal_id`, `update_type`, `target_index`. `serialize_episode` (serializers.py:1085) to `EPISODE`, mirroring the `pattern_episodes` row subset.

`HELLO` (`src\booksmart\websocket\hello.py`, `build_hello` at hello.py:39): product spec (product_id, root_symbol, exchange, tick_size, tick_value, price_decimals, contract, roll_epoch, 4-session table) and `server.{ws_contract: 2, retention_days}`. `RETENTION_DAYS` at hello.py:25 is the honest per-domain retention a range picker should bound itself by (`signal_events: 730`, `events: 365`, `delta`/`svi: 30`).

**B1.3 RPC (the real query API).** `_dispatch_history_action` (server.py:1456). Actions: `list_briefs, get_brief, list_signal_sessions, list_signals, get_signal, get_bars, get_heatmap_columns, get_large_trades, get_hello, get_history, get_settings, set_settings`, plus `login`, `subscribe`, `generate_brief`. Replies are `eventType: "REPLY"` correlated by `reqId`. `get_history` is a generic domain dispatcher: `src\booksmart\websocket\history_api.py`, `DOMAINS` registry ending at history_api.py:1002. Count-based paging with `before`/`since`; `DEFAULT_LIMIT = 1000`, `MAX_LIMIT = 5000`, `PAGE_BYTE_BUDGET = 240 * 1024`.

| domain | model | cursor | history_api.py |
|---|---|---|---|
| `specialist_findings` | `StagingSpecialistFindingModel` | `generated_at` | 935 |
| `fusion_panels` | `StagingFusionPanelModel` | `generated_at` | 943 |
| `mech_directives` | `StagingMechDirectiveModel` | `generated_at` | 961 |
| `signal_attempts` | `SignalAttemptModel` | `created_at` | 972 |
| `signal_events` | `SignalEventModel` | `ts` | 910 |
| `regime_transitions` | `BdRegimeTransitionModel` | `created_at` | 983 |
| `pattern_episodes` | `EpisodeLogModel` | `resolved_at` | 994 |
| `staging_market_briefs` / `market_briefs` | brief models | `generated_at` | 951 / 918 |

Server-side filters exist for `params.cycle_id` (specialist_findings, history_api.py:1424) and `params.outcome` (signal_attempts, history_api.py:1428). `_WIRE_COLUMNS` (history_api.py:1007) is a projection whitelist: for `specialist_findings` and `pattern_episodes`, only the listed columns are even SELECTed. `pattern_episodes.priors` and `.observed` are deliberately excluded (history_api.py:1030-1032).

**B1.4 There is no HTTP/REST API.** Grep for `FastAPI|aiohttp.web|starlette|@app.get|@router.get` matches zero files under `src\` (only two files under `docs\documentation\developer-manual\`). Everything is WS RPC. A sibling app must either speak this WS protocol (including the scrypt/HMAC handshake) or connect to Postgres directly.

### B2. Specialists

**B2.1 Keys.** `src\booksmart\ai\specialists\registry.py`: `SPECIALISTS = ("svi", "cumulative_delta", "liquidity", "volume_profile", "large_trades", "options")`. Exactly six markdown skill files exist: `skills\specialists\{svi,cumulative_delta,liquidity,volume_profile,large_trades,options}.md`.

**B2.2 What one cycle produces.** Entry: `AIOrchestrator.generate_specialist_live_bias` in `src\booksmart\ai\orchestrator.py`. One cycle produces, in order:

1. `cycle_id = str(_uuid.uuid4())` (orchestrator.py:2498).
2. A `SpecialistPanel`, always all six keys, a missing input becoming a typed DEFER rather than an absent key (`src\booksmart\ai\specialists\runtime.py`, `SpecialistPanel`; `_defer_finding`).
3. `save_staging_specialist_findings(...)` to `booksmart_data.staging_specialist_findings` (orchestrator.py:2531). If zero rows are written the whole cycle aborts (orchestrator.py:2538-2544), so a findings row implies the rest of the cycle ran.
4. `fuse_panel(...)` then `save_staging_fusion_panel(...)` to `booksmart_data.staging_fusion_panels` (orchestrator.py:2553, 2559).
5. `save_staging_mech_directive(...)` to `booksmart_data.staging_mech_directives` (orchestrator.py:2375).
6. `save_staging_market_brief(...)` to `booksmart_data.staging_market_briefs` (orchestrator.py:2670, 2999).

All six rows share `cycle_id` and `panel_id`, so a sibling can reconstruct a full cycle with one `params.cycle_id` filter.

**B2.3 Cadence.** `src\booksmart\main.py`: hourly cron `add_cron_job(generate_hourly_brief, hour=_HOURLY_MARKET_BRIEF_CRON_HOURS, minute=0, job_id="hourly_market_brief")` with `_HOURLY_MARKET_BRIEF_CRON_HOURS = "0-23"` (main.py:30); a 5-minute catch-up job `_periodic_live_bias_catch_up` / `job_id="live_bias_catch_up"` (main.py:4956, 4986-4988) with `_LIVE_BIAS_CATCH_UP_INTERVAL_MINUTES = 5` (main.py:31); session-open sentinels at 22:00 and 23:00 UTC; weekly brief Sunday 10:00. So about 24 cycles a day plus catch-ups.

**B2.4 The important production fact: findings are currently MECHANICAL, not LLM.** `docker-compose.yml` sets `AI_SPECIALIST_ENABLED: "false"` on all three product services, with the comment "Phase 6 has now retired the specialists in code, so this flips to false (D21)". But `.env.prod:204` sets `AI_MECH_DIMENSIONS_ENABLED=true`. The gate is `if not specialists_enabled and not self._mech_dimensions_enabled: return None` (orchestrator.py:2495). With mech dimensions on, the else-branch runs `panel = self._build_mech_panel(ctx, cycle_id, ladder=ladder, now=cycle_now)` and stamps `panel_provider, panel_model = "mech", "mech-dimensions-v1"` (orchestrator.py:2522-2523). Consequence for the specialists surface: `staging_specialist_findings` is being written today, hourly, with all six keys, but every row carries `provider="mech"`, `model="mech-dimensions-v1"`. The classifiers are pure functions in `src\booksmart\ai\mech_dimensions.py` (`classify_svi` at mech_dimensions.py:197, `classify_cumulative_delta` 309, `classify_liquidity` 571, `classify_options` 738, `classify_large_trades` 854, `classify_volume_profile` 953, assembled by `classify_panel_findings` at mech_dimensions.py:1041). No LLM narrative. `one_line` is generated arithmetically.

**B2.5 DEFER vs degraded.** The same event seen from two angles, defined in `src\booksmart\ai\specialists\contract.py`: `DEFER_STATE = {"svi": "NEUTRAL", "cumulative_delta": "BALANCED", "liquidity": "TWO_SIDED", "volume_profile": "BALANCE", "large_trades": "NEUTRAL", "options": "BALANCE"}` is the neutral state each key is forced to when it cannot speak. `_defer_finding(...)` in `runtime.py` (and `_defer(key, failure_class)` at mech_dimensions.py:108) builds `bias=NEUTRAL`, `state=DEFER_STATE[key]`, `trajectory=STABLE`, `confidence=0.0`, `degraded=True`, `one_line=f"insufficient evidence ({failure_class})"`. So `degraded` is the boolean flag on the row; DEFER is the content it forces; `failure_class` names the cause. Both `degraded` and `failure_class` are in `_WIRE_COLUMNS["specialist_findings"]` (history_api.py:1020-1021), so the UI can distinguish "the specialist said NEUTRAL" from "the specialist could not speak" from the wire alone.

**B2.6 `OWN_PAYLOAD_KEYS` / `get_summary`.** `registry.py` holds three parallel maps and an `assert_matrix_consistency()` that fails the boot if they disagree: `OWN_INPUT` (which ctx key gates whether a specialist may run at all; absent means DEFER), `OWN_PAYLOAD_KEYS` (the full render + digest key set per specialist; liquidity reads 9 ctx keys, options 3, the rest 1; this is what `_own_payload` (runtime.py:~632) slices out of the context), `CROSS_INPUT_SPEC` (what each specialist sees of other specialists' output). `_state_digest` (runtime.py:~636) hashes that own-payload slice to key an on-change cache, which is why `invoked_keys` / `cache_hit_keys` / `no_call_keys` appear on the panel. `OWN_PAYLOAD_KEYS` is the exact provenance map: per specialist tile, which raw domains to link out to.

### B3. Signal construction and the cascade

**B3.1 The mech directive.** `src\booksmart\ai\mech_directive.py`: `synthesize_directive` (mech_directive.py:362), a pure/total function. `_fstate(f)` (mech_directive.py:327) returns `None` for any degraded finding: a degraded specialist is silently excluded from every rule below rather than voting neutral. R1 to R8 conflict rules (fired list assembled at mech_directive.py:741): R1 flow absorbed at a HELD level, `WAIT`; R2 book defense wall, `WAIT` (suspendable by archetype D); R3 divergence, `WAIT` unless `reversal_candidate`; R4 internal flow disagreement, `WAIT`; R5 options MEAN_REVERSION fade, downgrade one conviction tier; R6 chop inside value, BALANCE / `WAIT`; R7 sweep into emptiness, cap `WEAK`, block continuation; R8 overextension, `WAIT` unless the trend carries. Regime cascade: `_select_regime` (mech_directive.py:794) to `CONTINUATION_UP | CONTINUATION_DOWN | REVERSAL_TOP | REVERSAL_BOTTOM | COILING | BALANCE`; bias is derived from the regime, never independently. Conviction ladder: `>=3 dimensions` STRONG, `==2` MODERATE, else WEAK; `WAIT` when a wait_class fired or zero dimensions align. `base_p = {"STRONG": 0.65, "MODERATE": 0.55, "WEAK": 0.40, "WAIT": 0.30}` with plus or minus 0.05 adjustments, clamped `[0.30, 0.75]`. `class MechDirective` (mech_directive.py:298): `regime, bias, conviction, primary_p, dimensions_aligned, invalidation, squeeze_watch, alt1_bias, alt1_p, alt1_activation, alt2_bias, alt2_p, alt2_activation, rules_fired, digest_text, directive_block`. Alternative probabilities are split from the residual: `rem = round(0.95 - primary_p, 2); alt1_p = _round05(rem * 0.6); alt2_p = round(rem - alt1_p, 2)`. `_build_digest` (mech_directive.py:966) produces five sections: `## PRIMARY HYPOTHESIS`, `## ALTERNATIVE HYPOTHESES`, `## KEY EVIDENCE` (per-dimension sentences plus `[CONFLICT Rx]` lines), `## KEY LEVELS & TRIGGERS`, `## ACTION WINDOW`.

**B3.2 Construction menu / recipes.** `src\booksmart\signals\construction.py`: `_VALUE_REJECT = "VALUE_REJECT_CONFIRMED"` (construction.py:30) and a separate value-area-fade literal (construction.py:31); recipe ids `RECIPE_VP_EDGE, RECIPE_ABSORPTION_HELD, RECIPE_ABSORPTION_BROKEN, RECIPE_S1/S2/S3`; `class MachineRecipeCandidate` (construction.py:223, carrying `stop_reference`, `entry_reference`, `required_stop`, `story_label`, `data_unavailable`); `class ConstructionMenu` (construction.py:280); `class ConstructionAssessment` (construction.py:295) with `to_json()` (construction.py:323) emitting `menu_status, recipe_status, selected_*, stop_status, stop_boundary, void_status, stop_hunt_status, target_status, t1_status, story_magnet_status/price, target_count, risk_ticks, low_stop_too_wide, target_matches, declaration, declaration_present, p3, p4`. Entry point `assess_construction` (construction.py:1586).

**B3.3 Emission gates.** `src\booksmart\signals\emission.py`: `_GATE_ORDER = ("H1","H2","H3","H4","B1")` (behavioral) interleaved with `_CONSTRUCTION_GATES = ("H5".."H11")`. `EmissionParams` floor 2.5, tier_medium 4.0, tier_high 6.5. `EmissionDecision.to_json()` carries `emit, final_tier, net, gates, components, primary_reason, mode, construction, counterfactual_net, counterfactual_tier, construction_would_block, construction_primary_reason`, persisted as `signal_attempts.decision_json`.

**B3.4 Is there a bull-case vs bear-case? Yes, three, at different layers.**

(a) `FusionPanel`, per-direction alignment scores. `src\booksmart\ai\specialists\fusion.py`: `long_alignment_score`, `short_alignment_score`, `long_dimensions_aligned`, `short_dimensions_aligned`, `dominant_side` (LONG/SHORT/TIE/NONE), `shared_level_weight`, `dimensions_for_bias`. Persisted to `staging_fusion_panels` and published via the `fusion_panels` history domain. This is the only genuine per-direction score pair that is already on the wire.

(b) `MechDirective`, primary hypothesis plus two ranked alternatives, with `invalidation`, `squeeze_watch`, `rules_fired` and the five-section `digest_text`. Persisted in full (`StagingMechDirectiveModel` has `conviction, primary_p, alt1_bias/alt1_p/alt1_activation, alt2_bias/alt2_p/alt2_activation, rules_fired, digest_text`, `src\booksmart\core\booksmart_data_models.py`). But the `mech_directives` history domain publishes a LEAN subset only: `normalize_mech_directive_history` serializes `brief_mode, bias, brain_bias, match_bias` and explicitly excludes conviction, primary_p, all alt fields, rules_fired and digest_text. **This is publication gap 1.** The data is in the table; the WS refuses to hand it over.

(c) `BiasLedger`, literally "the long case and the short case". `src\booksmart\episodes\ledger.py:286-291`: "The long case and short case for one product." Per side it maintains a decaying deque of `EvidenceContribution(at, weight, episode_type, side, verdict, level_price)` (ledger.py:193), where `weight` is signed: an INVALIDATED episode files negative evidence against its own side rather than positive evidence for the other. `score(side, at)` (ledger.py:493) is the decayed additive sum clamped to 0..1. `changelog(side, at)` (ledger.py:358) renders exactly the sentence a bull/bear panel wants: "long case 0.62, up from 0.48: STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10), FLOW_ABSORPTION PROMOTED at 3400 (+0.08), FLOW_ABSORPTION INVALIDATED at 3400 (-0.04)". `emission_check(side, at, enabled=...)` (ledger.py:402) returns `EmissionDecision(side, at, emit, enabled, conviction, raw_conviction, threshold, conviction_met, fresh_confirmation, freshness_window_s, confirmation_is_new)` (ledger.py:227). This is live in production: `config\templates\gc-default.yaml:150-153`, `es-draft.yaml:184-187`, `nq-draft.yaml:192-195` all set `emission_enabled: true` with per-product `conviction_threshold` (GC 0.36, ES 0.40, NQ 0.32) and `decay_half_life_s: 3600.0`. `log_enabled` defaults `True` (ledger.py:92).

**B3.5 Where the intermediate state goes.** `EpisodeRunner._flush_ledger` (`src\booksmart\episodes\runner.py:725`) runs once per side per cycle and does exactly three things with the case state: (1) `logger.info("episodes.ledger_changed", change=line)`, structlog only (runner.py:746-750); (2) `logger.info("episodes.emission_check", ... conviction=..., raw_conviction=..., threshold=..., conviction_met=..., fresh_type=...)`, structlog only (runner.py:755-774); (3) `_store_gate_decision(decision)` to `record_gate_decision` to the batch writer to `public.ledger_gate_decisions` (runner.py:775, `src\booksmart\episodes\store.py:41`). `class GateDecisionLogModel` (`src\booksmart\core\models.py:310`, `__tablename__ = "ledger_gate_decisions"` at models.py:322) columns: `at, instrument, side, emit, enabled, conviction, raw_conviction, threshold, conviction_met, confirmation_is_new, fresh_type, fresh_age_s, decay_half_life_s, freshness_window_s, reason, created_at`. Its docstring (models.py:311-320) says it exists precisely so a fit is re-runnable after log rotation, and `record_gate_decision`'s docstring (store.py:48-53) says every evaluation is stored, not only the ones that armed. **`ledger_gate_decisions` is NOT in the `DOMAINS` registry.** A repo-wide grep for `ledger_gate_decisions` in `src\` returns only `core\models.py`, `episodes\store.py` and `recorder\batch_writer.py:97`. **This is publication gap 2, and it is the single most valuable unpublished table**: a per-side, per-minute, timestamped bull-score-vs-bear-score series with the threshold and the refusal reason attached. The `ConstructionAssessment` and `EmissionDecision` intermediate state fare differently: `EmissionDecision.to_json()` lands in `signal_attempts.decision_json` (published via the `signal_attempts` domain), and the construction sub-block rides inside it. The `ConstructionMenu` / recipe candidates themselves are in-memory only; nothing writes the rejected recipes.

### B4. Signals persistence and outcomes

**B4.1 Tables.**

| table | model | notes |
|---|---|---|
| `booksmart_data.signals` | `BdSignalModel` | id, instrument, signal_type, `confidence` (Text tier, not a number), trigger, signal_code, payload JSONB, generated_at |
| `booksmart_data.signal_attempts` | `SignalAttemptModel` | created_at, instrument, `outcome`, signal_id, signal_type, confidence, `failed_gate`, bias_status, bias_fired_trigger, `veto_reason`, error_class/message, macro/micro provider+model, latency_ms, context_payload (gzip BYTEA), trigger, macro_brief_failed, suppressed_duplicate, `decision_json`, `atr_points` |
| `booksmart_data.signal_events` | `SignalEventModel` | ts, signal_id (joins `signals.signal_code`), update_type, target_index, instrument, signal_type, confidence |
| `public.pattern_episodes` | `EpisodeLogModel` (models.py:266) | episode_type, instrument, side, level_price, verdict, opened_at, resolved_at, duration_seconds, session_bucket, instant_regime, confirmed_regime, transitions/priors/observed JSONB |
| `public.ledger_gate_decisions` | `GateDecisionLogModel` (models.py:310) | see B3.5, unpublished |
| `public.absorption_events` | `AbsorptionEventModel` | has `outcome`, `displacement_ticks`, `refill_ratio`, `peak_displacement_ticks`, `prior_fizzles_at_level` |

`signal_attempts.outcome` vocabulary (`src\booksmart\signals\attempts.py:37-49`): `EMITTED, NO_SIGNAL, VETOED, PIPELINE_ERROR, GATED, SKIPPED`. `signal_events.update_type` vocabulary (`src\booksmart\signals\outcomes.py:29`): `CONFIRMATION, INVALIDATION, TARGET_HIT, STOP_HIT, REVERSED`, written by `main._persist_signal_event` on every `SignalUpdated`. `pattern_episodes.verdict` (`src\booksmart\episodes\events.py:24`): `PROMOTED / INVALIDATED / EXPIRED`. The docstring at events.py:1-8 states the design intent: "a log carrying only the episodes that worked has no denominator", so failures are rows, not discards. This table already has the shape a performance page wants; it describes patterns, not signals.

**B4.2 Columns that matter for a performance page.** For emitted signals: `signals.signal_code`, `generated_at`, `confidence` (tier string), `instrument`, `payload`. For the funnel: `signal_attempts.outcome / failed_gate / veto_reason / decision_json`, and `attempts.summarize()` (attempts.py:235) already computes `total, outcomes, suppressed_duplicates, failed_gates, veto_reasons` over an arbitrary `[since, until]` window, product-scoped. For lifecycle: `signal_events` joined on `signal_id == signals.signal_code`; `outcomes.summarize_signal_events()` (outcomes.py:48) returns `update_type_counts` and `mean_time_to_first_target_by_tier`.

**B4.3 Is there outcome/attribution tracking after emission? Yes, partially, inside a JSONB blob rather than a table.** `src\booksmart\signals\path_metrics.py`: `class SignalPathSampler` (path_metrics.py:108) is the only MFE/MAE machinery in the repo. `PATH_VERSION = 1` (path_metrics.py:28), `HORIZON_SECONDS = 3600`, `ACTIVATION_TIMEOUT_SECONDS = 3600`, `FLUSH_SECONDS = 60`. States: `PENDING_ENTRY / ACTIVE / TERMINAL`. Terminal reasons: `STOP_HIT, TARGET_LADDER_COMPLETE, INVALIDATION, REVERSED, HORIZON_60M, ENTRY_NOT_TOUCHED`. `initialize()` (path_metrics.py:126) seeds a dict with `mfe_points/mfe_ticks, mae_points/mae_ticks, planned_risk_points/ticks, t1_reward_points/ticks, target_crosses[{index, planned_price, first_cross_at, first_cross_price}], terminal_at/terminal_price/terminal_reason`. The module docstring: "State lives under `signal["placement_path"]` and is a plain JSON-serialisable dict so it rides the existing signal payload with no table / migration." It is running: `self._path_observer_active = (archetype_construction_mode != "legacy" and construction_params is not None)` (orchestrator.py:486); the mode comes from `instance.features.archetype_construction` (main.py:3183), and all three production profiles set it to `shadow` (`config\profiles\gc.yaml:22`, `es-draft.yaml:25`, `nq-draft.yaml:24`); `construction_params` is built whenever the mode is not `legacy` (main.py:3137-3149). So `placement_path` MFE/MAE data exists today, in `signals.payload -> 'placement_path'`, and is republished on the wire because `placement_path` is in `_PASSTHROUGH_KEYS`.

What does NOT exist: no `signal_outcomes` table; no columns named `mfe`, `mae`, `hit_target`, `stopped_out`, `resolution`, `win_rate` anywhere in `src\`; no win-rate, expectancy, R-multiple or hit-rate computation anywhere in the production path (`summarize_signal_events` computes counts and mean time to first target, nothing about profitability); `src\booksmart\research\episode_outcomes.py` (`favourable_excursion`, `EpisodeScore`, `OutcomeVerdict.HIT/MISS/UNSCORABLE`) is an offline research module, not wired into the runtime, and it scores episodes, not signals; MFE/MAE is per-signal and buried in JSONB with no index and no aggregate.

### B5. Monitoring

`src\booksmart\monitoring\service.py`: `class MonitoringService` (service.py:346).

**B5.1 Alert catalogue.** `_THRESHOLDS: list[dict]` (service.py:90) holds about 18 rules, plus 3 appended in `__init__`:

| metric | condition | severity |
|---|---|---|
| `process.memory_mb` | > 1500 | WARNING |
| `db.healthy` | == 0 | CRITICAL |
| `db.tape_stalled` | == 1 | CRITICAL |
| `feed.connected` | == 0 | CRITICAL |
| `feed.last_tick_age_seconds` | > 120, sustain 0 | CRITICAL |
| `bridge.connected` | == 0 | CRITICAL |
| `bridge.heartbeat_rtt_ms` | > 5000 | WARNING |
| `bridge.heartbeat_age_seconds` | > 120, sustain 0 | WARNING |
| `bridge.feed_age_seconds` | > 180, sustain 0 | CRITICAL |
| `bridge.feed_age_seconds.warning` | > 60, ceiling 180, sustain 120 | WARNING |
| `options.connected` | == 0, sustain 300 | CRITICAL |
| `event_loop.lag_ms` | > 2000 | WARNING |
| `recorder.write_errors` | delta > 0 | CRITICAL |
| `recorder.ingest_loss_rows` | delta > 0 | CRITICAL |
| `recorder.rows_dropped` | delta > 0 | WARNING |
| `bridge.gateway_rotations` | delta > 0 | WARNING |
| `bridge.nats_dropped_ticks` | delta > 0 | WARNING |
| `db.pgdata_growth_gb_per_day` | (appended in `__init__`) | WARNING |
| `db.pgdata_days_to_full` | < `_PGDATA_DAYS_TO_FULL_WARN` (default 21) | WARNING |
| `db.hypertable_size.heatmap_columns` | > 8 GiB | WARNING |

Timing constants: `_SUSTAINED_SECONDS = 120` (service.py:285), `_COOLDOWN_SECONDS = 600` (286), `_COLLECTION_INTERVAL = 30` (287), `_HEARTBEAT_INTERVAL = 300` (288). Rate-limited extras: `_RECONNECT_RATE_COUNT = 2` over `_RECONNECT_RATE_WINDOW_SECONDS = 1800` (297-299), `_PIPELINE_DURATION_WARN_MS` with a 600 s cooldown (304-307). So the severity vocabulary is exactly two values: WARNING and CRITICAL.

**B5.2 Delivery.** `self._bot.broadcast_monitoring(rendered, severity=severity)`. `src\booksmart\telegram\bot.py:679-688`: CRITICAL routes to `monitoring_critical_thread_id` when configured, else falls back to `monitoring_thread_id`. None of the three production profiles configures a critical thread (`config\profiles\{gc,es-draft,nq-draft}.yaml` each declare only `monitoring: 1` under `threads`), so today both severities land in the same Telegram thread. Alongside each broadcast: `logger.warning("monitoring.alert_fired", ...)`.

**B5.3 Are alerts persisted? No.** `_persist_metrics` writes only to `public.system_metrics` (`SystemMetricModel`, PK `time + component + metric_name + instrument`, `value Numeric(20,4)`, `labels JSONB`). That is the gauge, not the alert. Grep for `alert_history`, `monitoring_events`, `__tablename__ = "alerts"` finds nothing in `src\`. Alerts go to Telegram and to structlog, and nowhere else. A monitoring page with a date range and severity ranking must either (a) re-evaluate `_THRESHOLDS` against the `system_metrics` history, feasible since every gauge behind every rule is stored there with a timestamp, or (b) get a new alert table added upstream. Agent B leaned to (a) as viable, with the catch that the stateful rules (`sustain`, `cooldown`, `ceiling`, the `delta_gt` counters) must be re-implemented faithfully or the reconstruction will not match what Telegram said. (Section 1.4 above recommends (b).)

**B5.4 Neighbours.** `src\booksmart\monitoring\watchdog.py`: a separate process (`python -m booksmart.monitoring`, `__main__.py:9`) running a dead-man check: `_HEARTBEAT_QUERY` (watchdog.py:36) is `SELECT MAX(time) FROM system_metrics WHERE component='heartbeat' AND metric_name='alive' AND instrument=:instrument`, `_STALE_THRESHOLD = 120`, `_COOLDOWN_SECONDS = 600`; product-scoped from `BOOKSMART_PROFILE` (watchdog.py:51-57); skips checks when the market is closed. `signal_attempts_digest.py`: daily Telegram digest wrapping `attempts.summarize()` over 24 h, output only. `specialist_findings_digest.py`: `build_digest_text` (24), `_mech_directive_lines` (81), `publish_specialist_digest` (135), Telegram only. `consumer_stall.py`: `class FeedConsumerWatchdog` (37), `_DEFAULT_STALL_SECONDS = 10.0`. `registry.py`: `class MetricsRegistry` / `MetricPoint`, the in-memory gauge registry that `_persist_metrics` drains. `heap_census.py`: memory diagnostics, `_HEAP_CENSUS_INTERVAL = 600.0`.

### B6. Packaging and reuse

`pyproject.toml`: `name = "booksmart"`, `version = "0.1.0"`, `requires-python = ">=3.11"`; hatchling, `[tool.hatch.build.targets.wheel] packages = ["src/booksmart"]`, clean src layout. No `[project.scripts]` and no entry points at all; every process starts as `python -m booksmart...`. `[project.optional-dependencies]` has only `dev`; no `client` / read-only extra. Key deps: `sqlalchemy[asyncio]>=2.0`, `asyncpg`, `aiosqlite`, `psycopg2-binary`, `alembic`, `apscheduler`, `python-telegram-bot`, `anthropic`, `google-genai`, `openai`, `numpy`, `pydantic` + `pydantic-settings`, `structlog`, `aiohttp`, `websockets>=14.2,<15`, `scipy`, `psutil`, `nats-py`, `msgpack`, `pyyaml`.

**B6.1 Would `pip install -e ../booksmart-terminal` work from a sibling? Yes mechanically, but it drags the whole world in.** `src\booksmart\__init__.py` is three lines (`__version__` only). What the model modules import: `core\database.py` is clean (stdlib + SQLAlchemy, no `config` import; gives `Base` (database.py:52), `init_postgres` (64), `get_pg_engine` (90), `get_pg_session` (97), `pg_health_check` (113), `wait_for_postgres` (131), `close_postgres` (169), `PG_COMMAND_TIMEOUT_S = 30.0` (48)). `core\booksmart_data.py` is clean (SQLAlchemy plus `PG_COMMAND_TIMEOUT_S`; gives `init_booksmart_data` (82), `get_bd_engine` (130), `get_bd_session` (139), `bd_ready` (157), `bd_is_sqlite` (162), `bd_degraded` (173), `close_booksmart_data` (182)); both are module-global singletons initialised by an explicit `init_*(database_url)` call, no `Settings` object consulted. `core\booksmart_data_models.py` is clean (SQLAlchemy plus `from .database import Base`); this module alone gets every `booksmart_data` table. `core\models.py` is not clean: it imports `..episodes.events`, `..episodes.ledger`, `..indicators.large_trades.types`, `..options.uoa.types` and `.types` at module scope (models.py:22-40), so pulling `EpisodeLogModel` or `GateDecisionLogModel` transitively drags in the episodes ledger, the killzone scheduler, the indicators package and the options package. It will import, none of those touch `config` at import time, but it is a heavy dependency edge, and `episodes\base.py:24` instantiates `_SCHEDULER = KillzoneScheduler()` at module scope.

Minimum module set for a read-only sibling: `booksmart.core.database` (Base, init_postgres, get_pg_session); `booksmart.core.booksmart_data` (init_booksmart_data, get_bd_session, bd_ready); `booksmart.core.booksmart_data_models` (BdSignalModel, SignalAttemptModel, SignalEventModel, StagingSpecialistFindingModel, StagingFusionPanelModel, StagingMechDirectiveModel, StagingMarketBriefModel, BdRegimeTransitionModel); `booksmart.core.models` (EpisodeLogModel, GateDecisionLogModel, SystemMetricModel; heavy import graph). A read-only sibling should call `init_postgres(url)` / `init_booksmart_data(url)` with its own read-only Postgres role and never import `booksmart.config` or `booksmart.products`. `booksmart.products.load_profile_from_env()` raises without `BOOKSMART_PROFILE` (`monitoring\__main__.py:12-14` documents this). `websocket\hello.py:52-53` and `history_api.py:1362` both do lazy in-function imports of `get_active_instrument_provider` / `get_active_product`; do not copy those code paths.

**B6.2 Sibling precedent: there is none.** Grepping `fxdesk|fx_desk|sub-project|subproject|sibling` across the repo (including `docs\` and `tasks\`) returns matches only for the phrase "the sibling repo", which `AGENTS.md:319, 582, 587` uses to mean the predecessor repo `Projects/booksmart`, not a consuming sub-project. No project has ever consumed `booksmart` as a library, and nothing in the packaging anticipates it.

### B7. Compose topology

`docker-compose.yml` services: `booksmart` (GC product process, no published ports), `booksmart-es` (ES, none), `booksmart-nq` (NQ, none), `watchdog` (`python -m booksmart.monitoring`, none), `nats` (`4222`, `8222`), `rithmic-bridge` (none), `timescaledb` (`5432`). All three product services set `WS_HOST: 0.0.0.0`, `WS_AUTH_ENABLED: "true"`, `AI_SPECIALIST_ENABLED: "false"`. Volumes: `D:/booksmart-data:/app/data`, `./skills:/app/skills`, `./config:/app/config`. `deploy\docker-compose.caddy.yml` is the production overlay: `caddy` pinned to `caddy:2.11.4@sha256:af5f...`, publishing `80:80` and `443:443`, the only publicly exposed service; mounts `./deploy/Caddyfile` and `./frontend/dist:/srv/booksmart-ui:ro`; uses `ports: !reset []` to withdraw the host publication of `nats` and `timescaledb`. `deploy\Caddyfile`: `root * /srv/booksmart-ui`, SPA fallback `try_files {path} /index.html`; `handle /ws/gc* { reverse_proxy booksmart:8765 }`, `/ws/es*` to `booksmart-es:8765`, `/ws/nq*` to `booksmart-nq:8765`; CSP `connect-src 'self' wss://{$CADDY_DOMAIN}`; a global log filter deletes `request>headers>Sec-Websocket-Protocol` (the auth token rides in the subprotocol). Non-prod: `docker-compose.staging.yml` maps `8767:8765`, `docker-compose.dev.yml` maps `8768:8765`.

Is there an obvious slot for a fourth read-only service? Yes, and the shape is established: a service on the compose network with no published ports, then one `handle /signals*` (or a dedicated subdomain block) in `deploy\Caddyfile` reverse-proxying to it, the pattern the three `/ws/{gc,es,nq}*` handles use. Caddy already terminates TLS and serves a SPA from a bind mount, so a second `frontend/dist`-style mount is a one-line addition. Three things to plan for: the new service needs `DATABASE_URL` pointing at `timescaledb` on the internal network, with a read-only Postgres role, since nothing in the codebase enforces read-only at the application layer; if it wants live data it must speak the WS handshake (scrypt + HMAC subprotocol) against `booksmart:8765`, there being no HTTP alternative; the CSP `connect-src 'self' wss://{$CADDY_DOMAIN}` needs widening if the new UI connects anywhere else.

### B8. Agent B's assessment

Of the four surfaces, two are already fed and two are not. The specialists page is ready today: `staging_specialist_findings` and `staging_fusion_panels` are written hourly (plus 5-minute catch-ups), carry all six keys with `degraded`/`failure_class` so DEFER is distinguishable from a genuine NEUTRAL, are joinable by `cycle_id`/`panel_id`, and are already served over the `specialist_findings` / `fusion_panels` WS domains, with the caveat that in production `AI_SPECIALIST_ENABLED=false` and `AI_MECH_DIMENSIONS_ENABLED=true`, so every row is `provider="mech"` and there is no LLM prose to render. The signal performance page is half-fed: the funnel (`signal_attempts.outcome/failed_gate/veto_reason/decision_json`) and the lifecycle (`signal_events` with TARGET_HIT/STOP_HIT) are both persisted and published, and `placement_path` MFE/MAE is being written today (all three profiles run `archetype_construction: shadow`, which arms `_path_observer_active`), but it lives un-indexed inside `signals.payload` JSONB with no table, no aggregate, and no win-rate/expectancy/R-multiple computed anywhere in the runtime; this would be the first such calculation. The live bull/bear construction view has excellent data that is systematically withheld: `MechDirective` persists conviction, `primary_p` and two ranked alternatives with activations, and `BiasLedger` maintains a genuine signed long-case/short-case score whose every evaluation is stored in `public.ledger_gate_decisions`, yet the `mech_directives` WS domain serializes only a four-field lean subset, and `ledger_gate_decisions` is not in the `DOMAINS` registry at all. The monitoring history page has no data source whatsoever: alerts fire to Telegram and a `monitoring.alert_fired` structlog line and are never persisted as rows. The single biggest gap is publication, not persistence, and the sharpest instance is `public.ledger_gate_decisions`: a per-side, per-cycle, timestamped bull-score-versus-bear-score series with threshold, freshness and refusal reason attached, written continuously on all three products, that no wire protocol will hand over. Since there is no HTTP API and no precedent for consuming `booksmart` as a library, Agent B's own suggestion for a Python sibling was a direct read-only Postgres connection importing just `core.database`, `core.booksmart_data` and `core.booksmart_data_models`, reserving the WS client for the live surfaces; section 1.1 above weighs that against the SPA-only shape and recommends the latter.

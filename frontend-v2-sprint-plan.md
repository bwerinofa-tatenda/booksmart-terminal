# Frontend v2 — "BookSmart Terminal" — Sprint Plan

**Status:** LOCKED — approved by operator 2026-07-06. Ready to build on operator go-ahead.
**Amended 2026-07-12:** Regime Monitor (replaces the retired Buy/Sell Program detector) + historical initial-load/scrollback (§4.9) integrated.
**Amended 2026-07-12 (greenlight):** custom canvas chart engine (D22 — the mockup's renderer, ported; lightweight-charts is out), mockup = appearance authority, base `main@fea679c` in worktree `D:/booksmart-terminal-frontend`, baseline-diff backend gates, operator-away arbitration (Fable max + run-report log).
**Implementer:** Opus 4.8 (**high**) — user-directed for this sprint (standing default is xhigh; this is a per-sprint override). Pure-mechanical transcription slices (fixtures, YAML/JSON, CSS token blocks) MAY be delegated to Sonnet 5 / Haiku 4.5; anything touching logic stays with the implementer.
**Design authority (amended 2026-07-12):** the MOCKUP (`docs/frontend-v2-mockup.html`) is the binding authority for APPEARANCE — visuals, layout, spacing, colors, typography, affordances; the final product must look exactly like it. THIS PLAN remains the authority for architecture, behavior, data contracts, and anything the mockup doesn't show. On appearance conflict the mockup wins; on everything else the plan wins. All decisions are pre-locked; implementation is transcription + wiring, not design. If reality contradicts a plan anchor (a referenced symbol moved, a gate fails unexplained), **STOP and surface — no improvised fixes**; operator is away for this run → **Fable max arbitrates**, decision logged in `docs/frontend-v2-run-report.md` for operator review.
**Visual contract (mockup):** https://claude.ai/code/artifact/fc3e1747-a2fa-441a-a28a-2d240673a871 (v3-locked). Source copy: keep a snapshot at `docs/frontend-v2-mockup.html` (P0 copies it in for offline reference).
**Branch:** `sprint/frontend-v2` off **local** `main@fea679c`, built in the git worktree **`D:/booksmart-terminal-frontend`** (C: critically low — 0.11 GB free 2026-07-12; npm cache relocated to `D:/npm-cache`; the main repo dir stays on `symbol-agnostic`). The earlier `1a199a4` base is VOID — that commit does not exist here (repo reseeded 2026-07-10 from booksmart_skeleton). origin push is blocked on the GitHub token (`gh auth login` as bwerinofa-tatenda + `gh auth setup-git` fixes it) — build proceeds regardless; nothing here needs origin.
**Date:** 2026-07-06

**Required reading for the implementer before P0:**
1. Durable v1 lessons (inline — this is the complete list; the charting-library bug class dissolved with the custom engine, D22): (a) **StrictMode-idempotent create/destroy** — dev double-mounts every effect; every subscription and canvas/engine lifecycle must be re-entrant and cleanly disposed; (b) **never store pixel coordinates or derived render state in React state** — render internals live in the controller/engine, React sees declarative props only; (c) **dedup/stale guards on every stream insert** (monotonic ts or id-set) so reconnect replays and double delivery are no-ops.
2. `client/src/services/data-source/` + `client/src/services/mocks/` — the port sources (§2.6).
3. `src/booksmart/websocket/server.py`, `serializers.py`, `auth.py` — the backend being extended (P1).

---

## §0 Context & goals

The v1 frontend (`client/`, ~19.7k LOC, React 19 + Vite 8 + lightweight-charts v5) is **scrapped**: structurally sound at the bottom (WS worker, auth, mock seam, LWC primitives) but phase-sediment above (12 sequential build phases, two charting paradigms, a 20-ref bag through 5 hooks, inline-style theming, no router, no production serving path). It stays in-tree **read-only as port reference** until P11 deletes it. **There is no fallback app — the bar is a flawless build.**

v2 is a six-section trading terminal ("BookSmart Terminal") for GC/ES/NQ:

| Section | Route | Content |
|---|---|---|
| Chart | `/{product}/chart` | price chart + overlay suite + toolbar |
| Flow | `/{product}/flow` | delta / SVI / regime / COB / session-CVD dashboard |
| Orderflow | `/{product}/orderflow` | unified live event tape + stats |
| Structure | `/{product}/structure` | key levels / volume profile / level reactions / session ranges |
| Options | `/{product}/options` | GEX ladder / hedging detail / UOA / 0DTE |
| Intel | `/{product}/intel` | AI briefs reader + signal lifecycle board |

The backend gets a **data plane** (P1): everything stays on the single authenticated WebSocket (NO HTTP API is introduced) — new live events, ranged history queries, topic subscriptions, a `HELLO` product-metadata payload, server-persisted user settings, and an explicit frame-size bound.

**Deployment target topology** (symbol-agnostic sprint, running in another session): three per-product BookSmart processes (`booksmart-gc|es|nq`) on one spine (one bridge / one NATS / one shared TimescaleDB). v2 is architected for that (per-product WS endpoints, config-driven product registry) but **built and verified against today's single GC process + mock mode**. ES/NQ light up by flipping `enabled: true` in the product registry when those services exist.

**Non-goals (explicit):** multi-user accounts (single-operator passphrase auth only); drag-and-drop workspace layouts (density system covers v1; modules are self-contained so a workspace can layer on later); backend de-golding (owned by the symbol-agnostic sprint); trading/order entry; mobile layout (usable ≥1024px is required, phone-first is not); Storybook (a kitchen-sink route replaces it); i18n.

### §0.2 Execution & model routing

- Per-phase loop (proven in the v1 rebuild + booksmart-data): **written spec (this plan §5) → implement (Opus 4.8 high) → main-agent line-level review → independent gate → deterministic commit by the orchestrating agent** (LLM git staging is unreliable — commits are path-scoped `git add <files>` by the main agent, never by builder subagents).
- **Fable is available at implementation** (the 2026-07-06 "not available" operator constraint was LIFTED as of 2026-07-10). This plan was authored and self-reviewed at Fable 5 max — treat every §5 spec and §4 schema as reviewed truth; the reviewers below check the CODE against the PLAN, never redesign.
- Per-phase review (after EVERY phase): **Fable at xhigh effort, read-only reviewer agent** — reviews the incremental diff since the previous review; never redesigns; ≤2 fix cycles. The main-agent line-level review still precedes it; commits stay deterministic path-scoped by the orchestrator (read-only reviewer agents NEVER stage or commit — one overstepped and committed unprompted on 2026-07-05). Replaces the former Opus 4.8-max opus-reviewer.
- Milestone model-council reviews (GPT-5.6-sol via codex exec, read-only, verdict-bounded prompts — codex verified available 2026-07-12; probe again before each council): at each milestone the Fable reviewer and GPT-5.6-sol review independently, findings merge, disagreements reconcile, unresolved → **Fable max arbitrates** (operator away for the run), call logged in the run report for operator review; fixes by the implementer. These are milestone gates ON TOP OF the per-phase reviews, not a replacement. Codex retry policy: 3 attempts before declaring usage-limited; the 30%/60% councils may then run Fable-only (logged in the run report); the 100% council MUST include codex — wait/reschedule, never skip.
  - **30% (after P3):** Fable xhigh + GPT-5.6-sol xhigh — reviews P0–P3.
  - **60% (after P6):** Fable xhigh + GPT-5.6-sol xhigh — reviews the increment P4a–P6.
  - **100% (after P11, final):** Fable **max** + GPT-5.6-sol xhigh — reviews the increment P7–P11 AND does the whole-branch final pass; replaces the former GPT-5.5-xhigh + Opus 4.8-max final verify.
- Gates: frontend = `npm run lint && npm run test -- --run && npm run build` (+ knip in P0/P11); backend = `PYTHONPATH=src python -m pytest tests -q --continue-on-collection-errors` measured as **no NEW failures vs the pre-P1 captured baseline** (baseline is NOT green — ~140 pre-existing failures / 8 collection errors from src↔tests drift) `&& python -m ruff check src scripts tests` (ruff clean, no baseline). `graphify update .` after each phase that touches `src/`.
- Commit messages: informational point-form body, **no AI attribution of any kind** (no Co-Authored-By, no "Generated with" footers).
- Browser verification (headless Chromium, mock mode) at P3, P4b, P9, P11: zero console errors / pageerrors is a hard gate.

### §0.3 Blockers before P0 (RESOLVED 2026-07-12 — pre-flight verified)

- **B1 — C: disk space — RESOLVED.** C: is critically low (0.11 GB free, 2026-07-12) and stays out of the build path entirely: ALL build work runs in the git worktree `D:/booksmart-terminal-frontend`, npm cache relocated to `D:/npm-cache` (node v25.4.0 / npm 11.7.0 verified). Nothing heavy is written to C:.
- **B2 — branch base — RESOLVED.** `sprint/frontend-v2` branches off local **`main@fea679c`** in the dedicated worktree `D:/booksmart-terminal-frontend`; the main repo dir stays on `symbol-agnostic`. (`1a199a4` does not exist in this repo — reseeded 2026-07-10 from booksmart_skeleton; per §0.4, if main has advanced, branch from current local main and note it.)

### §0.4 Resume protocol — the implementation session continues THIS conversation

The design session ended 2026-07-06 with everything locked and nothing built. Any future session (or fresh context) resumes as follows, in order:

0. **Read the state file FIRST**: `docs/frontend-v2-sprint-state.md` — live run state (current phase, last commit, pending fixes, council verdicts). A cron continuation timer re-invokes the run session; on wake, resume from this protocol and keep the state file current at every phase boundary. Operator is away for the run: anywhere this plan escalates to the operator, **Fable max arbitrates and the call is logged in the run report** for later operator review.
1. **Read this plan in full** — it is the architecture/behavior authority. Then open `docs/frontend-v2-mockup.html` in a browser (hosted copy: the artifact URL in the header) — it is the BINDING appearance authority (header block) and every control in it is functional.
2. **Read memory** `project_frontend_v2_terminal.md` — session history, decisions ledger, coordination state.
3. **Verify preconditions, don't assume:** worktree `D:/booksmart-terminal-frontend` exists on `sprint/frontend-v2` (base `main@fea679c` **or its descendant** — the symbol-agnostic sprint may have advanced main; branch from current local main and note it); npm cache on `D:/npm-cache` (C: stays untouched); actual alembic head (D31); `client/` presence — verified in the working tree 2026-07-12 (the old `git show 1a199a4:…` fallback is MOOT: that commit does not exist post-reseed; if `client/` ever disappears early, read port sources from this repo's own git history at the deleting commit's parent).
4. **Self-locate:** `git log --oneline` on `sprint/frontend-v2` — phases commit as `Frontend v2 P<N>…`; resume at the first phase with no commit. No commits and no branch → start at B2 then P0.
5. **Model routing per §0.2** (implementer Opus 4.8 high; per-phase review Fable xhigh READ-ONLY after every phase; milestone councils Fable + GPT-5.6-sol at 30%/60%/100%). Commit per verified phase without asking; no AI attribution; deterministic path-scoped staging by the orchestrating agent.
6. **Do not re-litigate decisions.** Ambiguity or contradiction with reality → STOP and surface — **Fable max arbitrates** (operator away), decision logged in the run report for operator review.

---

## §1 Locked decisions (ledger)

Product/UX:
1. **Six sections** Chart / Flow / Orderflow / Structure / Options / **Intel** (short for intelligence — never label it "AI" in the UI).
2. **Layout = dashboards + density system**: each section is a vertically scrolling page on a 12-col grid; **sticky summary strip** of live headline chips per section (chips scroll to modules); **three zoom levels** per indicator (chip → curated fixed-height module body → full detail route with date-range); **per-module collapse** to a headline row, persisted.
3. **Routing** = react-router v7, URLs `/{product}/{section}` and `/{product}/{section}/{indicator}` (detail). Unknown product/section → redirect `/gc/chart`. The v1 store-held `activeSection` pattern is dead.
4. **Products**: GC / ES / NQ via a config-driven registry (§2.4); per-product WS endpoints `/ws/{gc|es|nq}` (Caddy paths). ES/NQ ship `enabled: false` until their backend processes exist → rendered dimmed with an OFFLINE tag, not hidden.
5. **Peek** (ES↔NQ only): docked card with sibling last price + session Δ%, CVD sparkline, **session CVD value** (`full_session_cvd` from the sibling's DELTA — §4.3 extension), SVI regime chip, non-confirmation cue, SWAP button, **hide button**, **position toggle top/bottom** (both also in Settings). Positions: bottom = `right:14px; bottom:14px`; top = `right:14px; top:56px`, and while top-peek is visible the section summary strips gain 250px right padding (shell-level class) so nothing is obscured. GC has no pair → no peek.
6. **Top bar**: brand · product switcher (live last + Δ% chips; flicker on tick) · **hedging-pressure strip with DTE dropdown** (ALL/0DTE/1DTE/WEEKLY/MONTHLY, fed by `OPTIONS_LADDER` buckets) · feed-status dot · NY clock + CAT clock · theme toggle · settings.
7. **Rail**: 56px icon+label; active item = `color: color-mix(in srgb, var(--accent) 72%, var(--ink)); background: color-mix(in srgb, var(--accent) 14%, transparent)` (the "slightly brighter" selected state — exact values, don't improvise).
8. **Chart toolbar**: timeframe set `5M/15M/1H/4H/1D` (5M–4H aggregated client-side from 1-min bars; 1D = `get_history daily_bars` + a developing last candle aggregated from today's 1-min buffer); CANDLES/LINE toggle; **cursor mode crosshair/pointer** (crosshair = vertical + horizontal dashed lines + time chip on x-axis + price chip on y-axis); OVERLAYS popover; OHLC readout of hovered (else last) bar.
9. **Chart overlays** (each: master toggle + per-overlay gear, persisted per product): key levels with line-label descriptions; high resting orders (COB blocks, deduped vs key levels within ε = 3 ticks — configurable in its gear); large trades; **liquidity stack/pull markers** (up-triangle bull = stacking, down-triangle bear = pulling, at level price, size label); GEX walls + zero-gamma (DTE-scoped, follows header DTE by default with per-overlay override); session shading; event + signal pins (absorption/sweeps/reactions/signals — one master toggle, per-type checkboxes in its gear).
10. **Marker size modes** (per overlay that renders bubbles/triangles/squares): `relative` (DEFAULT — scale each mark against the largest same-kind object **currently in view**, clamped to [6px, 22px] radius/edge) | `static` (fixed px, default 8). Setting lives in each overlay's gear.
11. **Chart text size**: five steps `XS/S/M/L/XL` = canvas font factors `{xs:7.5, s:8.5, m:9.5, l:11, xl:12.5}` px base and label CSS classes to match (mockup values). App-wide **UI text scale** (90%/100%/110%) is a separate user setting (root `font-size` on `html`).
12. **Scroll-wheel mode**: `zoom` (cursor-anchored, factor 1.18/step, min 30 bars visible) | `pan` (shift 8% of visible range per step). Chart setting, persisted.
13. **Time context**: every view LIVE by default; detail routes get a **RangePicker** (presets 1D/3D/1W/1M/3M + custom; max range from HELLO retention per domain, shown honestly). RANGE mode freezes live merge for that view and shows a RANGE chip with a "back to live" action.
14. **Sessions on chart**: 4-session model rendered client-side from HELLO (`SYDNEY 21:00–00:00 UTC, ASIA 00:00–07:00, LONDON 07:00–13:00, NEW_YORK 13:00–21:00`); killzone chip in the strip driven by `KILLZONE_*` events (name-agnostic — render whatever the server sends).
15. **Axis-R verdicts** (Flow delta module + summary chip), computed client-side per timeframe from the DELTA payload: skip if `window_fill_pct < 0.5` (render "—"); low-signal if `|delta| < floor[tf]` or `|returns_points| < 2.0` (render muted "·"); else `sign(delta) == sign(returns_points)` → `✓ REWARDED` else `✗ UNREW (BUY|SELL)` (side = delta's sign). Floors: `{5m:150, 10m:200, 15m:250, 30m:300, 1h:400, 4h:800, 8h:800}`. These constants live in ONE file `features/flow/axisR.ts`.
16. **Auth in-sprint**: port the login gate (passphrase → `login` action on a one-shot socket → HMAC session token → `booksmart-auth.<token>` subprotocol on the live socket; token in memory + sessionStorage; auth-failure routes to login, never storm-retries; `VITE_USE_MOCK=true` bypasses). Logout (drop token, close sockets, → login) in Settings.
17. **Settings sync INCLUDED**: server-persisted single-user settings blob (`booksmart_data.user_settings`, §4.6). On login: `get_settings` → hydrate; local changes → debounced (1s) `set_settings`. **Server wins on conflict at hydrate; last-writer wins after.** Mock mode: localStorage only.
18. **Settings page** (route `/{product}/settings` + top-bar popover for quick items): appearance (theme, accent, product tint, up/down palette, UI text scale), chart defaults, peek (show/position), session (logout, token TTL display), diagnostics (WS state, subscription list, last HELLO, app version).

Architecture:
19. **No HTTP/REST is introduced.** All new surface = WS request/reply actions + broadcast events on the existing authenticated socket. TanStack Query is NOT used (nothing to fetch over HTTP).
20. **Stack**: React 19 + TypeScript strict + Vite (latest 8.x) + zustand 5 (with `persist` middleware — zero hand-rolled `localStorage` calls) + react-router 7 + custom canvas chart engine (D22 — no charting library) + lucide-react + @msgpack/msgpack 3 + @tanstack/react-virtual (tape) + date-fns (range math only; timezone display via `Intl.DateTimeFormat` with explicit `timeZone` — no tz library) + react-markdown (briefs). Test: vitest + @testing-library/react + jsdom. Version pins (majors): `react@^19 vite@^8 zustand@^5 react-router@^7 @msgpack/msgpack@^3 @tanstack/react-virtual@^3 date-fns@^4 react-markdown@^10 @testing-library/react@^16 vitest@^3 eslint@^9`. Hygiene: eslint 9 flat + typescript-eslint + react-hooks + react-refresh + knip.
21. **Fonts self-hosted** (CSP/no CDN): `@fontsource-variable/jetbrains-mono` (all numerals/data/labels, `font-variant-numeric: tabular-nums`) + `@fontsource/inter` 400/500/600 (UI text). Imported in `main.tsx`.
22. **One charting paradigm (amended 2026-07-12: custom canvas everywhere; lightweight-charts is OUT)**: the price chart is a **typed port of the mockup's `<script>` renderer** (`docs/frontend-v2-mockup.html` — `view={off,cnt}` index-based viewport, single immediate-mode draw pass, DPR-aware, tokens re-read per draw, wheel zoom/pan per D12, crosshair + axis chips, level-label gutter with collision push), hardened with rAF-coalesced dirty-flag scheduling; ALL overlays are draw functions inside that single pass — a second synced overlay canvas is FORBIDDEN (the v1 hybrid bug class); dashboards use a small custom **micro-chart kit** (Sparkline/Gauge/DepthBar/Histogram/Ladder — plain canvas/SVG components, §3.4). Rationale: the mockup is the binding appearance authority and IS this renderer — appearance parity by construction; a library brings its own axis/crosshair/grid rendering to fight, plus a proven lifecycle-bug class. The v1 hand-rolled `CVDChart.tsx` paradigm is dead.
23. **ChartController** replaces the v1 ref-bag: ONE class owning the chart engine (viewport, scales, draw pass, overlay state) with a narrow API (§2.5); React talks to it through 2 thin hooks. Hot-path ticks NEVER pass through React state (perf gate: zero React re-renders on TRADE, tested).
24. **DataSource seam** (v1's best asset, kept): `DataSource` interface with `WebSocketDataSource` and `MockDataSource`; the entire app runs offline with realistic synthetic data incl. ALL new P1 events + history domains.
25. **Theming**: CSS custom-property tokens on `:root` + `[data-theme]`/`[data-accent]`/`[data-updown]` attributes; components use CSS classes consuming tokens (NEVER inline styles reading vars — v1 anti-pattern). Canvas renderers read tokens via `getComputedStyle` per render and re-render on attribute change. Full token block: §3.1 (validated palette — do not alter hex values).
26. **Number/price formatting** from HELLO (`price_decimals`, `tick_size`) via `products/format.ts` (`fmtPrice`, `fmtDelta` — `≥1000 → 1.24k` with one decimal, thousands separators below). No hardcoded tick sizes anywhere in `src/` (the v1 `GC_TICK_SIZE = 0.1` bug class).
27. **Payload discipline**: server `websockets.serve(..., max_size=2*1024*1024)` explicit; every new broadcast payload has a serializer unit test asserting encoded size < 256 KiB with realistic worst-case fixture; per-strike data only via paginated `get_history` (domain `options_strikes`, mandatory DTE bucket + strike band).
28. **Contract single-source**: `frontend/contract/ws_contract.json` lists every event type + history domain with required field names. Python tests AND vitest both load it and assert conformance (kills mock/live drift).
29. **Old client**: untouched until **P11 deletes `client/` entirely** (git history preserves it). Port list in §2.6 — port deliberately, never import across.
30. **Serving**: SPA built by `npm run build`, output bind-mounted read-only into the Caddy container (`file_server` + SPA fallback); WS at `/ws/gc` (ES/NQ routes present but commented until services exist). deploy.ps1 gains a "build SPA" step. App WS auth is the security boundary; static assets are public (login screen).
31. **Migration numbering**: the user_settings migration takes **the next free alembic head at implementation time** (verify with `alembic heads`; the symbol-agnostic sprint may land 0018 first — do not assume; the migration is a standalone single table, orderable anywhere).
32. **Coordination**: P1 touches `websocket/server.py` + `main.py` — the same files the symbol-agnostic WPs touch. Everything here is additive; whichever sprint merges second rebases and re-runs both suites. HELLO's product block is shaped to ProductSpec field names so WP1's landing turns `websocket/hello.py` into a one-function swap.

---

## §2 Target architecture

### 2.1 Directory tree (`frontend/`)

```
frontend/
  package.json  vite.config.ts  vitest.config.ts  eslint.config.js  tsconfig.json  knip.json
  index.html
  contract/ws_contract.json          # §4.8 — shared contract, consumed by vitest AND pytest
  src/
    main.tsx                         # fonts, providers, router mount
    app/
      App.tsx                        # AuthGate → Shell → <Outlet/>
      router.tsx                     # route table (D3)
      providers.tsx                  # DataSourceProvider, ProductProvider, ThemeProvider, ToastProvider
    shell/
      TopBar.tsx  ProductSwitcher.tsx  HedgingStrip.tsx  Clocks.tsx  StatusDot.tsx
      Rail.tsx  PeekDock.tsx  SettingsPopover.tsx
      SettingsPage.tsx               # /{product}/settings
      LoginScreen.tsx  AuthGate.tsx
    theme/
      tokens.css                     # §3.1 verbatim
      theme.ts                       # applies data-theme/-accent/-updown/-chtext, exposes useTheme()
    products/
      registry.ts                    # §2.4
      ProductContext.tsx             # active product + HELLO facts
      format.ts                      # fmtPrice/fmtDelta/fmtTs (D26)
    services/
      ws/  worker.ts  protocol.ts  codec.ts  backoff.ts  rpc.ts  ConnectionManager.ts
      datasource/  DataSource.ts  WebSocketDataSource.ts  MockDataSource.ts
      mock/  orchestrator.ts  fixtures/*.ts  history.ts
      auth/  login.ts  session.ts
      settingsSync.ts                # D17
    store/                           # zustand slices, ALL persistence via persist middleware
      theme.ts  ui.ts  chartSettings.ts  overlaySettings.ts  peek.ts  auth.ts  connection.ts  collapse.ts
    features/
      chart/
        ChartPage.tsx  ChartToolbar.tsx  OverlayPopover.tsx
        ChartController.ts           # §2.5
        useChartData.ts  useChartHistory.ts
        overlays/  keyLevels.ts  cob.ts  largeTrades.ts  stackPull.ts  gex.ts  sessions.ts  pins.ts   # draw-pass functions (D22)
        engine/  ChartEngine.ts  view.ts  axes.ts  scheduler.ts   # typed port of the mockup <script> renderer (D22)
        aggregate.ts                 # 1-min → TF buckets
      flow/  FlowPage.tsx  axisR.ts  modules/{Delta,Svi,Regime,Cob,SessionCvd}Module.tsx  detail/*.tsx
      orderflow/  TapePage.tsx  EventRow.tsx  filters.ts  StatTiles.tsx
      structure/  StructurePage.tsx  modules/{KeyLevels,VolumeProfile,LevelReactions,SessionRanges}Module.tsx  detail/*.tsx
      options/  OptionsPage.tsx  modules/{GexLadder,HedgingDetail,UoaFeed,ZeroDte,Health}Module.tsx  detail/*.tsx
      intel/  IntelPage.tsx  BriefsReader.tsx  SignalBoard.tsx  parseBrief.ts  signalSections.ts
    components/                      # §3.3/§3.4
      Chip.tsx Badge.tsx Seg.tsx Popover.tsx ModuleCard.tsx SummaryStrip.tsx DataTable.tsx
      RangePicker.tsx Toast.tsx EmptyState.tsx KitchenSink.tsx
      micro/ Sparkline.tsx Gauge.tsx DepthBar.tsx Histogram.tsx LadderBars.tsx
    lib/  num.ts  time.ts  colors.ts  useCanvasSize.ts
    types/  events.ts  history.ts  hello.ts  settings.ts
```

### 2.2 Data flow

```
WS (per product) ──worker (decode msgpack/json, off-main-thread)──▶ ConnectionManager
  ├─ broadcast events ─▶ domain stores (zustand, latest-state) ─▶ module components (subscribe selectors)
  ├─ TRADE / PRICE_TICK / DEPTH hot path ─▶ ChartController.applyTick()   # refs, NO React state
  └─ REPLY {reqId} ─▶ rpc.ts pending-promise resolution
ConnectionManager: one full connection for the active product
  + topic-limited connections: watchlist (PRICE_TICK per enabled product), peek (PRICE_TICK, DELTA, SVI for the sibling)
```

Reconnect: exponential backoff + jitter (port `backoff.ts`); on auth-failure → login (no retry storm); on reconnect the server replays latest-state + ring buffers (existing behavior) and the client re-issues its `subscribe` set and re-hydrates history-dependent views via their normal queries.

### 2.3 Time context

`useTimeContext(domain)` per detail view: `{mode:'LIVE'} | {mode:'RANGE', start, end}`. LIVE = store subscription; RANGE = `get_history` pages (cursor loop, ≤5 pages guard) rendered statically. Module bodies (dashboard grid) are ALWAYS live; only detail routes offer RANGE.

### 2.4 Product registry (`products/registry.ts`)

```ts
export const PRODUCTS = [
  { id:'gc', label:'GC · GOLD',   wsPath:'/ws/gc', enabled:true,  peer:null },
  { id:'es', label:'ES · S&P',    wsPath:'/ws/es', enabled:false, peer:'nq' },
  { id:'nq', label:'NQ · NASDAQ', wsPath:'/ws/nq', enabled:false, peer:'es' },
] as const;
```
Dev: `VITE_WS_URL` (default `ws://localhost:8765`) overrides the URL for the active product (server ignores paths). Prod: `wss://{location.host}{wsPath}`. Disabled products: dimmed switcher tile, "OFFLINE", not routable. HELLO enriches the active product (tick size, decimals, contract, sessions, retention) via ProductContext; **UI renders "—" until HELLO arrives, never guesses formatting.**

### 2.5 ChartController (kills the v1 ref-bag)

```ts
class ChartController {
  constructor(el: HTMLElement, opts: {theme: ThemeTokens, product: ProductFacts})
  setChartType(t: 'candles'|'line'): void          // draw-mode flag; one draw pass renders either
  setTimeframe(tf: TF): void                        // re-aggregates from the 1-min buffer
  seedHistory(bars: Bar[]): void                    // prepend + view.off shift (scroll preserved by construction), dedup on boundary
  applyTick(t: Trade): void                         // hot path — mutate/append last bar, schedule ONE rAF draw
  setOverlay(kind: OverlayKind, data: unknown): void// latest-state per overlay
  setOverlayEnabled(kind: OverlayKind, on: boolean, settings: OverlaySettings): void
  setCursorMode(m: 'cross'|'pointer'): void
  setWheelMode(m: 'zoom'|'pan'): void
  setTextScale(s: 'xs'|'s'|'m'|'l'|'xl'): void
  applyTheme(t: ThemeTokens): void                  // re-reads tokens, schedules redraw — never rebuilds
  onVisibleRangeChange(cb): Unsubscribe             // drives relative marker sizing + scroll-back paging
  destroy(): void                                   // unhook listeners/observers, cancel scheduled rAF
}
```
React integration: `useChartController(ref)` creates/destroys; `useChartData(controller)` wires store/WS → controller calls. StrictMode-safe (idempotent create/destroy — v1 double-subscribe lesson). Internal state (buffers, view, scales, overlay data) lives in the class, not React. Engine internals per D22: the ported mockup renderer lives in `features/chart/engine/`; the controller owns it and overlays register draw functions into its single pass.

### 2.6 Port list (adapt, don't copy blindly; `client/` origins deleted in P11)

| source | v2 destination | Adaptation |
|---|---|---|
| `services/data-source/ws.worker.ts`, `wsWorkerProtocol.ts` | `services/ws/worker.ts`, `protocol.ts` | topic `subscribe` action; HELLO passthrough |
| backoff util | `services/ws/backoff.ts` | verbatim |
| `services/data-source/login.ts` | `services/auth/login.ts` | verbatim behavior |
| `services/data-source/DataSource.ts` seam | `services/datasource/` | extend interface: `request()`, `subscribeTopics()` |
| mockup `<script>` chart renderer (`docs/frontend-v2-mockup.html` — `draw()`, `state.view`, wheel/crosshair/axes/gutter) | `features/chart/engine/` | typed port (D22): ChartEngine class + overlay draw functions; ADD rAF-coalesced dirty-flag scheduling; marker size modes (D10) |
| `services/mocks/*` generators | `services/mock/fixtures/` | regenerate shapes from `ws_contract.json`; add new events + history |
| `types/events.ts` | `types/events.ts` | regenerated against §4; VPIN/LIQUIDITY_DYNAMICS types do NOT return |

---

## §3 Design system (visual contract)

### 3.1 Tokens (`theme/tokens.css`) — transcribe verbatim; palette is validator-passed (OKLCH band + CVD + contrast). Do not alter hex values.

```css
:root{
  --gold-d:#B9892F; --gold-l:#9C7118;  --ice-d:#4896DB; --ice-l:#1E6FBF;
  --violet-d:#8F71E3; --violet-l:#6742C8;  --slate-d:#7E8C9E; --slate-l:#4F5D6E;
  --bull-d:#35A26C; --bull-l:#1F8A5B;  --bear-d:#E5484D; --bear-l:#C93438;
  --accent-d:var(--gold-d); --accent-l:var(--gold-l);
  /* dark (design default) */
  --bg0:#0A0B0D; --bg1:#101216; --bg2:#14171C; --bg3:#1A1E24;
  --line:#22262D; --line-soft:#1A1D23;
  --ink:#E8EAED; --ink-mid:#9BA3AD; --ink-low:#5C6570;
  --accent:var(--accent-d); --bull:var(--bull-d); --bear:var(--bear-d);
  --warn:#C9822E; --chip-bg:#171A20; --shadow:none;
}
:root[data-updown="cb"]{ --bull-d:#3D8FD9; --bull-l:#1E6FBF; --bear-d:#CC7A1C; --bear-l:#C56A1A; }
/* light theme block (media query + [data-theme="light"], identical values): */
/*  --bg0:#F4F4F1 --bg1:#FCFCFB --bg2:#FFFFFF --bg3:#F1F1ED --line:#DDDCD5 --line-soft:#E8E7E1
    --ink:#1B1E22 --ink-mid:#565D66 --ink-low:#989EA6 --accent:var(--accent-l)
    --bull:var(--bull-l) --bear:var(--bear-l) --warn:#A66517 --chip-bg:#EDEDE8
    --shadow:0 1px 3px rgba(20,22,26,.08) */
:root[data-accent="ice"]{--accent-d:var(--ice-d);--accent-l:var(--ice-l)}
:root[data-accent="violet"]{--accent-d:var(--violet-d);--accent-l:var(--violet-l)}
:root[data-accent="slate"]{--accent-d:var(--slate-d);--accent-l:var(--slate-l)}
```
Theme attribute pattern: tokens on `:root` (dark default) + `@media (prefers-color-scheme: light)` + explicit `[data-theme="light"]`/`[data-theme="dark"]` overrides (must win in both directions). Accents/up-down resolve through the `-d`/`-l` indirection inside each theme block. **Product tint** (setting, default off): accent attribute follows active product (gc→gold, es→ice, nq→violet).

### 3.2 Typography & density

- Fonts: JetBrains Mono Variable (ALL numerals, tables, labels, chips; `tabular-nums`) + Inter (headings, prose). UI base 12px; data tables 11px; chip 10.5px; section-strip title 10px/`.18em` tracking; uppercase micro-labels 8.5–9px/`.12–.16em`.
- Structure: hairline separators (`--line-soft`), radius ≤ 5px, shadows only in light theme, color reserved for semantics (bull/bear/warn/accent). Match the mockup's spacing rhythm (topbar 46px, rail 56px, grid gap 10px, module padding 10–12px).
- Rail active state: exactly D7. Focus-visible: `1.5px solid var(--accent)` outline, 2px offset — everywhere.

### 3.3 Core components (kitchen-sink route `/dev/kitchen-sink` renders every variant)

`Chip` (k/v live chip, click-to-scroll) · `Badge` (bull/bear/neut, semantic bg at 12% mix) · `Seg` (segmented control, aria-pressed) · `Popover` (anchored, outside-click, focus-trapped) · `ModuleCard` (header: title/badge/collapse/expand — collapse persists via `collapse` slice keyed `{product}.{section}.{module}`; expand navigates to detail route) · `SummaryStrip` (sticky, backdrop-blur, LIVE pulse dot honoring `prefers-reduced-motion`) · `DataTable` (right-aligned numeric columns, first column left, hover row) · `RangePicker` (D13) · `Toast` · `EmptyState` (icon + planned-modules chips — used for disabled products/awaiting-data) · `KitchenSink`.

### 3.4 Micro-chart kit (`components/micro/`) — plain canvas, DPR-aware (`useCanvasSize`), tokens via getComputedStyle, re-render on theme change

`Sparkline` (1.5px line + endpoint dot + area gradient fade) · `Gauge` (5px track + fill, label row) · `DepthBar` (two-tone flex with 2px surface gap) · `Histogram` (VP: horizontal volume bars + POC/VA markers) · `LadderBars` (GEX: signed horizontal bars around zero axis, wall + zero-γ annotations). All marks: thin, recessive grids, text in ink tokens never series colors.

### 3.5 Icons

lucide-react, stroke 1.6, size 15px (rail 18px): chart=`candlestick-chart`(or the mockup's hand path), flow=`activity`, orderflow=`zap`, structure=`layers`, options=`pie-chart`, intel=`sparkles`, settings=`settings-2`, theme=`sun`/`moon`, expand=`maximize-2`, collapse=`minus`/`plus`, overlay=`sliders-horizontal`, crosshair=`crosshair`, pointer=`mouse-pointer-2`, peek move=`chevrons-up-down`, close=`x`.

---

## §4 Backend data plane — WS contract additions (P1). All additive; existing messages unchanged.

### 4.1 HELLO (new; sent right after a successful authenticated handshake, before replay; also via `{action:"get_hello"}`)

```json
{"eventType":"HELLO","data":{
  "product":{"product_id":"GC","root_symbol":"GC","exchange":"COMEX","name":"COMEX Gold Futures",
    "tick_size":0.1,"tick_value":10.0,"price_decimals":1,"contract":"GCQ6",
    "sessions":[{"name":"SYDNEY","start_utc":"21:00","end_utc":"00:00"},
                {"name":"ASIA","start_utc":"00:00","end_utc":"07:00"},
                {"name":"LONDON","start_utc":"07:00","end_utc":"13:00"},
                {"name":"NEW_YORK","start_utc":"13:00","end_utc":"21:00"}]},
  "server":{"ws_contract":2,
    "retention_days":{"bars":null,"volume_profile":null,"delta":30,"svi":30,
      "events":365,"hedging":365,"uoa":365,"level_reactions":730,"signal_events":730,"options_strikes":90}}}}
```
Source: new `src/booksmart/websocket/hello.py` — ONE function `build_hello()` reading today's config/active-instrument (literal sessions table above as a module constant). This is the ProductSpec drop-in point (D32). `contract` = current front month from the active-instrument provider.

### 4.2 Topic subscriptions (new action)

`{"action":"subscribe","reqId":"…","topics":["TRADE","DELTA",…]}` → replaces the client's topic set; reply `{"ok":true,"data":{"topics":[…]}}`. Unknown topic name → `ok:false` listing valid names. **No subscribe ever received → all topics (back-compat).** `REPLY`, `HELLO`, `OPTIONS_STATUS`, `UOA_STATUS` bypass filtering. Enforcement: one `_topics_allow(client, event_type)` check at the single per-client enqueue point (both hot and control queues).

### 4.3 New broadcast events (serializers in `websocket/serializers.py`; field names below are the contract)

| eventType | Cadence / trigger | Payload fields (data) | Replay class |
|---|---|---|---|
| `LARGE_TRADE` | on alert — **VERIFIED already bus-published**: `main.py:1283/1284` subscribe `LargeTradeAlert` for Telegram + persistence; the WS server adds a third subscription + serializer, nothing else | `ts, instrument, price, volume, side, threshold, trade_id` | ring 100 |
| `LARGE_TRADE_FT` | on follow-through fire — **VERIFIED gap**: the drain loop (`main.py:~5522`, `drain_followthrough_alerts()`) hands FTs to Telegram directly and does NOT bus-publish; ADD `event_bus.publish_sync(ft)` inside that loop (additive; Telegram path untouched), then subscribe `LargeTradeFollowThroughAlert` in the WS server | `ts, instrument, side, stage("1m"/"5m"), volume_total, threshold, contributing_trades, originating_trade_id, window_start, window_end` | ring 100 |
| `VOLUME_PROFILE` | new 30s loop (market-hours gated) pulling `volume_profile.get_state()` | `ts, instrument, poc, poc_volume, poc_delta, vah, val, value_area_pct, session_high, session_low, hvns[{price,volume,delta}], prior_day{date,poc,vah,val}|null` | latest-only |
| `COB_SNAPSHOT` | new 10s loop calling `build_cob_snapshot` | `ts, instrument, mid, bins[{price,bid,ask}] (≤120), blocks[{price,size,side,age_s}], balance{bid_pct,near_bid_pct}, regime{state,confidence}` | latest-only |
| `LEVEL_REACTION` | on state transition — **VERIFIED**: `LevelReactionEvent` is `publish_sync`-ed at `indicators/liquidity/level_reaction.py:~1110` and `main.py:4070` already subscribes it (`on_level_reaction`, Telegram/persist); the WS server adds its own subscription + serializer | `ts, instrument, level_price, tier, kind, state, prev_state, outcome|null, naked(bool)` | ring 100 |
| `OPTIONS_LADDER` | on options engine cycle completion (same place `HEDGING_PRESSURE` is produced) | `ts, instrument, spot, basis, oi_coverage, gex_basis, buckets{all|0dte|1dte|weekly|monthly: {net_gex, gross_gex, call_wall{strike,gex}|null, put_wall{strike,gex}|null, zero_gamma|null, pc_ratio, ladder[{strike,gex}] (top 12/side by |gex|), hedging{score,direction,regime,regime_intensity,components{wall_gravity,zero_gamma,pc_trend}}}}` | latest-only |
| `REGIME_UPDATE` | new 5s loop (market-hours gated) snapshotting the delta tracker — **VERIFIED already computed**: `DeltaTracker._compute_state` tags each timeframe row with `price_regime`/`vol_regime`, prompt-only today; surfacing = adding a `REGIME_UPDATE` serializer in `websocket/serializers.py`; field names match the tracker rows exactly (no remapping) | `ts, instrument, timeframes{5m|10m|15m|30m|1h|4h|8h|12h|24h: {price_regime, vol_regime, returns_points, range_points}}` — either axis `null` = window unfilled/off-ladder | latest-only |

`OPTIONS_LADDER` construction — **VERIFIED, the engine already computes everything**: `_compute_buckets` (`options/engine.py:849–901`) builds the five OVERLAPPING views (`0dte/1dte/weekly/monthly/all`), each carrying its own `"hedging": _compute_hedging_pressure(...)` (`:896–898`), and the top-level result stores them at `hedging["buckets"]` (`:159–162`). Serialization rules: (1) **empty buckets are OMITTED by the engine** (absent key is the honest signal) — serialize absent as absent; the frontend renders "—" for missing buckets. (2) zero-gamma exists ONLY for `all` + `0dte` (`_ZERO_GAMMA_BUCKETS`, `:847`) — `zero_gamma: null` elsewhere is correct, not a bug. (3) serialize each bucket's hedging **component dict as an opaque pass-through object** — the data sprint revived `oi_shift_score`, so do NOT hardcode a wall_gravity/zero_gamma/pc_trend trio; the frontend renders component rows dynamically from whatever keys arrive. Legacy `HEDGING_PRESSURE` event unchanged (old client compatibility until P11).

**DELTA serializer extension (additive, same slice) — VERIFIED quirk:** the wire field `session_cvd` on DELTA actually carries the **killzone** CVD (`indicators/delta/tracker.py:358` sets `session_cvd=self._killzone_cvd`; the true session total lives in `_session_cvd`, `:173/:224`, and is never emitted). Do NOT change `session_cvd` (old client). ADD two explicit fields to `DeltaUpdate` (defaulted, additive) and the serializer: `killzone_cvd:int` (= today's `session_cvd` value) and `full_session_cvd:int` (from `_session_cvd`). The v2 frontend uses ONLY the two explicit fields.

### 4.4 Ranged history (new action, one generic dispatcher `websocket/history_api.py`)

Request: `{"action":"get_history","reqId":"…","domain":"…","instrument":"GC","start":<unix_s>,"end":<unix_s>,"limit":1000,"cursor":null,"params":{}}`
Reply data: `{"rows":[…],"next_cursor":"<ts>|<id>"|null,"truncated":bool}`. Rows ascending by ts; keyset pagination; default limit 1000, cap 5000 (`options_strikes` cap 2500, `params.dte` REQUIRED there, `params.band_pct` default 0.05). **History rows use the SAME field names as the live event serializers** (one render path client-side). Auth-gated; DB via `asyncio.to_thread`/async session per existing patterns.

**Paging reconciliation (2026-07-12):** for PAGED history the count-based `before`/`since` contract locked in `docs/frontend-spec/historical-backfill-plan.md` (D-H2; mirrored in data-contracts.md "History actions") is authoritative and **supersedes the keyset `cursor`/`next_cursor` sketch above** — a paged request returns the `limit` newest rows strictly before `before` (default now), ascending by ts; the client pages older with `before = oldest raw wire epoch` (never chart-buffer-shifted times); `since` is an optional lower bound for the chart's windowed overlay fan-out; pages never split a same-timestamp row group; an empty page means end-of-history.

| domain | table | notes |
|---|---|---|
| `delta` | `delta_metrics` | `params.timeframes` optional filter |
| `session_cvd` | `session_cvd` | |
| `daily_bars` | `daily_bars` | feeds the 1D chart timeframe (verify model name in `core/models.py` at impl — table exists, unlimited retention) |
| `svi` / `svi_alerts` | `svi_metrics` / `svi_alerts` | |
| `absorption` / `sweeps` | `absorption_events` / `sweep_events` | |
| `flow_absorption` | `booksmart_data.flow_absorption_events` | |
| `large_trades` / `large_trade_fts` | `large_trade_alerts` / `large_trade_followthroughs` | replaces recent-only gap |
| `liquidity_levels` / `liquidity_markers` / `liquidity_regimes` | `liquidity_key_levels` / `liquidity_dynamics` / `liquidity_regimes` | |
| `level_reactions` | `booksmart_data.level_reactions` | |
| `volume_profile` | `volume_profile_snapshots` | date-keyed; start/end interpreted as dates |
| `hedging` | `hedging_pressure` | |
| `options_snapshots` | `booksmart_data.options_snapshots` | |
| `options_strikes` | `booksmart_data.options_strike_data` | dte + band mandatory |
| `uoa` | `uoa_events` | |
| `signal_events` | `booksmart_data.signal_events` | |
| `market_briefs` | `booksmart_data.market_briefs` | summaries `{id, created_at, brief_type, killzone}` (no title column — content via existing `get_brief`) |
| `coverage` | `data_coverage` | feeds honest RangePicker bounds |

Existing actions unchanged: `get_bars` (chart paging), `get_large_trades` (deprecated in favor of domain, kept), `list_briefs/get_brief`, `list_signal_sessions/list_signals/get_signal`, `generate_brief`.

### 4.5 Frame-size bound

`websockets.serve(..., max_size=2*1024*1024)` explicitly. Serializer size tests (D27) for `OPTIONS_LADDER`, `COB_SNAPSHOT`, `VOLUME_PROFILE`, and a full-cap `get_history` reply page.

### 4.6 user_settings (migration, next free head — D31)

`booksmart_data.user_settings(key TEXT PRIMARY KEY, value JSONB NOT NULL, updated_at TIMESTAMPTZ NOT NULL DEFAULT now())`.
Actions (auth-gated): `get_settings {keys?:[str]}` → `{entries:{k:v}}`; `set_settings {entries:{k:v}}` upsert, per-value size cap 64 KiB, reply ok. Client blob key: `"ui.v1"`.

### 4.7 Python tests (P1 gate)

`tests/websocket/`: `test_hello.py` (shape, sent-after-auth, get_hello), `test_subscriptions.py` (default-all, replace-set, control-types bypass, unknown-topic error), `test_new_events.py` (each serializer: fields per contract + size caps), `test_history_api.py` (per-domain happy path against seeded aiosqlite/pg-test fixtures, pagination, caps, bad-domain error, auth-gate), `test_settings_actions.py`, plus `test_frontend_contract.py` loading `frontend/contract/ws_contract.json` and asserting every listed event/domain's serializer emits the required fields. The existing 63-test WS suite must not regress vs the pre-P1 captured baseline (the wider pytest suite is NOT green — pre-existing src↔tests drift; gates per §0.2).

### 4.8 `frontend/contract/ws_contract.json` (checked in, P1-authored)

```json
{ "ws_contract": 2,
  "events":  { "HELLO": ["product","server"], "LARGE_TRADE": ["ts","instrument","price","volume","side","threshold","trade_id"], "...": ["…all §4.3 fields…"] },
  "history": { "delta": ["ts","instrument","timeframe","delta","buy_volume","sell_volume","imbalance","delta_rate","returns_points","returns_pct","window_fill_pct"], "...": ["…"] } }
```
The implementer fills EVERY event (existing ~20 + new 7) and every domain from the actual serializers at P1 time; vitest (P2+) validates all mock fixtures against it.

### 4.9 Historical initial-load & scrollback

**Authoritative spec: `docs/frontend-spec/historical-backfill-plan.md`** — for the initial-load window, scroll-back pagination of bars + overlays + panels, and the return-to-live control. **Where this sprint plan and that document differ on history semantics, that document wins.** Its per-domain actions map onto §4.4's generic `get_history` domains — the transport surface (one dispatcher) stays per §4.4; the history SEMANTICS come from the backfill plan. The v2-native shape:
- **Initial load (backfill D-H4):** the chart opens AT the live edge with a ~24h historical window already loaded behind it (`HISTORY_INITIAL_HOURS = 24`) — never empty, never fully zoomed out; panels with persisted history hydrate their window on first open (backfill Phase D). Hydrates are pull-only request/reply gated on connected status (D-H1 — never a push-on-connect burst), land as ONE bulk store merge per domain (D-H5 — never re-published through the live subscribe path), and dedup by stable identity against live + warm-start replay (D-H9).
- **Scroll-back (backfill D-H2/D-H6):** count-based `before`/`since` paging per the §4.4 reconciliation note; cursors from raw wire epochs; overlay fan-out passes `since =` the bar page's oldest epoch so overlays cover exactly the bar span; prepends preserve the time-based visible range; fetch ceiling `HISTORY_MAX_LOOKBACK_HOURS = 168` with per-domain retention as the honest floor; empty page = end-of-history, detector disarms at that boundary.
- **Return-to-live (backfill Phase C3):** floating "⟲ LIVE" chip shown only while the visible right edge is off the newest bar — click snaps back to the live edge; top-left boundary pill reads "loading older data…" while a page is in flight, then "start of history" at the oldest boundary. Mockup: `#jumplive` / `#histpill`.
- **Instrument keying is server-side per family (backfill D-H3):** futures-tape domains resolve the front month from `root` per requested window; `hedging` keys on the options-analytics `symbol`; `uoa` filters on `underlying` (its `symbol` column is the individual option contract).
- **Explicit history EXCLUSIONS (backfill §6, part of the contract):** regime (live-only — RM-1 persistence is optional/operator-only), depth/COB heatmap, econ calendar, and the CVD panel claim NO history.

---

## §5 Phases

Order: P0 → P1 → P2 → P3 → P4a → P4b → P5 → P6 → P7 → P8 → P9 → P10 → P11. One commit per phase minimum (P1/P4 may be 2–3 slice commits). Every phase ends: gates green → main-agent review → deterministic path-scoped commit.

---

**P0 — Scaffold + design system + kitchen sink `[M]`**
Create `frontend/` (Vite react-ts template, latest Vite 8.x), strict tsconfig, eslint 9 flat config (typescript-eslint strict + react-hooks + react-refresh), knip, vitest + RTL + jsdom (separate `vitest.config.ts` — v1 lesson: Vite/Vitest type conflict), deps per D20/D21. `theme/tokens.css` verbatim §3.1 + light block; `theme.ts` (attributes, `prefers-color-scheme` sync, MutationObserver for host toggles); fonts in `main.tsx`. Router skeleton (D3) with placeholder pages + `Rail` + empty `TopBar`. ALL §3.3 components + §3.4 micro-kit, each with RTL tests; `/dev/kitchen-sink` rendering every variant in both themes (route registered ONLY when `import.meta.env.DEV` — excluded from the prod bundle). Copy the mockup snapshot to `docs/frontend-v2-mockup.html`.
*Gate:* lint + test + build + knip clean; kitchen-sink browser-checked (headless) zero console errors, visually compared to the mockup.
*Commit:* `Frontend v2 P0: scaffold, design tokens, core components, kitchen sink`

**P1 — Backend data plane `[L — 3 slices]`**
1a: `hello.py` + HELLO emission + `get_hello` + `subscribe` + `max_size` (§4.1/4.2/4.5). 1b: new events + loops + wiring (§4.3): bus-publish large-trade alerts/FTs at the existing tracker call sites in `main.py`, `volume_profile_ws_loop` (30s), `cob_ws_loop` (10s), `regime_ws_loop` (5s — REGIME_UPDATE snapshot off the delta tracker's regime axes + the new serializer in `serializers.py`), LEVEL_REACTION serializer on the existing bus event, OPTIONS_LADDER construction at the engine-cycle handler; register replay classes per table §4.3. 1c: `history_api.py` + domain registry + `user_settings` migration + settings actions + `ws_contract.json` + all §4.7 tests.
*Rules:* pure addition — existing serializers/messages byte-identical (old client keeps working until P11); every new loop is market-hours gated like its Telegram siblings; no NATS access from the WS layer (EventBus only).
*Gate:* backend suite — **no NEW pytest failures vs the captured baseline** (baseline captured immediately before P1; baseline NOT green: ~140 pre-existing failures + 8 collection errors from src↔tests drift; run `PYTHONPATH=src python -m pytest --continue-on-collection-errors`) + ruff clean; size tests pass; `graphify update .`
*Commit(s):* `Frontend v2 P1a/b/c: …`

**P2 — WS client, auth, mock `[L]`**
Port per §2.6: worker/protocol/codec/backoff, `rpc.ts` (reqId promises, 15s timeout, typed errors), `ConnectionManager` (active + watchlist + peek connections; subscription sets; status store), `auth/` (login one-shot socket, session storage, subprotocol array built fresh per connect — never mutate a shared array (v1 bug)), `AuthGate` + `LoginScreen` (rate-limit error rendering, mock bypass). `MockDataSource` + orchestrator + fixture generators for EVERY event type and history domain in `ws_contract.json` (seeded PRNG, GC-realistic values; ES/NQ variants); mock latency 30–80ms. `settingsSync.ts` (D17). vitest: reconnect/backoff, auth-failure routing, rpc timeout, subscription re-issue on reconnect, contract validation of all fixtures.
*Gate:* lint/test/build; `VITE_USE_MOCK=true` boots to shell (headless check).
*Commit:* `Frontend v2 P2: connection layer, auth gate, mock data source`

**P3 — Shell `[M]`**
TopBar (ProductSwitcher w/ live quotes + OFFLINE tiles; HedgingStrip w/ DTE dropdown consuming OPTIONS_LADDER buckets — score bar centered at 0, direction badge, regime + Γ, walls, zero-γ; a DTE with no bucket in the latest payload renders "—" and the strip always shows the snapshot's asof age; StatusDot; NY/CAT clocks via Intl) · Rail (6 sections, INTEL label, active state D7) · PeekDock (D5: full spec incl. session CVD value, hide ×, position toggle, settings sync) · SettingsPopover (theme/accent/tint/up-down/peek) · SettingsPage (D18) · text scales (D11 UI + chart attribute) · Toast.
*Gate:* lint/test/build; headless browser vs mockup for topbar/rail/settings/peek in both themes + 4 accents; zero console errors.
*Commit:* `Frontend v2 P3: shell — top bar, rail, peek dock, settings`
*Milestone:* **30% model council** (Fable xhigh + GPT-5.6-sol xhigh, §0.2) — reviews P0–P3.

**P4a — Chart core: custom engine `[XL — 3 slices, perf-gated]`**
4a-1 engine port (`features/chart/engine/`, D22): typed port of the mockup `<script>` renderer — `view={off,cnt}` index-based viewport, single immediate-mode draw pass (DPR-aware; tokens via getComputedStyle per draw; session shading bands; recessive grid + right price gutter; NY-time axis via Intl; candles/line + gradient fill; crosshair w/ dashed lines + axis time/price chips; level-label gutter w/ collision push; last-price chip), rAF-coalesced dirty-flag scheduling ADDED (the mockup redraws synchronously per event — production coalesces to ≤1 draw per frame), wheel zoom/pan (D12), ResizeObserver + theme-attribute redraw, StrictMode-idempotent create/destroy. 4a-2 `ChartController` (§2.5) + data plumbing: `aggregate.ts` (1-min → 5M/15M/1H/4H buckets, boundary dedup; 1D = `get_history daily_bars` pages + a developing last candle aggregated from today's 1-min buffer), `useChartHistory` (initial load: the chart opens AT the live edge with a ~24h historical window already behind it — never empty, never fully zoomed out — per §4.9; scroll-back paging per the §4.9 backfill contract: count-based `before` pages when the visible range nears buffer start, ≤5000/page, cursors from raw wire epochs, prepend preserves the visible range — `view.off` shift, trivial under the index-based viewport, empty page = start of history), live tick apply w/ monotonic dedup + BBO-gate concepts ported from v1 `usePriceFeed` (read it line-by-line first), session shading from HELLO. 4a-3 toolbar (TF, type, cursor modes incl. both crosshair lines + axis time/price chips, wheel modes D12), OHLC readout, return-to-live + boundary affordances (floating "⟲ LIVE" chip shown only while the visible right edge is off the newest bar — click snaps back to the live edge; top-left boundary pill "loading older data…" while a page is in flight → "start of history" at the oldest boundary; mockup `#jumplive`/`#histpill`).
*Perf gate (hard):* render-count probe test — 500 mock TRADEs cause ZERO React re-renders of ChartPage subtree AND schedule ≤1 engine draw per rAF frame (controller + scheduler spies).
*Gate:* lint/test/build + perf test; golden-frame — headless screenshots of the engine vs the mockup chart page, both themes.
*Commit(s):* `Frontend v2 P4a-1/2/3: custom chart engine, controller + history paging, toolbar`

**P4b — Chart overlays + overlay settings `[L]`**
Overlay draw functions (registered into the engine's single draw pass — D22; a second synced canvas is FORBIDDEN) for: key levels (line + right-edge label chip `{price} · {desc}` — desc from level `sources`/`level_type`/`naked`/`block_flag`; collision push ≥16px w/ top clamp), COB blocks (dedup vs key levels within ε ticks, D9), large trades (size modes D10, side colors, ≥150 size annotation, 2px surface ring), stack/pull triangles (D9; default lookback 30 min, max 50 marks, both gear-configurable), GEX walls + zero-γ (dashed accent / dash-dot ink; DTE scope), event+signal pins (types per gear; glyph map LOCKED: absorption = square, sweep = diamond, level reaction = flag-triangle, signal = circle in signal-direction color; signal pins activate in P9). Relative marker sizing recomputes on visible-range change AND on data update, rAF-throttled (wired to `ChartController.onVisibleRangeChange`). OverlayPopover: master toggles + per-overlay gear popovers (each gear's controls enumerated in D9–D12) + CHART TEXT seg (XS–XL) + SCROLL WHEEL seg; all persisted per product (`overlaySettings` slice).
*Gate:* lint/test/build; headless: toggle every overlay on/off, switch themes + accents + text sizes, zoom/pan both wheel modes — zero errors; screenshot compare against mockup chart page.
*Commit:* `Frontend v2 P4b: overlay suite + per-overlay settings`

**P5 — Flow `[M]`**
SummaryStrip chips (Δ chip = the **30m** timeframe's delta + its axis-R verdict; SVI regime; regime headline = the shortest non-null rung's `tf · price · vol` from REGIME_UPDATE, e.g. `5m · DRIFT_UP · ELEVATED`; book balance) · DeltaModule (7-TF table w/ axis-R verdicts per D15) · SviModule (regime badge, 3 pressure gauges, kv stats, bucket fill; regime render map LOCKED: `TRENDING_LONG/SHORT`→"TRENDING↑/↓" bull/bear badge, `DRIFT_LONG/SHORT`→"DRIFT↑/↓" bull/bear, `ABSORBING`→warn, `CHOPPY`/`NEUTRAL`→neutral, `WARMING_UP`→muted) · RegimeModule (fed by REGIME_UPDATE; two orthogonal per-TF axes — Price signed `TRENDING_UP/DRIFT_UP/BALANCED/DRIFT_DOWN/TRENDING_DOWN`, Vol unsigned `QUIET/ELEVATED/EXPANDED`; 9 fixed rungs 5m→24h; `null` renders the `·` placeholder, never coerced to 0 or BALANCED/QUIET; header summary = shortest non-null rung; changed-cell one-shot highlight fade; default expanded, collapse persists) · CobModule (DepthBar, marker rows w/ at-key-level tags, near-BBO gauge) · SessionCvdModule (Sparkline of `full_session_cvd`; killzone stat from `killzone_cvd` — §4.3 extension fields, never the legacy `session_cvd`). Detail routes for delta (`/flow/delta`: CVD curve + per-TF history from `get_history delta` + RangePicker) and svi (`svi` + `svi_alerts`). History per §4.9: Delta/Svi surfaces hydrate their window on first open (backfill Phase D); RegimeModule and the session-CVD surface are live-only (explicit exclusions, backfill §6).
*Gate:* lint/test/build; mock-mode headless: strip chips update live, collapse persists across reload, detail range queries render.
*Commit:* `Frontend v2 P5: flow dashboard + delta/svi detail`

**P6 — Orderflow `[M]`**
TapePage: virtualized event tape (@tanstack/react-virtual; merged stream of ABSORPTION, SWEEP, LARGE_TRADE(+FT), LIQUIDITY_MARKER, LEVEL_REACTION; newest-top; type/severity/side filters in ONE row; sticky). Each row: ts, type badge, price, size, key fields, **Locate** → navigates `/chart?t=<ts>` (ChartPage reads the param, scrolls to that ts and flashes a marker; if ts is older than the loaded buffer it pages history backward — max 5 `get_bars` pages, then toast "outside loaded range"). Stat tiles: absorption HELD/BROKEN rate, follow-through fire rate, events-per-session — computed from `get_history` over the visible range (default: today). RangePicker for the whole page (history mode replaces the live tape). History per §4.9: the tape hydrates its historical window on first open (backfill Phase D — absorption, sweeps, large trades(+FT), liquidity markers, level reactions; merged by event time, deduped by stable identity against live + warm-start replay).
*Gate:* standard + virtualization perf sanity (5k mock rows scroll smoothly, no console warnings).
*Commit:* `Frontend v2 P6: orderflow tape + stats`
*Milestone:* **60% model council** (Fable xhigh + GPT-5.6-sol xhigh, §0.2) — reviews the increment P4a–P6.

**P7 — Structure `[M]`**
KeyLevelsModule (DataTable: price, role, level_type, sources, score, persistence, block flag, resting size, ages, naked, distance — sortable; row hover → highlight… no chart coupling in v1, just a Locate link like P6) · VolumeProfileModule (Histogram: bins + POC/VAH/VAL + prior-day markers, from VOLUME_PROFILE event; detail = `get_history volume_profile` day browser) · LevelReactionsModule (live state-machine list per tracked level + outcome badges; detail = ranged S1–S6 outcome stats by tier from `level_reactions`) · SessionRangesModule (session hi/lo/range table from bars, client-computed). History per §4.9: KeyLevels/LevelReactions hydrate their windows on first open (backfill Phase D); VolumeProfile seeds from the persisted snapshot (full-snapshot read incl. per-bin buckets — backfill A4).
*Gate:* standard.
*Commit:* `Frontend v2 P7: structure dashboard`

**P8 — Options `[M]`**
GexLadderModule (LadderBars per DTE tab from OPTIONS_LADDER buckets; walls + zero-γ annotated; basis + gex_basis + oi_coverage displayed) · HedgingDetailModule (score history sparkline via `get_history hedging`; component gauges rendered **dynamically from the payload's components object** — one gauge per key, label prettified from the key name; do NOT hardcode a component list, the engine's mix includes the revived `oi_shift_score`; regime + intensity) · UoaFeedModule (live UOA + ranged `uoa`; severity/dte/moneyness chips) · ZeroDteModule (0dte bucket focus: ladder + hedging + volume-preferred note) · HealthModule (snapshot age, feed status, spot source). **Degradation contract:** anything absent in payload renders "—" or an explanatory EmptyState (CBOE snapshot-grade for ES/NQ later: show `asof` age + basis prominently; never fabricate). History per §4.9: HedgingDetail + UoaFeed hydrate their windows on first open (backfill Phase D; hedging keyed on the options-analytics `symbol`, UOA on `underlying` — backfill D-H3).
*Gate:* standard.
*Commit:* `Frontend v2 P8: options dashboard`

**P9 — Intel `[M]`**
BriefsReader (list via `list_briefs`/`market_briefs` + live MARKET_BRIEF; `parseBrief.ts` tolerant 5-section split (PRIMARY HYPOTHESIS / ALTERNATIVE HYPOTHESES / KEY EVIDENCE / KEY LEVELS & TRIGGERS / ACTION WINDOW) falling back to raw markdown — NEVER throws) · SignalBoard (sessions → signals via existing actions; live SIGNAL_CREATED/UPDATED reducer: STOP_HIT→INVALIDATED, TARGET_HIT→HIT; lifecycle timeline per signal from `signal_events`; entry/targets/stop/conviction/dimensions rendering) · signal pins overlay wiring (P4b's pins consume the signal store).
*Gate:* standard + headless: briefs render, signal lifecycle updates live in mock.
*Commit:* `Frontend v2 P9: intel — briefs + signal board`

**P10 — Serving + deploy + security `[M]`**
`deploy/Caddyfile`: `root * /srv/booksmart-ui` + `file_server` + SPA fallback (`try_files {path} /index.html`) + `handle /ws/gc* { reverse_proxy booksmart:8765 }` (+ commented es/nq blocks); compose: mount `./frontend/dist:/srv/booksmart-ui:ro` into the caddy service (both compose files that define caddy). `deploy.ps1`: SPA build step (`npm ci; npm run build` in frontend/, PS 5.1-safe — no `&&`), gated before container restart. `.env.example`: `VITE_WS_URL`, `VITE_USE_MOCK` documented. `.gitignore`: `!docs/frontend-v2-sprint-plan.md` whitelist. Run `/security-review` over the branch; findings triaged (fix or explicitly accept) before P11.
*Gate:* `docker compose config` valid; built dist served locally via caddy container smoke (login screen loads over the proxy; WS connects through `/ws/gc` path).
*Commit:* `Frontend v2 P10: SPA serving via Caddy + deploy pipeline`

**P11 — Old client deletion + final sweep `[S]`** — terminal phase; the sprint ends on a clean, zero-residual delete of `client/`.
Delete the ENTIRE `client/` directory; purge EVERY `client/` reference repo-wide across operational/code files — README, `deploy/Caddyfile`, `docker-compose*`, `scripts/`, compose mounts, `.gitignore`, any `src/`/config (broaden beyond the earlier partial glob); README frontend section rewritten (dev: `npm run dev` + mock mode; prod: deploy.ps1). knip + full FE gate + full BE gate + headless full-app pass (all 6 sections, both themes, zero console errors). Then the **100% model council** (§0.2) over the whole branch diff; fixes applied; ALL gates re-run.
*Gate:* everything green; **residual-`client/` gate (HARD) — a repo-wide search for `client/` references returns EMPTY**, and the phase does not pass until it does. Scope EXCLUDES: this plan's own §2.6 port-list / §0 / §0.4 descriptive and `git show …:client/…` git-history references, `.git/`, and `node_modules/` (those historical/description references stay intact). Final council verdicts recorded in the run report `docs/frontend-v2-run-report.md`.
*Commit:* `Frontend v2 P11: retire legacy client, final sweep`
*Milestone:* **100% model council** (Fable max + GPT-5.6-sol xhigh, §0.2) — reviews the increment P7–P11 AND the whole-branch final pass; replaces the former GPT-5.5 + Opus 4.8-max verify.

---

## §6 Acceptance (§A — run after P11, before merge)

1. Mock-mode e2e (headless Chromium): login bypass, all 6 sections render live-updating data, chart overlays all toggle, product switch GC→ES(offline tile)→GC, peek on mock-NQ, settings persist across reload, ZERO console/pageerrors.
2. Live-GC smoke (requires running stack; may defer to deploy window like booksmart-data A.7): real login, HELLO received, chart streams ticks + history scroll-back, Flow/Orderflow populate, subscriptions verified (chart-only view receives no UOA frames — assert via diagnostics panel).
3. Contract parity: `test_frontend_contract.py` (BE) + fixture-validation suite (FE) both green against the same `ws_contract.json` (BE measured as **no NEW failures vs the pre-P1 captured baseline** — the wider suite is NOT green: ~140 pre-existing failures + 8 collection errors; run with `--continue-on-collection-errors`).
4. Perf: P4a render-count gate re-run; tape 5k-row scroll sanity.
5. Payload: size tests green; live OPTIONS_LADDER frame logged < 256 KiB.
6. Security: `/security-review` findings closed or accepted; WS still 401s without token; Origin allowlist intact; no token in localStorage (sessionStorage/memory only).
7. Old-client eradication: `client/` directory fully removed; zero residual `client/` references repo-wide (P11 grep gate green — scope excludes this plan's descriptive/git-history refs, `.git/`, `node_modules/`); `rg "VPIN|LIQUIDITY_DYNAMICS" frontend/src` empty; knip clean.
8. Mockup fidelity: side-by-side headless screenshots of EVERY section vs `docs/frontend-v2-mockup.html`, both themes — appearance must match the mockup exactly (header appearance authority); any visual deviation is a defect unless the mockup doesn't show that surface (then the plan governs).

## §7 Risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | File collision with the symbol-agnostic sprint (`websocket/server.py`, `main.py`) | Additive-only changes; sequence merges; second-to-land rebases + re-runs both suites; HELLO isolated in `hello.py` (one-function swap at WP1) |
| R2 | Custom chart engine correctness/perf (we own axes, DPR, scheduling — no library) | Mockup renderer is the REFERENCE IMPLEMENTATION — port, don't reinvent; golden-frame screenshot gates vs the mockup (P4a/P4b, both themes); rAF-coalesced draw + hard P4a perf gate; StrictMode-idempotent lifecycle + §0 inline lessons (no pixel coords in React state, dedup guards); headless zero-error gates at P4 |
| R3 | Oversize frames (per-strike/COB) | D27 explicit max_size + serializer size tests + DTE/band-scoped queries |
| R4 | Tick-rate re-renders killing chart perf | ChartController ref-path + hard render-count gate (P4a) |
| R5 | Migration head collision (0018) | D31: take next free head at impl time; standalone table |
| R6 | Mock/live contract drift | `ws_contract.json` single-source asserted by BOTH test suites |
| R7 | C: disk exhaustion during npm/build | B1 pre-flight ≥3 GB free (or npm cache on D:) — checked before P0 |
| R8 | Auth lockout UX (rate limiter) | LoginScreen renders remaining-lockout from error payload; no auto-retry |
| R9 | New WS loops adding load to the feed process | Loops are read-only snapshots at 10–30s cadence, market-hours gated; no per-tick work added |
| R10 | ES/NQ payload realities differ when CBOE lands (WP7b/7c) | Options section renders payload-driven fields with "—" fallbacks; zero_delta/vanna/charm slots render when fields appear (additive) |

## §8 Files & env summary

**New env:** none server-side. Frontend: `VITE_WS_URL` (dev), `VITE_USE_MOCK`, `VITE_MOCK_DEMO_MODE` (carried).
**Backend files touched (P1 only):** `src/booksmart/websocket/{server.py,serializers.py,hello.py(new),history_api.py(new)}`, `src/booksmart/main.py` (loops + bus publishes), `alembic/versions/<next>_user_settings.py`, `tests/websocket/*`.
**Deploy files (P10):** `deploy/Caddyfile`, `docker-compose*.yml` (caddy mount), `scripts/deploy.ps1`, `.env.example`, `.gitignore`.
**Everything else:** under `frontend/` (new) and `client/` (entire directory deleted at P11 — zero residual `client/` references repo-wide, grep gate green; knip clean).

## §T Traceability (operator asks → where)

| Ask | Landing |
|---|---|
| Sections chart/flow/orderflow-events/structure/options (+Intel) | D1, P4–P9 |
| Line/candles, large trades on chart, key levels w/ descriptions, high resting orders, GEX+zero-γ toggles, hedging panel w/ DTE, settings button + per-option gears | D6/8/9, P3/P4 |
| Dashboards per section, date-range on dashboards, everything live | D2/13, P5–P9 |
| GC/ES/NQ switching; ES↔NQ peek (+ session CVD, hide, top/bottom) | D4/5, P2/P3 |
| Clean minimal icons | D20/§3.5 (lucide) |
| Color themes + light/dark | D25/§3.1 (validated palette, 4 accents, CB-safe pair) |
| Time x-axis; crosshair/pointer toggle (both lines); stack/pull overlay; 5 text sizes; brighter selected section; INTEL naming | D7/8/9/11, P3/P4 |
| Relative-vs-static marker sizing | D10, P4b |
| Wheel zoom/pan toggle | D12, P4a |
| Auth + user settings (server-persisted) | D16/17, P1c/P2/P3 |
| Regime Monitor (two-axis price/vol ladder, replaces the retired program detector) | §4.3 `REGIME_UPDATE`, P1 1b, P5 |
| History on first open + chart scroll-back + return-to-live | §4.4 reconciliation note/§4.9 (backfill plan authoritative), P4a, P5–P8 |
| Token-efficient build (Sonnet/Haiku for mechanical) | §0.2 routing |

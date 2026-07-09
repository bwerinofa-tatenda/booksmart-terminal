# Frontend v2 — "BookSmart Terminal" — Sprint Plan

**Status:** LOCKED — approved by operator 2026-07-06. Ready to build on operator go-ahead.
**Implementer:** Opus 4.8 (**high**) — user-directed for this sprint (standing default is xhigh; this is a per-sprint override). Pure-mechanical transcription slices (fixtures, YAML/JSON, CSS token blocks) MAY be delegated to Sonnet 5 / Haiku 4.5; anything touching logic stays with the implementer.
**Design authority:** THIS PLAN + the mockup artifact. All design and architecture decisions are pre-locked; implementation is transcription + wiring, not design. If the plan and the mockup disagree, the plan wins. If reality contradicts a plan anchor (a referenced symbol moved, a gate fails unexplained), **STOP and surface — no improvised fixes.**
**Visual contract (mockup):** https://claude.ai/code/artifact/fc3e1747-a2fa-441a-a28a-2d240673a871 (v3-locked). Source copy: keep a snapshot at `docs/frontend-v2-mockup.html` (P0 copies it in for offline reference).
**Branch:** `sprint/frontend-v2` off **local** `main` `1a199a4` (Postgres cutover merge). origin push is blocked on the GitHub token (`gh auth login` as bwerinofa-tatenda + `gh auth setup-git` fixes it) — build proceeds regardless; nothing here needs origin.
**Date:** 2026-07-06

**Required reading for the implementer before P0:**
1. `docs/frontend-rebuild-plan.md` — §"Sprint-1 root-caused bugs" (9 bugs: wrong LWC API, marker positioning, stale refs on theme change, StrictMode double-subscribe duplicates, …) and the forbidden anti-patterns table. These mistakes must not be re-made.
2. `client/src/services/data-source/` + `client/src/services/mocks/` — the port sources (§2.6).
3. `src/booksmart/websocket/server.py`, `serializers.py`, `auth.py` — the backend being extended (P1).

---

## §0 Context & goals

The v1 frontend (`client/`, ~19.7k LOC, React 19 + Vite 8 + lightweight-charts v5) is **scrapped**: structurally sound at the bottom (WS worker, auth, mock seam, LWC primitives) but phase-sediment above (12 sequential build phases, two charting paradigms, a 20-ref bag through 5 hooks, inline-style theming, no router, no production serving path). It stays in-tree **read-only as port reference** until P11 deletes it. **There is no fallback app — the bar is a flawless build.**

v2 is a six-section trading terminal ("BookSmart Terminal") for GC/ES/NQ:

| Section | Route | Content |
|---|---|---|
| Chart | `/{product}/chart` | price chart + overlay suite + toolbar |
| Flow | `/{product}/flow` | delta / SVI / program / COB / session-CVD dashboard |
| Orderflow | `/{product}/orderflow` | unified live event tape + stats |
| Structure | `/{product}/structure` | key levels / volume profile / level reactions / session ranges |
| Options | `/{product}/options` | GEX ladder / hedging detail / UOA / 0DTE |
| Intel | `/{product}/intel` | AI briefs reader + signal lifecycle board |

The backend gets a **data plane** (P1): everything stays on the single authenticated WebSocket (NO HTTP API is introduced) — new live events, ranged history queries, topic subscriptions, a `HELLO` product-metadata payload, server-persisted user settings, and an explicit frame-size bound.

**Deployment target topology** (symbol-agnostic sprint, running in another session): three per-product BookSmart processes (`booksmart-gc|es|nq`) on one spine (one bridge / one NATS / one shared TimescaleDB). v2 is architected for that (per-product WS endpoints, config-driven product registry) but **built and verified against today's single GC process + mock mode**. ES/NQ light up by flipping `enabled: true` in the product registry when those services exist.

**Non-goals (explicit):** multi-user accounts (single-operator passphrase auth only); drag-and-drop workspace layouts (density system covers v1; modules are self-contained so a workspace can layer on later); backend de-golding (owned by the symbol-agnostic sprint); trading/order entry; mobile layout (usable ≥1024px is required, phone-first is not); Storybook (a kitchen-sink route replaces it); i18n.

### §0.2 Execution & model routing

- Per-phase loop (proven in the v1 rebuild + booksmart-data): **written spec (this plan §5) → implement (Opus 4.8 high) → main-agent line-level review → independent gate → deterministic commit by the orchestrating agent** (LLM git staging is unreliable — commits are path-scoped `git add <files>` by the main agent, never by builder subagents).
- **Fable 5 is NOT available during implementation** (operator constraint, 2026-07-06). This plan was authored and self-reviewed at Fable 5 max and absorbed the review burden Fable would have carried — treat every §5 spec and §4 schema as reviewed truth; the reviewers below check the CODE against the PLAN, never redesign.
- Per-phase review: **Opus 4.8 max, read-only reviewer agent** (opus-reviewer type — NEVER general-purpose; one overstepped and committed unprompted on 2026-07-05), ≤2 fix cycles.
- Final pass after P11: GPT-5.5 xhigh (codex exec, read-only, verdict-bounded prompts — probe codex availability first) + an independent Opus 4.8 max read-only verify; fixes by the implementer; unresolved reviewer disagreement → operator.
- Gates: frontend = `npm run lint && npm run test -- --run && npm run build` (+ knip in P0/P11); backend = `python -m pytest tests -q && python -m ruff check src scripts tests`. `graphify update .` after each phase that touches `src/`.
- Commit messages: informational point-form body, **no AI attribution of any kind** (no Co-Authored-By, no "Generated with" footers).
- Browser verification (headless Chromium, mock mode) at P3, P4b, P9, P11: zero console errors / pageerrors is a hard gate.

### §0.3 Blockers before P0 (operator)

- **B1 — C: disk space.** C: was at ~0.98 GB free on 2026-07-05. `frontend/node_modules` + Vite build need ≥1.5 GB. Free ≥3 GB (or set `npm config set cache D:\npm-cache`) before P0. HARD BLOCKER.
- **B2 — branch base.** Create `sprint/frontend-v2` from local `main` (`1a199a4`). The `bs-main-wt` worktree holds main; branch from the main repo dir: `git branch sprint/frontend-v2 main && git switch sprint/frontend-v2`.

### §0.4 Resume protocol — the implementation session continues THIS conversation

The design session ended 2026-07-06 with everything locked and nothing built. Any future session (or fresh context) resumes as follows, in order:

1. **Read this plan in full** — it is the sole design authority. Then open `docs/frontend-v2-mockup.html` in a browser (hosted copy: the artifact URL in the header) — it is the visual contract and every control in it is functional.
2. **Read memory** `project_frontend_v2_terminal.md` — session history, decisions ledger, coordination state.
3. **Verify preconditions, don't assume:** B1 disk (≥3 GB free on C:); branch base = local `main` at `1a199a4` **or its descendant** (the symbol-agnostic sprint may have advanced main — branch from current local main and note it); actual alembic head (D31); whether `client/` still exists — if the operator already deleted it, read every §2.6 port source from git history instead: `git show 1a199a4:client/src/<path>` (the tree is fully committed there).
4. **Self-locate:** `git log --oneline` on `sprint/frontend-v2` — phases commit as `Frontend v2 P<N>…`; resume at the first phase with no commit. No commits and no branch → start at B2 then P0.
5. **Model routing per §0.2** (implementer Opus 4.8 high; per-phase review Opus 4.8 max READ-ONLY; final GPT-5.5 xhigh + Opus 4.8 max verify — Fable is not available). Commit per verified phase without asking; no AI attribution; deterministic path-scoped staging by the orchestrating agent.
6. **Do not re-litigate decisions.** Ambiguity or contradiction with reality → STOP and surface to the operator.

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
20. **Stack**: React 19 + TypeScript strict + Vite (latest 8.x) + zustand 5 (with `persist` middleware — zero hand-rolled `localStorage` calls) + react-router 7 + lightweight-charts 5 + lucide-react + @msgpack/msgpack 3 + @tanstack/react-virtual (tape) + date-fns (range math only; timezone display via `Intl.DateTimeFormat` with explicit `timeZone` — no tz library) + react-markdown (briefs). Test: vitest + @testing-library/react + jsdom. Version pins (majors): `react@^19 vite@^8 zustand@^5 lightweight-charts@^5.1 react-router@^7 @msgpack/msgpack@^3 @tanstack/react-virtual@^3 date-fns@^4 react-markdown@^10 @testing-library/react@^16 vitest@^3 eslint@^9`. Hygiene: eslint 9 flat + typescript-eslint + react-hooks + react-refresh + knip.
21. **Fonts self-hosted** (CSP/no CDN): `@fontsource-variable/jetbrains-mono` (all numerals/data/labels, `font-variant-numeric: tabular-nums`) + `@fontsource/inter` 400/500/600 (UI text). Imported in `main.tsx`.
22. **One charting paradigm**: lightweight-charts v5 for the price chart with ALL overlays as `ISeriesPrimitive` implementations (port `markerMath.ts` + the primitive scaffold from v1); dashboards use a small custom **micro-chart kit** (Sparkline/Gauge/DepthBar/Histogram/Ladder — plain canvas/SVG components, §3.4). The v1 hand-rolled `CVDChart.tsx` paradigm is dead.
23. **ChartController** replaces the v1 ref-bag: ONE class owning the LWC chart/series/primitives with a narrow API (§2.5); React talks to it through 2 thin hooks. Hot-path ticks NEVER pass through React state (perf gate: zero React re-renders on TRADE, tested).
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
        overlays/  keyLevels.ts  cob.ts  largeTrades.ts  stackPull.ts  gex.ts  sessions.ts  pins.ts
        primitives/  DrawingPrimitive.ts  markerMath.ts   # ported from client/, adapted
        aggregate.ts                 # 1-min → TF buckets
      flow/  FlowPage.tsx  axisR.ts  modules/{Delta,Svi,Program,Cob,SessionCvd}Module.tsx  detail/*.tsx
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
  setChartType(t: 'candles'|'line'): void          // series-swap, never chart.remove (v1 P12 lesson)
  setTimeframe(tf: TF): void                        // re-aggregates from the 1-min buffer
  seedHistory(bars: Bar[]): void                    // prepend, dedup on boundary
  applyTick(t: Trade): void                         // hot path
  setOverlay(kind: OverlayKind, data: unknown): void// latest-state per overlay
  setOverlayEnabled(kind: OverlayKind, on: boolean, settings: OverlaySettings): void
  setCursorMode(m: 'cross'|'pointer'): void
  setWheelMode(m: 'zoom'|'pan'): void
  setTextScale(s: 'xs'|'s'|'m'|'l'|'xl'): void
  applyTheme(t: ThemeTokens): void                  // re-styles in place, never rebuilds
  onVisibleRangeChange(cb): Unsubscribe             // drives relative marker sizing + scroll-back paging
  destroy(): void                                   // rAF-deferred remove (v1 dispose lesson)
}
```
React integration: `useChartController(ref)` creates/destroys; `useChartData(controller)` wires store/WS → controller calls. StrictMode-safe (idempotent create/destroy — v1 double-subscribe lesson). Internal state (buffers, primitives, scales) lives in the class, not React.

### 2.6 Port list from `client/` (adapt, don't copy blindly; delete origin in P11)

| v1 source | v2 destination | Adaptation |
|---|---|---|
| `services/data-source/ws.worker.ts`, `wsWorkerProtocol.ts` | `services/ws/worker.ts`, `protocol.ts` | topic `subscribe` action; HELLO passthrough |
| backoff util | `services/ws/backoff.ts` | verbatim |
| `services/data-source/login.ts` | `services/auth/login.ts` | verbatim behavior |
| `services/data-source/DataSource.ts` seam | `services/datasource/` | extend interface: `request()`, `subscribeTopics()` |
| `features/chart/drawing/markerMath.ts`, `DrawingPrimitive.ts` | `features/chart/primitives/` | size-mode support (D10) |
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

`OPTIONS_LADDER` construction — **VERIFIED, the engine already computes everything**: `_compute_buckets` (`options/engine.py:849–901`) builds the five OVERLAPPING views (`0dte/1dte/weekly/monthly/all`), each carrying its own `"hedging": _compute_hedging_pressure(...)` (`:896–898`), and the top-level result stores them at `hedging["buckets"]` (`:159–162`). Serialization rules: (1) **empty buckets are OMITTED by the engine** (absent key is the honest signal) — serialize absent as absent; the frontend renders "—" for missing buckets. (2) zero-gamma exists ONLY for `all` + `0dte` (`_ZERO_GAMMA_BUCKETS`, `:847`) — `zero_gamma: null` elsewhere is correct, not a bug. (3) serialize each bucket's hedging **component dict as an opaque pass-through object** — the data sprint revived `oi_shift_score`, so do NOT hardcode a wall_gravity/zero_gamma/pc_trend trio; the frontend renders component rows dynamically from whatever keys arrive. Legacy `HEDGING_PRESSURE` event unchanged (old client compatibility until P11).

**DELTA serializer extension (additive, same slice) — VERIFIED quirk:** the wire field `session_cvd` on DELTA actually carries the **killzone** CVD (`indicators/delta/tracker.py:358` sets `session_cvd=self._killzone_cvd`; the true session total lives in `_session_cvd`, `:173/:224`, and is never emitted). Do NOT change `session_cvd` (old client). ADD two explicit fields to `DeltaUpdate` (defaulted, additive) and the serializer: `killzone_cvd:int` (= today's `session_cvd` value) and `full_session_cvd:int` (from `_session_cvd`). The v2 frontend uses ONLY the two explicit fields.

### 4.4 Ranged history (new action, one generic dispatcher `websocket/history_api.py`)

Request: `{"action":"get_history","reqId":"…","domain":"…","instrument":"GC","start":<unix_s>,"end":<unix_s>,"limit":1000,"cursor":null,"params":{}}`
Reply data: `{"rows":[…],"next_cursor":"<ts>|<id>"|null,"truncated":bool}`. Rows ascending by ts; keyset pagination; default limit 1000, cap 5000 (`options_strikes` cap 2500, `params.dte` REQUIRED there, `params.band_pct` default 0.05). **History rows use the SAME field names as the live event serializers** (one render path client-side). Auth-gated; DB via `asyncio.to_thread`/async session per existing patterns.

| domain | table | notes |
|---|---|---|
| `delta` | `delta_metrics` | `params.timeframes` optional filter |
| `session_cvd` | `session_cvd` | |
| `daily_bars` | `daily_bars` | feeds the 1D chart timeframe (verify model name in `core/models.py` at impl — table exists, unlimited retention) |
| `svi` / `svi_alerts` | `svi_metrics` / `svi_alerts` | |
| `absorption` / `sweeps` | `absorption_events` / `sweep_events` | |
| `flow_absorption` | `booksmart_data.flow_absorption_events` | |
| `programs` | `program_detections` | |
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

`tests/websocket/`: `test_hello.py` (shape, sent-after-auth, get_hello), `test_subscriptions.py` (default-all, replace-set, control-types bypass, unknown-topic error), `test_new_events.py` (each serializer: fields per contract + size caps), `test_history_api.py` (per-domain happy path against seeded aiosqlite/pg-test fixtures, pagination, caps, bad-domain error, auth-gate), `test_settings_actions.py`, plus `test_frontend_contract.py` loading `frontend/contract/ws_contract.json` and asserting every listed event/domain's serializer emits the required fields. Existing 63-test WS suite must stay green untouched.

### 4.8 `frontend/contract/ws_contract.json` (checked in, P1-authored)

```json
{ "ws_contract": 2,
  "events":  { "HELLO": ["product","server"], "LARGE_TRADE": ["ts","instrument","price","volume","side","threshold","trade_id"], "...": ["…all §4.3 fields…"] },
  "history": { "delta": ["ts","instrument","timeframe","delta","buy_volume","sell_volume","imbalance","delta_rate","returns_points","returns_pct","window_fill_pct"], "...": ["…"] } }
```
The implementer fills EVERY event (existing ~20 + new 6) and every domain from the actual serializers at P1 time; vitest (P2+) validates all mock fixtures against it.

---

## §5 Phases

Order: P0 → P1 → P2 → P3 → P4a → P4b → P5 → P6 → P7 → P8 → P9 → P10 → P11. One commit per phase minimum (P1/P4 may be 2–3 slice commits). Every phase ends: gates green → main-agent review → deterministic path-scoped commit.

---

**P0 — Scaffold + design system + kitchen sink `[M]`**
Create `frontend/` (Vite react-ts template, latest Vite 8.x), strict tsconfig, eslint 9 flat config (typescript-eslint strict + react-hooks + react-refresh), knip, vitest + RTL + jsdom (separate `vitest.config.ts` — v1 lesson: Vite/Vitest type conflict), deps per D20/D21. `theme/tokens.css` verbatim §3.1 + light block; `theme.ts` (attributes, `prefers-color-scheme` sync, MutationObserver for host toggles); fonts in `main.tsx`. Router skeleton (D3) with placeholder pages + `Rail` + empty `TopBar`. ALL §3.3 components + §3.4 micro-kit, each with RTL tests; `/dev/kitchen-sink` rendering every variant in both themes (route registered ONLY when `import.meta.env.DEV` — excluded from the prod bundle). Copy the mockup snapshot to `docs/frontend-v2-mockup.html`.
*Gate:* lint + test + build + knip clean; kitchen-sink browser-checked (headless) zero console errors, visually compared to the mockup.
*Commit:* `Frontend v2 P0: scaffold, design tokens, core components, kitchen sink`

**P1 — Backend data plane `[L — 3 slices]`**
1a: `hello.py` + HELLO emission + `get_hello` + `subscribe` + `max_size` (§4.1/4.2/4.5). 1b: new events + loops + wiring (§4.3): bus-publish large-trade alerts/FTs at the existing tracker call sites in `main.py`, `volume_profile_ws_loop` (30s), `cob_ws_loop` (10s), LEVEL_REACTION serializer on the existing bus event, OPTIONS_LADDER construction at the engine-cycle handler; register replay classes per table §4.3. 1c: `history_api.py` + domain registry + `user_settings` migration + settings actions + `ws_contract.json` + all §4.7 tests.
*Rules:* pure addition — existing serializers/messages byte-identical (old client keeps working until P11); every new loop is market-hours gated like its Telegram siblings; no NATS access from the WS layer (EventBus only).
*Gate:* full pytest + ruff green (3561+ suite); size tests pass; `graphify update .`
*Commit(s):* `Frontend v2 P1a/b/c: …`

**P2 — WS client, auth, mock `[L]`**
Port per §2.6: worker/protocol/codec/backoff, `rpc.ts` (reqId promises, 15s timeout, typed errors), `ConnectionManager` (active + watchlist + peek connections; subscription sets; status store), `auth/` (login one-shot socket, session storage, subprotocol array built fresh per connect — never mutate a shared array (v1 bug)), `AuthGate` + `LoginScreen` (rate-limit error rendering, mock bypass). `MockDataSource` + orchestrator + fixture generators for EVERY event type and history domain in `ws_contract.json` (seeded PRNG, GC-realistic values; ES/NQ variants); mock latency 30–80ms. `settingsSync.ts` (D17). vitest: reconnect/backoff, auth-failure routing, rpc timeout, subscription re-issue on reconnect, contract validation of all fixtures.
*Gate:* lint/test/build; `VITE_USE_MOCK=true` boots to shell (headless check).
*Commit:* `Frontend v2 P2: connection layer, auth gate, mock data source`

**P3 — Shell `[M]`**
TopBar (ProductSwitcher w/ live quotes + OFFLINE tiles; HedgingStrip w/ DTE dropdown consuming OPTIONS_LADDER buckets — score bar centered at 0, direction badge, regime + Γ, walls, zero-γ; a DTE with no bucket in the latest payload renders "—" and the strip always shows the snapshot's asof age; StatusDot; NY/CAT clocks via Intl) · Rail (6 sections, INTEL label, active state D7) · PeekDock (D5: full spec incl. session CVD value, hide ×, position toggle, settings sync) · SettingsPopover (theme/accent/tint/up-down/peek) · SettingsPage (D18) · text scales (D11 UI + chart attribute) · Toast.
*Gate:* lint/test/build; headless browser vs mockup for topbar/rail/settings/peek in both themes + 4 accents; zero console errors.
*Commit:* `Frontend v2 P3: shell — top bar, rail, peek dock, settings`

**P4a — Chart core `[L — perf-gated]`**
`ChartController` (§2.5; LWC v5; candle/line series-swap; theme restyle in place; rAF-deferred destroy; StrictMode-idempotent), `aggregate.ts` (1-min → 5M/15M/1H/4H buckets, boundary dedup; 1D = `get_history daily_bars` pages + a developing last candle aggregated from today's 1-min buffer), `useChartHistory` (get_bars paging on scroll-back: fetch older page when visible range nears buffer start; ≤5000/page), live tick apply w/ monotonic dedup + BBO-gate concepts ported from v1 `usePriceFeed` (read it line-by-line first), session shading from HELLO, toolbar (TF, type, cursor modes incl. both crosshair lines + axis time/price chips, wheel modes D12), OHLC readout.
*Perf gate (hard):* render-count probe test — 500 mock TRADEs cause ZERO React re-renders of ChartPage subtree; chart updates verified via controller spy.
*Gate:* lint/test/build + perf test.
*Commit:* `Frontend v2 P4a: chart core, controller, history paging, toolbar`

**P4b — Chart overlays + overlay settings `[L]`**
Primitives for: key levels (line + right-edge label chip `{price} · {desc}` — desc from level `sources`/`level_type`/`naked`/`block_flag`; collision push ≥16px w/ top clamp), COB blocks (dedup vs key levels within ε ticks, D9), large trades (size modes D10, side colors, ≥150 size annotation, 2px surface ring), stack/pull triangles (D9; default lookback 30 min, max 50 marks, both gear-configurable), GEX walls + zero-γ (dashed accent / dash-dot ink; DTE scope), event+signal pins (types per gear; glyph map LOCKED: absorption = square, sweep = diamond, level reaction = flag-triangle, signal = circle in signal-direction color; signal pins activate in P9). Relative marker sizing recomputes on visible-range change AND on data update, rAF-throttled (wired to `ChartController.onVisibleRangeChange`). OverlayPopover: master toggles + per-overlay gear popovers (each gear's controls enumerated in D9–D12) + CHART TEXT seg (XS–XL) + SCROLL WHEEL seg; all persisted per product (`overlaySettings` slice).
*Gate:* lint/test/build; headless: toggle every overlay on/off, switch themes + accents + text sizes, zoom/pan both wheel modes — zero errors; screenshot compare against mockup chart page.
*Commit:* `Frontend v2 P4b: overlay suite + per-overlay settings`

**P5 — Flow `[M]`**
SummaryStrip chips (Δ chip = the **30m** timeframe's delta + its axis-R verdict; SVI regime; program; book balance) · DeltaModule (7-TF table w/ axis-R verdicts per D15) · SviModule (regime badge, 3 pressure gauges, kv stats, bucket fill; regime render map LOCKED: `TRENDING_LONG/SHORT`→"TRENDING↑/↓" bull/bear badge, `DRIFT_LONG/SHORT`→"DRIFT↑/↓" bull/bear, `ABSORBING`→warn, `CHOPPY`/`NEUTRAL`→neutral, `WARMING_UP`→muted) · ProgramModule (regime/conf/duration/method/OFI-z; default expanded, collapse persists) · CobModule (DepthBar, marker rows w/ at-key-level tags, near-BBO gauge) · SessionCvdModule (Sparkline of `full_session_cvd`; killzone stat from `killzone_cvd` — §4.3 extension fields, never the legacy `session_cvd`). Detail routes for delta (`/flow/delta`: CVD curve + per-TF history from `get_history delta` + RangePicker) and svi (`svi` + `svi_alerts`).
*Gate:* lint/test/build; mock-mode headless: strip chips update live, collapse persists across reload, detail range queries render.
*Commit:* `Frontend v2 P5: flow dashboard + delta/svi detail`

**P6 — Orderflow `[M]`**
TapePage: virtualized event tape (@tanstack/react-virtual; merged stream of ABSORPTION, SWEEP, LARGE_TRADE(+FT), LIQUIDITY_MARKER, PROGRAM_DETECTION transitions, LEVEL_REACTION; newest-top; type/severity/side filters in ONE row; sticky). Each row: ts, type badge, price, size, key fields, **Locate** → navigates `/chart?t=<ts>` (ChartPage reads the param, scrolls to that ts and flashes a marker; if ts is older than the loaded buffer it pages history backward — max 5 `get_bars` pages, then toast "outside loaded range"). Stat tiles: absorption HELD/BROKEN rate, follow-through fire rate, events-per-session — computed from `get_history` over the visible range (default: today). RangePicker for the whole page (history mode replaces the live tape).
*Gate:* standard + virtualization perf sanity (5k mock rows scroll smoothly, no console warnings).
*Commit:* `Frontend v2 P6: orderflow tape + stats`

**P7 — Structure `[M]`**
KeyLevelsModule (DataTable: price, role, level_type, sources, score, persistence, block flag, resting size, ages, naked, distance — sortable; row hover → highlight… no chart coupling in v1, just a Locate link like P6) · VolumeProfileModule (Histogram: bins + POC/VAH/VAL + prior-day markers, from VOLUME_PROFILE event; detail = `get_history volume_profile` day browser) · LevelReactionsModule (live state-machine list per tracked level + outcome badges; detail = ranged S1–S6 outcome stats by tier from `level_reactions`) · SessionRangesModule (session hi/lo/range table from bars, client-computed).
*Gate:* standard.
*Commit:* `Frontend v2 P7: structure dashboard`

**P8 — Options `[M]`**
GexLadderModule (LadderBars per DTE tab from OPTIONS_LADDER buckets; walls + zero-γ annotated; basis + gex_basis + oi_coverage displayed) · HedgingDetailModule (score history sparkline via `get_history hedging`; component gauges rendered **dynamically from the payload's components object** — one gauge per key, label prettified from the key name; do NOT hardcode a component list, the engine's mix includes the revived `oi_shift_score`; regime + intensity) · UoaFeedModule (live UOA + ranged `uoa`; severity/dte/moneyness chips) · ZeroDteModule (0dte bucket focus: ladder + hedging + volume-preferred note) · HealthModule (snapshot age, feed status, spot source). **Degradation contract:** anything absent in payload renders "—" or an explanatory EmptyState (CBOE snapshot-grade for ES/NQ later: show `asof` age + basis prominently; never fabricate).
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

**P11 — Old client deletion + final sweep `[S]`**
Delete `client/` entirely; purge references (`rg -n "client/" README* deploy* docker-compose* scripts/ docs/ --glob !docs/frontend-v2-*`); README frontend section rewritten (dev: `npm run dev` + mock mode; prod: deploy.ps1). knip + full FE gate + full BE gate + headless full-app pass (all 6 sections, both themes, zero console errors). Then the **final review pass** (§0.2) over the whole branch diff; fixes applied; ALL gates re-run.
*Gate:* everything green; final reviewers' verdicts recorded in the run report `docs/frontend-v2-run-report.md`.
*Commit:* `Frontend v2 P11: retire legacy client, final sweep`

---

## §6 Acceptance (§A — run after P11, before merge)

1. Mock-mode e2e (headless Chromium): login bypass, all 6 sections render live-updating data, chart overlays all toggle, product switch GC→ES(offline tile)→GC, peek on mock-NQ, settings persist across reload, ZERO console/pageerrors.
2. Live-GC smoke (requires running stack; may defer to deploy window like booksmart-data A.7): real login, HELLO received, chart streams ticks + history scroll-back, Flow/Orderflow populate, subscriptions verified (chart-only view receives no UOA frames — assert via diagnostics panel).
3. Contract parity: `test_frontend_contract.py` (BE) + fixture-validation suite (FE) both green against the same `ws_contract.json`.
4. Perf: P4a render-count gate re-run; tape 5k-row scroll sanity.
5. Payload: size tests green; live OPTIONS_LADDER frame logged < 256 KiB.
6. Security: `/security-review` findings closed or accepted; WS still 401s without token; Origin allowlist intact; no token in localStorage (sessionStorage/memory only).
7. Old-client eradication: `client/` gone; `rg "VPIN|LIQUIDITY_DYNAMICS" frontend/src` empty; knip clean.

## §7 Risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | File collision with the symbol-agnostic sprint (`websocket/server.py`, `main.py`) | Additive-only changes; sequence merges; second-to-land rebases + re-runs both suites; HELLO isolated in `hello.py` (one-function swap at WP1) |
| R2 | LWC v5 lifecycle bugs (dispose, StrictMode, theme rebuild) | v1's 9 root-caused bugs are required reading; series-swap not chart-rebuild; rAF-deferred destroy; idempotent hooks; headless zero-error gates at P4 |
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
**Everything else:** under `frontend/` (new) and `client/` (deleted at P11).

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
| Token-efficient build (Sonnet/Haiku for mechanical) | §0.2 routing |

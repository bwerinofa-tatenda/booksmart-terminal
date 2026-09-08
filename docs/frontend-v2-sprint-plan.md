# Frontend v2 — "BookSmart Terminal" — Sprint Plan

> ## ⛔ CLOSED by operator ruling, 2026-08-07. This is NOT queued work.
>
> **Do not resurface this plan as pending work, and do not read the status line below as current.**
> The build was closed by the operator on 2026-08-07. Everything under it, all phases P0 to P15,
> is closed with it.
>
> **What the document still is:** the design authority for the frontend, if a build ever restarts.
> It is kept for that reason and for no other. Nothing in it is scheduled, and the mockup at
> `docs/frontend-v2-mockup.html` remains the visual contract on the same terms.
>
> ⚠️ **Provenance, stated plainly because it is the point.** This banner was added on 2026-08-15,
> eight days late, and it is reconstructed from the session memory `frontend-v2-sprint-plan` rather
> than from any record written when the ruling was given. **No primary record of the closure
> existed anywhere**: no `Dnnn` row, no `tasks/operator-rulings.md` entry, and this file's own
> status line still read "Ready to build on operator go-ahead" for those eight days. That is the
> exact failure the operator-rulings register was created to stop, and it is now logged as
> **D244** in `docs/work-inventory.md` and as a row in `tasks/operator-rulings.md`. If the ruling's
> date or scope is remembered differently, the register row is the one to correct, and this banner
> follows it.

**Status (superseded 2026-08-07, kept as history):** LOCKED, approved by operator 2026-07-06. Ready to build on operator go-ahead.
**Amended 2026-07-12:** Regime Monitor (replaces the retired Buy/Sell Program detector) + historical initial-load/scrollback (§4.9) integrated.
**Amended 2026-07-12 (greenlight):** custom canvas chart engine (D22 — the mockup's renderer, ported; lightweight-charts is out), mockup = appearance authority, base `main@fea679c` in worktree `D:/booksmart-terminal-frontend`, baseline-diff backend gates, operator-away arbitration (Fable max + run-report log).
**Amended 2026-07-12 (pm — review regime):** implementer raised to **Opus 4.8 xhigh**; per-phase Opus 4.8 max read-only review; a **single 100% council** (Fable max + GPT-5.6-sol xhigh) — the former 30%/60% councils are dropped (near-exhausted Fable budget).
**Amended 2026-07-12 (pm — hardening council):** P2–P11 hardened for mechanical implementability (Fable 5 max + GPT-5.6-sol ultra council; 60+ findings). **Round 2:** full GPT-5.6-sol ultra review integrated (cross-validated Fable; net-new: D11 px→rem, UOA P8-0 identity, §4.8 nested-schema guards, P10 sec-hardening, P11 gate robustness); model routing simplified to a single 100% council.
**Amended 2026-07-14 (Wave 2 — signal-redesign surfaces):** §5W2 adds P12–P15 AFTER P11 (P0–P11 scope untouched): Intel SPECIALISTS tab (panel dashboard + cycle timeline — data exists today), signal decision panel ("why emitted / why blocked"), regime-transitions ribbon, placement MFE/MAE card section. Each phase carries its own additive backend sub-slice (P12-0/P13-0/P14-0, following the P3-0 precedent) and a hard PREFLIGHT gate on the backend build sheets it consumes (`tasks/{emission-gates-score,regime-transitions,mech-directive,archetype-construction}-build-sheet.md`) — Wave 2 phases run strictly after P11 and only when their preflights pass. Also: the built `REGIME_UPDATE` loop emits all-null rungs until the regime env flags flip (Plan 2 Commit D.4 owns that flip) — an all-`·` Regime Monitor before then is EXPECTED, not a bug.

**Implementer:** Opus 4.8 (**xhigh**) — raised from high on 2026-07-12 pm when the review regime changed (Fable pulled back to the single 100% council; a stronger implementer compensates for less-frequent expert review). Pure-mechanical transcription slices (fixtures, YAML/JSON, CSS token blocks) MAY be delegated to Sonnet 5 / Haiku 4.5; anything touching logic stays with the implementer.
**Design authority (amended 2026-07-12):** the MOCKUP (`docs/frontend-v2-mockup.html`) is the binding authority for APPEARANCE — visuals, layout, spacing, colors, typography, affordances; the final product must look exactly like it. THIS PLAN remains the authority for architecture, behavior, data contracts, and anything the mockup doesn't show. On appearance conflict the mockup wins; on everything else the plan wins. All decisions are pre-locked; implementation is transcription + wiring, not design. If reality contradicts a plan anchor (a referenced symbol moved, a gate fails unexplained), **STOP and surface — no improvised fixes**; operator is away for this run → **Fable max arbitrates**, decision logged in `docs/archive/frontend-v2-run-report.md` for operator review.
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

- Per-phase loop (proven in the v1 rebuild + booksmart-data): **written spec (this plan §5) → implement (Opus 4.8 xhigh) → main-agent line-level review → independent gate → deterministic commit by the orchestrating agent** (LLM git staging is unreliable — commits are path-scoped `git add <files>` by the main agent, never by builder subagents).
- **Fable is available but budget-conserved** (2026-07-12 pm: total Fable usage is nearly exhausted, so remaining Fable is reserved for the single 100% council below — NOT the per-phase reviews). This plan was authored and self-reviewed at Fable 5 max — treat every §5 spec and §4 schema as reviewed truth; every reviewer checks the CODE against the PLAN, never redesigns.
- Per-phase review (after EVERY phase): **Opus 4.8 at max effort, read-only reviewer agent** (a strictly higher effort tier than the xhigh implementer; independent agent) — reviews the incremental diff since the previous review; never redesigns; ≤2 fix cycles. The main-agent line-level review still precedes it; commits stay deterministic path-scoped by the orchestrator (read-only reviewer agents NEVER stage or commit — one overstepped and committed unprompted on 2026-07-05).
- Milestone model-council review (GPT-5.6-sol via codex exec, read-only, verdict-bounded prompts — codex verified available 2026-07-12; probe again before the council): ONE council, at 100% only; the Fable reviewer and GPT-5.6-sol review independently, findings merge, disagreements reconcile, unresolved → **Fable max arbitrates** (operator away for the run), call logged in the run report for operator review; fixes by the implementer. This is a milestone gate ON TOP OF the per-phase reviews, not a replacement. Codex retry policy: 3 attempts before declaring usage-limited; the 100% council MUST include codex — wait/reschedule, never skip (no Fable-only fallback).
  - **100% (after P11, final):** Fable **max** + GPT-5.6-sol **xhigh** — reviews the whole branch; replaces the former GPT-5.5-xhigh + Opus 4.8-max final verify.
- Gates: frontend = `npm run lint && npm run test -- --run && npm run build` (+ knip in P0/P11); backend = `PYTHONPATH=src python -m pytest tests -q --continue-on-collection-errors` measured as **no NEW failures vs the pre-P1 captured baseline** (baseline is NOT green — ~140 pre-existing failures / 8 collection errors from src↔tests drift) `&& python -m ruff check src scripts tests` (ruff clean, no baseline). `graphify update .` after each phase that touches `src/`.
- Commit messages: informational point-form body, **no AI attribution of any kind** (no Co-Authored-By, no "Generated with" footers).
- Browser verification (headless Chromium, mock mode) at P3, P4b, P9, P11: zero console errors / pageerrors is a hard gate.

### §0.3 Blockers before P0 (RESOLVED 2026-07-12 — pre-flight verified)

- **B1 — C: disk space — RESOLVED.** C: is critically low (0.11 GB free, 2026-07-12) and stays out of the build path entirely: ALL build work runs in the git worktree `D:/booksmart-terminal-frontend`, npm cache relocated to `D:/npm-cache` (node v25.4.0 / npm 11.7.0 verified). Nothing heavy is written to C:.
- **B2 — branch base — RESOLVED.** `sprint/frontend-v2` branches off local **`main@fea679c`** in the dedicated worktree `D:/booksmart-terminal-frontend`; the main repo dir stays on `symbol-agnostic`. (`1a199a4` does not exist in this repo — reseeded 2026-07-10 from booksmart_skeleton; per §0.4, if main has advanced, branch from current local main and note it.)

### §0.4 Resume protocol — the implementation session continues THIS conversation

The design session ended 2026-07-06 with everything locked and nothing built. Any future session (or fresh context) resumes as follows, in order:

0. **Read the state file FIRST**: `docs/frontend-v2-sprint-state.md` — live run state (current phase, last commit, pending fixes, council verdicts; the file is CREATED in P2 pre-work if absent). A cron continuation timer re-invokes the run session; on wake, resume from this protocol and keep the state file current at every phase boundary. Operator is away for the run: anywhere this plan escalates to the operator, **Fable max arbitrates and the call is logged in the run report** for later operator review.
1. **Read this plan in full** — it is the architecture/behavior authority. Then open `docs/frontend-v2-mockup.html` in a browser (hosted copy: the artifact URL in the header) — it is the BINDING appearance authority (header block) and every control in it is functional.
2. **Read memory** `project_frontend_v2_terminal.md` — session history, decisions ledger, coordination state.
3. **Verify preconditions, don't assume:** worktree `D:/booksmart-terminal-frontend` exists on `sprint/frontend-v2` (base `main@fea679c` **or its descendant** — the symbol-agnostic sprint may have advanced main; branch from current local main and note it); npm cache on `D:/npm-cache` (C: stays untouched); actual alembic head (D31); `client/` presence — verified in the working tree 2026-07-12 (the old `git show 1a199a4:…` fallback is MOOT: that commit does not exist post-reseed; if `client/` ever disappears early, read port sources from this repo's own git history at the deleting commit's parent).
4. **Self-locate:** `git log --oneline` on `sprint/frontend-v2` — phases commit as `Frontend v2 P<N>…`; resume at the first phase with no commit. No commits and no branch → start at B2 then P0.
5. **Model routing per §0.2** (implementer Opus 4.8 xhigh; per-phase review Opus 4.8 max READ-ONLY after every phase; Fable conserved to the single 100% council — Fable max + GPT-5.6-sol xhigh). Commit per verified phase without asking; no AI attribution; deterministic path-scoped staging by the orchestrating agent.
6. **Do not re-litigate decisions.** Ambiguity or contradiction with reality → STOP and surface — **Fable max arbitrates** (operator away), decision logged in the run report for operator review.

---

## §1 Locked decisions (ledger)

Product/UX:
1. **Six sections** Chart / Flow / Orderflow / Structure / Options / **Intel** (short for intelligence — never label it "AI" in the UI).
2. **Layout = dashboards + density system**: each section is a vertically scrolling page on a 12-col grid; **sticky summary strip** of live headline chips per section (chips scroll to modules); **three zoom levels** per indicator (chip → curated fixed-height module body → full detail route with date-range); **per-module collapse** to a headline row, persisted.
3. **Routing** = react-router v7, URLs `/{product}/{section}` and `/{product}/{section}/{indicator}` (detail). Unknown product/section → redirect `/gc/chart`. The v1 store-held `activeSection` pattern is dead.
4. **Products**: GC / ES / NQ via a config-driven registry (§2.4); per-product WS endpoints `/ws/{gc|es|nq}` (Caddy paths). ES/NQ ship `enabled: false` until their backend processes exist → rendered dimmed with an OFFLINE tag, not hidden.
5. **Peek** (ES↔NQ only): docked card with sibling last price + session Δ%, CVD sparkline, **session CVD value** (`full_session_cvd` from the sibling's DELTA — §4.3 extension), SVI regime chip, non-confirmation cue, SWAP button, **hide button**, **position toggle top/bottom** (both also in Settings). Positions: bottom = `right:14px; bottom:14px`; top = `right:14px; top:54px` (mockup `#peek.top` — appearance authority; the earlier 56px was wrong), and while top-peek is visible the section summary strips gain 250px right padding (shell-level class) so nothing is obscured. GC has no pair → no peek.
6. **Top bar**: brand · product switcher (live last + Δ% chips; flicker on tick) · **hedging-pressure strip with DTE dropdown** (ALL/0DTE/1DTE/WEEKLY/MONTHLY, fed by `OPTIONS_LADDER` buckets) · feed-status dot · NY clock + CAT clock · theme toggle · settings.
7. **Rail**: 56px icon+label; active item = `color: color-mix(in srgb, var(--accent) 72%, var(--ink)); background: color-mix(in srgb, var(--accent) 14%, transparent)` (the "slightly brighter" selected state — exact values, don't improvise).
8. **Chart toolbar**: timeframe set `5M/15M/1H/4H/1D` (5M–4H aggregated client-side from 1-min bars; 1D = `get_history daily_bars` + a developing last candle aggregated from today's 1-min buffer); CANDLES/LINE toggle; **cursor mode crosshair/pointer** (crosshair = vertical + horizontal dashed lines + time chip on x-axis + price chip on y-axis); OVERLAYS popover; OHLC readout of hovered (else last) bar.
9. **Chart overlays** (each: master toggle + per-overlay gear, persisted per product): key levels with line-label descriptions; high resting orders (COB blocks, deduped vs key levels within ε = 3 ticks — configurable in its gear); large trades; **liquidity stack/pull markers** (up-triangle bull = stacking, down-triangle bear = pulling, at level price, size label); GEX walls + zero-gamma (DTE-scoped, follows header DTE by default with per-overlay override); session shading; event + signal pins (absorption/sweeps/reactions/signals — one master toggle, per-type checkboxes in its gear).
10. **Marker size modes** (per overlay that renders bubbles/triangles/squares): `relative` (DEFAULT — scale each mark against the largest same-kind object **currently in view**, clamped to [6px, 22px] radius/edge) | `static` (fixed px, default 8). Setting lives in each overlay's gear.
11. **Chart text size**: five steps `XS/S/M/L/XL` = canvas font factors `{xs:7.5, s:8.5, m:9.5, l:11, xl:12.5}` px base and label CSS classes to match (mockup values). App-wide **UI text scale** (90%/100%/110%) is a separate user setting (root `font-size` on `html`). **Implementation (hardening council r2):** changing the `html` root `font-size` cannot scale fixed-px declarations — the UI text scale is implemented by **P3 converting the P0-built UI-chrome `font-size` declarations (tokens/component CSS under `frontend/`) from px to `rem`** against an explicit root, preserving **100% == the exact current pixel sizes** (appearance-identical at 100%); `zoom`, CSS transforms, and container scaling are **FORBIDDEN** (they break geometry + chart pointer coords). Canvas/chart text is unaffected (separate D11 chart-attribute path). ⚑ FLAGGED FOR OPERATOR: this touches P0 CSS (appearance-preserving at 100%); confirm px→rem vs amending D11 to drop app-wide UI scale.
12. **Scroll-wheel mode**: `zoom` (cursor-anchored, factor 1.18/step, min 30 bars visible) | `pan` (shift 8% of visible range per step). Chart setting, persisted. **Persistence keying (applies to D8/D9/D12):** `chartSettings` AND `overlaySettings` are keyed per product (`{gc:{…}, es:{…}, nq:{…}}`) via the persist middleware (store names `bs.chartSettings.v1` / `bs.overlaySettings.v1`); collapse keys `{product}.{section}.{module}` (already built into ModuleCard).
13. **Time context**: every view LIVE by default; detail routes get a **RangePicker** (presets 1D/3D/1W/1M/3M + custom; max range from HELLO retention per domain, shown honestly). RANGE mode freezes live merge for that view and shows a RANGE chip with a "back to live" action.
14. **Sessions on chart**: 4-session model rendered client-side from HELLO (`SYDNEY 21:00–00:00 UTC, ASIA 00:00–07:00, LONDON 07:00–13:00, NEW_YORK 13:00–21:00`); killzone chip in the strip driven by the `KILLZONE_UPDATE` event (added by backend sub-slice P3-0 — NO killzone event exists in the P1-built contract; name-agnostic — render whatever the server sends).
15. **Axis-R verdicts** (Flow delta module + summary chip), computed client-side per timeframe from the DELTA payload: skip if `window_fill_pct < 0.5` (render "—"); low-signal if `|delta| < floor[tf]` or `|returns_points| < 2.0` (render muted "·"); else `sign(delta) == sign(returns_points)` → `✓ REWARDED` else `✗ UNREW (BUY|SELL)` (side = delta's sign). Floors: `{5m:150, 10m:200, 15m:250, 30m:300, 1h:400, 4h:800, 8h:800}`. These constants live in ONE file `features/flow/axisR.ts`.
16. **Auth in-sprint**: port the login gate (passphrase → `login` action on a one-shot socket → HMAC session token → `booksmart-auth.<token>` subprotocol on the live socket; token in memory + sessionStorage; auth-failure routes to login, never storm-retries; LoginScreen maps `rate_limited` to the STATIC message "Too many attempts. Wait before retrying." — NO countdown is shown, the built P1 reply carries no retry-after field; `VITE_USE_MOCK=true` bypasses). Logout (drop token, close sockets, → login) in Settings.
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
26. **Number/price formatting** from HELLO (`price_decimals`, `tick_size`) via `products/format.ts` (`fmtPrice`, `fmtDelta`). `fmtDelta` has TWO forms: **compact** (`≥1000 → 1.24k`, one decimal) used in CHIPS, BADGES, and peek stats; **full** (always-signed, thousands separators) used in TABLE CELLS and kv values — per the mockup (strip chip `+1.24k` vs table `+1,240`). No hardcoded tick sizes anywhere in `src/` (the v1 `GC_TICK_SIZE = 0.1` bug class).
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

### 2.1.1 Route table (D3 — exhaustive; plan governs)

`/{product}/{chart|flow|orderflow|structure|options|intel|settings}`. Detail routes are EXACTLY these six:
`/{product}/flow/delta`, `/{product}/flow/svi` (P5); `/{product}/structure/profile`, `/{product}/structure/reactions` (P7); `/{product}/options/uoa`, `/{product}/options/hedging` (P8).
ALL other modules (regime, cob, session-cvd, key-levels, session-ranges, gex, 0dte, health, briefs, signals) have NO detail route — ModuleCard renders no expand button for them (the built ModuleCard hides expand when `detailTo` is absent; the mockup's expand buttons/toasts on those modules were v3 affordance sketches — plan governs). `/dev/kitchen-sink` and `/dev/golden` are DEV-only (registered only when `import.meta.env.DEV`, excluded from the prod bundle). Unknown product/section → redirect `/gc/chart`.

### 2.2 Data flow

```
WS (per product) ──worker (decode msgpack/json, off-main-thread)──▶ ConnectionManager
  ├─ broadcast events ─▶ domain stores (zustand, latest-state) ─▶ module components (subscribe selectors)
  ├─ TRADE / PRICE_TICK hot path ─▶ ChartController.applyTrade()/applyPriceTick()   # refs, NO React state
  └─ REPLY {reqId} ─▶ rpc.ts pending-promise resolution
ConnectionManager: one full connection for the active product
  + topic-limited connections: watchlist (PRICE_TICK per enabled product), peek (PRICE_TICK, DELTA, SVI for the sibling)
```

**Multi-product keying (hardening council):** `ConnectionManager` owns sockets keyed by `ProductId` and NEVER mutates wire payloads. `PRICE_TICK` carries NO instrument key — per-product routing can never be inferred from a payload; every decoded frame is tagged with the owning socket's `ProductId` in the manager's dispatch metadata ONLY (the contract payload stays byte-identical). The `DataSource` seam therefore takes the product explicitly:

```ts
interface DataSource {
  subscribe<T>(product: ProductId, eventType: ContractEventType, cb: (payload: T) => void): Unsubscribe;
  request<T>(product: ProductId, action: string, params?: Record<string, unknown>): Promise<T>;
  replaceTopics(product: ProductId, topics: readonly ContractEventType[]): Promise<readonly ContractEventType[]>;
  connectionState(product: ProductId): ConnectionSnapshot;
}
```

Active-view hooks pass the active product explicitly; ProductSwitcher subscribes once per enabled product; PeekDock subscribes to the peer product. Nested payload fields cross the seam typed `unknown` and pass phase-owned runtime guards (§4.8 nested-schema enforcement) — guard failure renders the phase's "—" null-state, never a coerced 0.

Reconnect: exponential backoff + jitter (port `backoff.ts`); on auth-failure → login (no retry storm); on reconnect the server replays latest-state + ring buffers (existing behavior) and the client re-issues its `subscribe` set and re-hydrates history-dependent views via their normal queries.

### 2.2.1 Topic matrix (`subscribe` REPLACES the set on every route change)

| connection / route | topics |
|---|---|
| base (all routes, active product) | `TRADE, PRICE_TICK, DELTA, SVI, OPTIONS_LADDER, KILLZONE_UPDATE` |
| + `/chart` | `LIQUIDITY_KEY_LEVEL, LIQUIDITY_MARKER, COB_SNAPSHOT, LARGE_TRADE, LARGE_TRADE_FT, LEVEL_REACTION, ABSORPTION, SWEEP, SIGNAL_CREATED, SIGNAL_UPDATED, VOLUME_PROFILE` |
| + `/flow` | `COB_SNAPSHOT, REGIME_UPDATE, SVI_ALERT, LIQUIDITY_MARKER` |
| + `/orderflow` | `ABSORPTION, SWEEP, LARGE_TRADE, LARGE_TRADE_FT, LIQUIDITY_MARKER, LEVEL_REACTION` |
| + `/structure` | `LIQUIDITY_KEY_LEVEL, VOLUME_PROFILE, LEVEL_REACTION, COB_SNAPSHOT` |
| + `/options` | `UOA` |
| + `/intel` | `MARKET_BRIEF, SIGNAL_CREATED, SIGNAL_UPDATED` |
| watchlist connections | `[PRICE_TICK]` |
| peek connection | `[PRICE_TICK, DELTA, SVI]` |

`REPLY`/`HELLO`/`OPTIONS_STATUS`/`UOA_STATUS` bypass filtering server-side (§4.2). UOA is subscribed ONLY on `/options` — this is what acceptance §6.2's "chart-only view receives no UOA frames" asserts. `DEPTH_SNAPSHOT` is subscribed NOWHERE in v2 (no consuming surface).

### 2.3 Time context

`useTimeContext(domain)` per detail view: `{mode:'LIVE'} | {mode:'RANGE', start, end}`. LIVE = store subscription. RANGE sends `get_history` with top-level `before = endEpoch`, `since = startEpoch`, and the domain cap; page older with `before = oldest raw wire epoch` until an empty page or five pages; if five non-empty pages are consumed, render a warn Badge `TRUNCATED TO 5 PAGES`; never read `cursor`, `next_cursor`, or `truncated` from the reply (those fields do not exist — §4.4). Results render statically. Module bodies (dashboard grid) are ALWAYS live; only detail routes offer RANGE.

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
  applyPriceTick(t: {price: number, timestamp: number}): void // hot path — BBO price; never mutates OHLC beyond the existing close-follow rules; schedules ONE rAF draw
  applyTrade(t: Trade): void                        // hot path — volume/side/`trade_id` dedup; price per the P4a tick-watchdog rule
  getVisibleRange(): VisibleRange                   // relative marker sizing + scroll-back detector read path
  setHistoryState(s: 'idle'|'loading'|'start'|'error'): void // drives #histpill / boundary affordances
  setOverlay(kind: OverlayKind, data: unknown): void// latest-state per overlay
  setOverlayEnabled(kind: OverlayKind, on: boolean, settings: OverlaySettings): void
  setCursorMode(m: 'cross'|'pointer'): void
  setWheelMode(m: 'zoom'|'pan'): void
  setTextScale(s: 'xs'|'s'|'m'|'l'|'xl'): void
  applyTheme(t: ThemeTokens): void                  // re-reads tokens, schedules redraw — never rebuilds
  onVisibleRangeChange(cb): Unsubscribe             // drives relative marker sizing + scroll-back paging
  scrollToTs(tsEpoch: number): boolean              // centers the view on the bar containing ts; false if outside buffer (P6 Locate)
  flashAt(tsEpoch: number): void                    // one-shot accent vline + 12px fading ring, 1.2s, drawn in-pass
  jumpToLive(): void                                // re-applies viewLive() (return-to-live chip, §4.9)
  destroy(): void                                   // unhook listeners/observers, cancel scheduled rAF
}
```
Bar type (r2): `MinuteBar = {time, open, high, low, close, volume, bidVolume, askVolume}`. Naming is LOCKED to `scrollToTs`/`flashAt` (used verbatim by P4a/P6 — no `centerOnEpoch`/`flashEpoch` aliases).
React integration: `useChartController(ref)` creates/destroys; `useChartData(controller)` wires store/WS → controller calls. StrictMode-safe (idempotent create/destroy — v1 double-subscribe lesson). Internal state (buffers, view, scales, overlay data) lives in the class, not React. Engine internals per D22: the ported mockup renderer lives in `features/chart/engine/`; the controller owns it and overlays register draw functions into its single pass.

### 2.6 Port list (adapt, don't copy blindly; `client/` origins deleted in P11)

| source | v2 destination | Adaptation |
|---|---|---|
| `services/data-source/ws.worker.ts`, `wsWorkerProtocol.ts` | `services/ws/worker.ts`, `protocol.ts` | topic `subscribe` action; HELLO passthrough |
| reconnect/backoff logic inside `client/src/services/data-source/WebSocketDataSource.ts` (no standalone util exists — header comment line 42) | `services/ws/backoff.ts` | extract the backoff/jitter math into a pure module |
| `services/data-source/login.ts` | `services/auth/login.ts` | verbatim behavior |
| `services/data-source/DataSource.ts` seam | `services/datasource/` | extend to the product-keyed interface (§2.2): `subscribe`/`request`/`replaceTopics`/`connectionState` all take `product: ProductId` |
| mockup `<script>` chart renderer (`docs/frontend-v2-mockup.html` — `draw()`, `state.view`, wheel/crosshair/axes/gutter) | `features/chart/engine/` | typed port (D22): ChartEngine class + overlay draw functions; ADD rAF-coalesced dirty-flag scheduling; marker size modes (D10) |
| `services/mocks/*` generators | `services/mock/fixtures/` | regenerate shapes from `ws_contract.json`; add new events + history |
| `types/events.ts` | `types/events.ts` | regenerated against §4; VPIN/LIQUIDITY_DYNAMICS types do NOT return |

---

## §3 Design system (visual contract)

### 3.0 Spec-doc authority map (`docs/frontend-spec/*` are v1-era transcriptions kept for port reference)

STILL AUTHORITATIVE: `historical-backfill-plan.md` (per §4.9); `data-contracts.md` §History-actions + RegimeUpdate; `components.md` §11 (Regime Monitor / live updates); `calculations.md` §Regime-cell-classification + §Large-trade-3×-threshold.
EVERYTHING ELSE in that folder — `design-system.md` tokens/rules (the v1 #1A1B1E set, radius 10px, "no backdrop-filter" — the v2 strip uses `blur(6px)`), `layout.md` (the v1 sidebar app), `open-questions.md` Decisions 1/2/9/10/11 (the LWC hybrid that D22 forbids), `components.md` §1–§10/§13–§15, `data-contracts.md` event shapes (stale: DELTA 6 TFs, LiquidityMarker INCREASE/DECREASE, hedging score 0–1 unsigned) — describes the SCRAPPED v1 client and is superseded by this plan §3 + the mockup + `ws_contract.json` + `serializers.py`. Never resolve a conflict in the old docs' favor. `calculations.md` absorption-bubble sizing (12–40px) is v1 — D10's [6, 22] clamp governs all v2 chart marks.

**Authority order (hardening council r2, highest first):** built P0/P1 + `ws_contract.json` → locked decisions (§1) → mockup (chart/flow/shell/shared geometry) → phase-owned P6–P9 body blueprints → nonconflicting `frontend-spec/*` content-semantics → legacy `client/` for listed ports only.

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

**Built-component API constraints (r2 — P5–P9 bind to these, not idealized APIs):** Badge variants are ONLY bull/bear/neut (warn = a phase CSS class on a neutral Badge); `DataTable` headers are noninteractive — sorting UI lives OUTSIDE the table (external Seg/select at the call-site); `Gauge` is unipolar 0..1 (signed values use the already-pinned `(1+v)/2` adapter); `ModuleCard` collapse retains its grid span; rail icons are the built **15px** (supersedes §3.5's "18px" parenthetical).

### 3.4 Micro-chart kit (`components/micro/`) — plain canvas, DPR-aware (`useCanvasSize`), tokens via getComputedStyle, re-render on theme change

`Sparkline` (1.5px line + endpoint dot + area gradient fade) · `Gauge` (5px track + fill, label row) · `DepthBar` (two-tone flex with 2px surface gap) · `Histogram` (VP: horizontal volume bars + POC/VA markers) · `LadderBars` (GEX: signed horizontal bars around zero axis, wall + zero-γ annotations). All marks: thin, recessive grids, text in ink tokens never series colors.

### 3.5 Icons

lucide-react, stroke 1.6, size 15px (rail 18px): chart=`candlestick-chart`(or the mockup's hand path), flow=`activity`, orderflow=`zap`, structure=`layers`, options=`pie-chart`, intel=`sparkles`, settings=`settings-2`, theme=`sun`/`moon`, expand=`maximize-2`, collapse=`minus`/`plus`, overlay=`sliders-horizontal`, crosshair=`crosshair`, pointer=`mouse-pointer-2`, peek move=`chevrons-up-down`, close=`x`.
Rail label strings verbatim from the mockup: **CHART, FLOW, EVENTS, STRUCT, OPTIONS, INTEL** (the orderflow/structure labels are ABBREVIATED; section slugs stay `orderflow`/`structure`).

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

**Wire shape:** broadcast events are FLAT — `{eventType, ...fields}`; the "Payload fields (data)" column below lists field NAMES only, there is no `data` wrapper (HELLO alone nests under `data` — §4.1). `KILLZONE_UPDATE {ts, name}` is added post-P1 by backend sub-slice P3-0 (§5; `name` = `KillzoneScheduler.get_current_session()`, a bare session string — no multiplier/active/window fields exist, see P3-0 reality reconciliation).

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

Request: `{"action":"get_history","reqId":"…","domain":"…","root":"GC","before":<epoch_s>,"since":<epoch_s|null>,"limit":1000,"params":{}}` — options-keyed families use top-level `symbol` or `underlying` instead of `root` (D-H3).
Reply: `{"eventType":"REPLY","reqId":"…","ok":true,"data":{"instrument":"<resolved key>","rows":[…]}}`. There is NO `cursor`, `next_cursor`, or `truncated` field. Rows ascending by ts; page older with `before = oldest raw wire epoch`; an empty `rows` page is terminal. Default limit 1000, cap 5000 (`options_strikes` cap 2500, `params.dte` REQUIRED there, `params.band_pct` default 0.05); `params` is only for domain-specific filters (delta timeframes, options-strike DTE/band). **History rows use the SAME field names as the live event serializers** (one render path client-side; rows are persisted SUBSETS — some live-only fields are absent, e.g. delta returns/fill — the contract file is normative). Auth-gated; DB via `asyncio.to_thread`/async session per existing patterns.

**Paging reconciliation (2026-07-12):** for PAGED history the count-based `before`/`since` contract locked in `docs/frontend-spec/historical-backfill-plan.md` (D-H2; mirrored in data-contracts.md "History actions") is authoritative — **the request/reply sketch above now reflects it (the original keyset `cursor`/`next_cursor` sketch is retired; hardening council 2026-07-12 pm)** — a paged request returns the `limit` newest rows strictly before `before` (default now), ascending by ts; the client pages older with `before = oldest raw wire epoch` (never chart-buffer-shifted times); `since` is an optional lower bound for the chart's windowed overlay fan-out; pages never split a same-timestamp row group; an empty page means end-of-history.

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

**RangePicker retention mapping (D13 — domain → HELLO `retention_days` key):** `bars`-fed views (`get_bars`), `daily_bars` → `bars` (null = unlimited); `volume_profile` → `volume_profile` (null); `delta`, `session_cvd` → `delta` (30); `svi`, `svi_alerts` → `svi` (30); `absorption`, `sweeps`, `flow_absorption`, `large_trades`, `large_trade_fts`, `liquidity_levels`, `liquidity_markers`, `liquidity_regimes`, `market_briefs` → `events` (365); `hedging`, `options_snapshots` → `hedging` (365); `uoa` → `uoa` (365); `level_reactions` → `level_reactions` (730); `signal_events` → `signal_events` (730); `options_strikes` → `options_strikes` (90); `coverage` → no picker.

Existing actions unchanged: `get_bars` (chart paging — gains an ADDITIVE optional `before` form in sub-slice P4a-0; legacy `end`/`limit` form byte-identical), `get_large_trades` (deprecated in favor of domain, kept), `list_briefs/get_brief`, `list_signal_sessions/list_signals/get_signal`, `generate_brief`.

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
**ILLUSTRATIVE ONLY** — the checked-in `frontend/contract/ws_contract.json` (P1-built) is normative and ALREADY DIFFERS from this sketch (e.g. `history.delta` = `[timestamp, instrument, timeframe, delta, buy_volume, sell_volume, imbalance, delta_rate, trade_count]` — no returns/fill fields, a persisted SUBSET of the live DELTA row). Always bind to the file; vitest (P2+) validates all mock fixtures against it. P3-0 appends `KILLZONE_UPDATE` to the events section.

**Nested-schema enforcement (hardening council r2):** the contract test asserts top-level event/domain key-sets only; consumed **nested** fields (inside `HELLO.data.product`, `DELTA.timeframes`, `OPTIONS_LADDER.buckets`, `COB_SNAPSHOT.bins/balance/regime`, `VOLUME_PROFILE.hvns/prior_day`) enter typed as `unknown` and pass **phase-owned runtime guards** (exact nested fields per each phase's pinned binding block); absent object / missing key / wrong scalar type → `null` → the phase's "—" null-state; **no `any`, no null→0 coercion**. Fixtures for every consumed nested shape include: missing nested object, missing key, null, wrong scalar type, empty array, unknown extra key.

### 4.9 Historical initial-load & scrollback

**Authoritative spec: `docs/frontend-spec/historical-backfill-plan.md`** — for the initial-load window, scroll-back pagination of bars + overlays + panels, and the return-to-live control. **Where this sprint plan and that document differ on history semantics, that document wins.** Its per-domain actions map onto §4.4's generic `get_history` domains — the transport surface (one dispatcher) stays per §4.4; the history SEMANTICS come from the backfill plan. The v2-native shape:
- **Initial load (backfill D-H4):** the chart opens AT the live edge with a ~24h historical window already loaded behind it (`HISTORY_INITIAL_HOURS = 24`) — never empty, never fully zoomed out; panels with persisted history hydrate their window on first open (backfill Phase D). Hydrates are pull-only request/reply gated on connected status (D-H1 — never a push-on-connect burst), land as ONE bulk store merge per domain (D-H5 — never re-published through the live subscribe path), and dedup by stable identity against live + warm-start replay (D-H9 — the stable identity fields land in backend sub-slice **P8-0**; the live UOA `event_id` differs from the history-derived id, so until P8-0 dedup is source-local only).
- **Scroll-back (backfill D-H2/D-H6):** count-based `before`/`since` paging per the §4.4 reconciliation note; cursors from raw wire epochs; overlay fan-out passes `since =` the bar page's oldest epoch so overlays cover exactly the bar span; prepends preserve the time-based visible range; fetch ceiling `HISTORY_MAX_LOOKBACK_HOURS = 168` with per-domain retention as the honest floor; empty page = end-of-history, detector disarms at that boundary.
- **Return-to-live (backfill Phase C3):** ~~floating "⟲ LIVE" chip shown only while the visible right edge is off the newest bar~~ **AMENDED by U1 (UI polish sprint, ruling R2), 2026-08-11.** The chip is superseded by a permanent control bar at the bottom of the chart, `#chartctl`, reading left to right `-  +  <  >  ↻`: zoom out, zoom in, older, newer, return to live. The zoom pair moved here from the top toolbar in the same change. The bar is ALWAYS visible; the live button (still `#jumplive`, still toggled imperatively by the engine) is the only member that changes state, and `.on` now means "off the live edge, so this does something" rather than "visible at all". Clicking it still snaps back to the live edge. Unchanged: the top-left boundary pill reads "loading older data…" while a page is in flight, then "start of history" at the oldest boundary. Mockup: `#jumplive` / `#histpill`.
- **Instrument keying is server-side per family (backfill D-H3):** futures-tape domains resolve the front month from `root` per requested window; `hedging` keys on the options-analytics `symbol`; `uoa` filters on `underlying` (its `symbol` column is the individual option contract).
- **Explicit history EXCLUSIONS (backfill §6, part of the contract):** regime (live-only — RM-1 persistence is optional/operator-only), depth/COB heatmap, econ calendar, and the CVD panel claim NO history. **The GEX overlay/ladder is also history-EXCLUDED** (hardening council): `options_snapshots` cannot reproduce `OPTIONS_LADDER.buckets` or DTE-scoped ladder rows — the GEX ladder is LIVE-only; only the hedging SCORE history (`hedging` domain) is historical. On chart scroll-back the GEX overlay remains the latest live snapshot drawn across the viewport, labeled `CURRENT SNAPSHOT`; it is never represented as historically contemporaneous.

---

## §5 Phases

Order: P0 → P1 → P2 → **P3-0** → P3 → P4a (**4a-0 backend first**) → P4b → P5 → P6 → P7 → **P8-0** → P8 → P9 → P10 → P11. One commit per phase minimum (P1/P4 may be 2–3 slice commits). Every phase ends: gates green → main-agent review → deterministic path-scoped commit. P3-0, P4a-0 and P8-0 are small ADDITIVE backend sub-slices (P1's conventions: pure addition, existing serializers/messages byte-identical, market-hours gating, EventBus only, baseline-diff backend gate per §0.2) sequenced before the frontend phases that consume them.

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
*Pre-work (committed with this phase):* append to `.gitignore`: `!docs/frontend-v2-sprint-plan.md`, `!docs/frontend-v2-mockup.html`, `!docs/frontend-v2-sprint-state.md`, `!docs/archive/frontend-v2-run-report.md`; create `docs/frontend-v2-sprint-state.md` if absent (current phase, last commit, no pending fixes) and `git add` all four (`docs/*` is gitignored — these files are otherwise UNTRACKED, and reviewers/resume sessions depend on them from P2 onward; P10 merely verifies the whitelist).
Port per §2.6: worker/protocol/codec/backoff, `rpc.ts` (reqId promises, 15s timeout, typed errors), `ConnectionManager` (product-keyed sockets per §2.2 — active + watchlist + peek; topic sets per §2.2.1; status store), `auth/` (login one-shot socket, session storage, subprotocol array built fresh per connect — never mutate a shared array (v1 bug)), `AuthGate` + `LoginScreen` (exact auth-error map: `invalid_passphrase` → "Incorrect passphrase."; `rate_limited` → "Too many attempts. Wait before retrying." — STATIC message, no countdown, the built reply carries no retry-after field; connection failure → "Could not reach the server. Check your connection."; anything else → "Login failed. Please try again."; mock bypass). `MockDataSource` + orchestrator + fixture generators for EVERY event type and history domain in `ws_contract.json` (seeded PRNG, GC-realistic values; ES/NQ variants); mock latency 30–80ms. `settingsSync.ts` (D17). vitest: reconnect/backoff, auth-failure routing, rpc timeout, subscription re-issue on reconnect, contract validation of all fixtures.
Pinned (hardening council):
- **Mock product enablement:** `VITE_USE_MOCK=true` overrides the registry: NQ becomes `enabled:true` (MockDataSource-backed full + peek connections; ES stays `enabled:false` to exercise the OFFLINE tile). Peek data for the NQ view (sibling ES) is served by the mock orchestrator regardless of ES enablement. `VITE_MOCK_DEMO_MODE` adds scripted drama only (v1 semantics carried).
- **Mock action inventory** (`MockDataSource.request` throws on anything else — v1 behavior kept): `login`, `subscribe`, `get_hello`, `get_history` (all 22 domains honoring `before`/`since`/`limit`, deterministic seeded pages, empty page = end; reply `{instrument, rows}` — no cursor/next_cursor/truncated), `get_bars` (legacy `end`/`limit` form; `before` form once P4a-0 lands), `get_large_trades`, `get_settings`/`set_settings` (localStorage-backed), `list_briefs`, `get_brief`, `list_signal_sessions`, `list_signals`, `get_signal`, `generate_brief`. Fixtures MUST include degraded variants: OPTIONS_LADDER with an absent bucket + `zero_gamma` null outside all/0dte + components incl. `oi_shift_score`; REGIME_UPDATE with null rungs; COB balance nulls; UOA_STATUS degraded; OPTIONS_STATUS disconnected; DELTA with `returns_points` null.
- **Wire shape rule:** broadcast events are FLAT (`{eventType, ...fields}`); HELLO alone nests under `data` (`{eventType:"HELLO", data:{product, server}}`) — the worker unwraps `.data` for HELLO only. REPLY = `{eventType:"REPLY", reqId, ok, data|error}`. `types/events.ts` is generated from `ws_contract.json` + `serializers.py`, never from data-contracts.md.
- **DELTA types** (`types/events.ts`): `DELTA.timeframes` has EXACTLY the 7 keys `5m|10m|15m|30m|1h|4h|8h`, each `{delta:int, buy_volume:int, sell_volume:int, imbalance:number, delta_rate:number, trade_count:int, returns_points:number|null, returns_pct:number|null, window_fill_pct:number, window_seconds:int}` (tracker.py:107 TIMEFRAMES / :316 row keys; `signal_horizon` is stripped by the serializer). data-contracts.md's 6-TF DeltaUpdate is stale — do not use.
- **settingsSync (D17):** `ui.v1` blob = `{theme, ui(textScale), chartSettings, overlaySettings, peek, collapse}`; auth/connection slices excluded. Order: persist-middleware localStorage hydrate → first render → on login `get_settings` → server value REPLACES local state (server wins at hydrate) → thereafter every store change debounced 1s into one `set_settings {entries:{"ui.v1": blob}}` (last-writer wins). Mock mode: localStorage only, no settings actions.
- **rpc route-change abort:** route change aborts the view's pending history pages — rpc keeps reqId→view tags; late REPLYs whose view unmounted are dropped. ≤5 pages per hydrate (§2.3) enforced in `useTimeContext`.
*Gate:* lint/test/build; `VITE_USE_MOCK=true` boots to shell (headless check).
*Commit:* `Frontend v2 P2: connection layer, auth gate, mock data source`

**P3-0 — Backend sub-slice: KILLZONE_UPDATE broadcast `[S — additive, P1 conventions]`**
Broadcast `KILLZONE_UPDATE {ts, name}` from a NEW ~30s market-hours-gated loop reading **`KillzoneScheduler.get_current_session() -> str`** (the REAL API — returns a bare session string `SYDNEY|ASIA|LONDON|NEW_YORK`; mirror the existing `session_monitor()` loop at `main.py:~4582`, emit on change + heartbeat via `event_bus.publish_sync`); replay class latest-only; add to `VALID_TOPICS`, `ws_contract.json` events, a serializer field/size test (§4.7 conventions), and a mock fixture (the P2 orchestrator gains the event, cycling the session by wall-clock UTC). Pure addition — existing serializers/messages byte-identical; EventBus only, no NATS from the WS layer. Consumed by P3's killzone chip and P5's SessionCvd killzone stat (D14).
**⚑ Reality reconciliation (2026-07-13, orchestrator-arbitrated — operator away, Fable conserved to the 100% council; logged in run report):** the plan's earlier `{start_utc, end_utc, multiplier, active}` fields and the `get_current_killzone()` method DO NOT EXIST in the codebase — the killzone-slot machinery (multipliers, activation, off-periods) was **removed**; the scheduler now models 4 continuous 24h sessions (always active). So the event is `{ts, name}` only: the session window already ships statically in HELLO's `sessions` array (§4.1), and there is no `active` flag (a session is always current). Option A of the P3-0 STOP report. Operator may override on return.
*Gate:* backend baseline-diff per §0.2 (no NEW pytest failures vs the pre-P1 captured baseline, `--continue-on-collection-errors`) + ruff clean; `graphify update .`
*Commit:* `Frontend v2 P3-0: KILLZONE_UPDATE broadcast`

**P3 — Shell `[M]`**
TopBar (ProductSwitcher w/ live quotes + OFFLINE tiles; HedgingStrip w/ DTE dropdown consuming OPTIONS_LADDER buckets — score bar centered at 0, direction badge, regime + Γ, walls, zero-γ; a DTE with no bucket in the latest payload renders "—" and the strip always shows the snapshot's asof age; StatusDot; NY/CAT clocks via Intl) · Rail (6 sections, INTEL label, active state D7) · PeekDock (D5: full spec incl. session CVD value, hide ×, position toggle, settings sync) · SettingsPopover (theme/accent/tint/up-down/peek) · SettingsPage (D18) · text scales (D11 UI + chart attribute) · Toast.
Pinned (hardening council):
- **Killzone chip (D14):** k="KZ", value = `KILLZONE_UPDATE.name` (the current session — ALWAYS present; the earlier `active=false` hide-rule is DROPPED — no such field exists, sessions are continuous 24h, see P3-0 reality reconciliation); appended as the LAST chip before the `.live` indicator in EVERY section summary strip; standard Chip styling. Render "—" only until the first `KILLZONE_UPDATE` arrives. Fed by P3-0.
- **Δ% (switcher tiles + peek):** Δ% = `(last − prior_daily_close) / prior_daily_close × 100`. `prior_daily_close` = close of the newest `get_history daily_bars` row whose time is strictly before the current trading day (day boundary = 21:00 UTC, HELLO SYDNEY open); fetch `{limit:3}` at connect + on day-roll, over each product's own connection (peek sibling uses the peek connection). Render price with "—" for Δ% until available. Tile flicker = the value update itself (mockup has no animation class) — no CSS animation.
- **HedgingStrip:** asof age = a fourth `.hp-mini` after ZERO-Γ (b = age "12s"/"3m", span = "ASOF"; re-render 1s; > 15 min → value in `var(--warn)`). DTE select values map `wk`→`weekly`, `mo`→`monthly` (mockup options are all/0dte/1dte/wk/mo; bucket keys are all/0dte/1dte/weekly/monthly). Score bar per mockup `setHedging()`: fill from center (left = `s<0 ? 50−|s|·50% : 50%`; width = `|s|·50%`; bg bear/bull by sign); score text = `(s>0?"+":"−")+|s|.toFixed(2)` (U+2212 minus). Direction rendered VERBATIM (`STRONG_BEARISH/BEARISH/NEUTRAL/BULLISH/STRONG_BULLISH` — engine.py:852-861); badge class: contains BULL→bull, BEAR→bear, else neut. Missing selected bucket → empty bar + every field "—". Bucket hedging score is SIGNED [−1,+1] (engine clamp) — data-contracts.md's 0–1 HedgingPressureUpdate is stale.
- **PeekDock:** sparkline = sibling `full_session_cvd` ring buffer (sample ≤1/10s from sibling DELTA, cap 120 points) via micro Sparkline, color auto; CVD stat = compact `fmtDelta(full_session_cvd)`; SVI chip = sibling `flow_regime` through the P5 regime render map (short form, e.g. DRIFT↑). Non-confirmation cue rule: track each product's session high/low from PRICE_TICK since the 21:00 UTC boundary; if the sibling made a new session high within the last 5 min and the active product's session high is older than 15 min → "{SIB} new session high — {ACT} not confirming" (mirror for lows); otherwise the cue element is hidden.
- **StatusDot states:** connected → `var(--bull)` + mockup glow ring (3px 18%); connecting/reconnecting → `var(--warn)`; disconnected or auth-failed → `var(--bear)`; no animation (one-shot rule). `title`: "Feed connected · WS live" / "Reconnecting…" / "Disconnected".
- **SettingsPage (D18):** single column, max-width 520px, stacked `.mod` cards in order APPEARANCE / CHART DEFAULTS / PEEK / SESSION / DIAGNOSTICS. CHART DEFAULTS exposes the ACTIVE product's `chartSettings`: timeframe Seg (5M–1D), type, cursor mode, wheel mode, chart text size — the same slice the toolbar writes. DIAGNOSTICS: per-connection WS state, current topic set, last HELLO as `<pre>` mono 10px, app version = `__APP_VERSION__` (vite define from package.json).
- **Clocks:** NY = HH:MM:SS (en-GB, America/New_York, hour12:false) bold 11.5px; second line "NY · HH:MM CAT" (Africa/Harare); 1s interval; layout per mockup `#clock`.
- **UI text scale (D11 r2):** 90/100/110 = P3 converts the P0-built UI-chrome `font-size` declarations from px to `rem` against an explicit root — 100% == the exact current pixel sizes (appearance-identical); `zoom`/CSS transforms/container scaling FORBIDDEN; chart canvas text untouched (chart-attribute path). ⚑ FLAGGED FOR OPERATOR (see D11).
- **CSS transcription scope:** P3 transcribes the mockup `<style>` SHELL block (`#topbar`…`#rail`, `.prod`, `#hedging`, `.hp-*`, `#clock`, `.stat-dot`, `.iconbtn`) and the `#peek` block verbatim into `shell/*.css`; `.pop`/`.seg`/`.swatches` are already P0 components — reuse, do not duplicate.
*Gate:* lint/test/build; headless screenshot procedure: 16 screenshots (topbar+rail / settings popover / peek / login) × {dark, light} × {gold, ice, violet, slate} at 1440×900; comparison = structural DOM assertions (element presence, computed token values) + reviewer eyeball vs mockup; pixel-diff advisory only (fonts legitimately differ); zero console errors HARD.
*Commit:* `Frontend v2 P3: shell — top bar, rail, peek dock, settings`

**P4a — Chart core: custom engine `[XL — 4 slices (4a-0 backend), perf-gated]`**
4a-0 **backend sub-slice (additive, P1 conventions + baseline-diff backend gate)** — the built backend has NO transport for 1-min bar scroll-back (`get_bars` supports only the legacy `end`/`limit` window, server.py:984-1007, and no `bars` domain exists in `get_history`): `get_bars` gains an optional `before` param (epoch s) — returns `limit` newest 1-min bars strictly before it per D-H2, front month resolved over `[before − limit·60, before]`; legacy `end`/`limit` form byte-identical. pytest: strictly-before assertion, weekend-gap page non-empty, cap 5000; gate = no NEW failures vs the pre-P1 baseline + ruff clean; `graphify update .`. Mock `get_bars` honors `before` deterministically (terminating pages). Overlay scroll-back fan-out uses the EXISTING `get_history` domains with `before`/`since` — a `get_large_trades` range form is NOT needed.
4a-1 engine port (`features/chart/engine/`, D22): typed port of the mockup `<script>` renderer — `view={off,cnt}` index-based viewport, single immediate-mode draw pass (DPR-aware; tokens via getComputedStyle per draw; session shading bands; recessive grid + right price gutter; NY-time axis via Intl; candles/line + gradient fill; crosshair w/ dashed lines + axis time/price chips; level-label gutter w/ collision push; last-price chip), rAF-coalesced dirty-flag scheduling ADDED (the mockup redraws synchronously per event — production coalesces to ≤1 draw per frame), wheel zoom/pan (D12), ResizeObserver + theme-attribute redraw, StrictMode-idempotent create/destroy. 4a-2 `ChartController` (§2.5) + data plumbing: `aggregate.ts` (1-min → 5M/15M/1H/4H buckets, boundary dedup; 1D = `get_history daily_bars` pages + a developing last candle aggregated from today's 1-min buffer), `useChartHistory` (initial load: the chart opens AT the live edge with a ~24h historical window already behind it — never empty, never fully zoomed out — per §4.9; scroll-back paging per the §4.9 backfill contract: count-based `before` pages when the visible range nears buffer start, ≤5000/page, cursors from raw wire epochs, prepend preserves the visible range — `view.off` shift, trivial under the index-based viewport, empty page = start of history), live tick apply w/ monotonic dedup + BBO-gate concepts ported from v1 `usePriceFeed` (read it line-by-line first), session shading from HELLO. 4a-3 toolbar (TF, type, cursor modes incl. both crosshair lines + axis time/price chips, wheel modes D12), OHLC readout, return-to-live + boundary affordances (floating "⟲ LIVE" chip shown only while the visible right edge is off the newest bar — click snaps back to the live edge; top-left boundary pill "loading older data…" while a page is in flight → "start of history" at the oldest boundary; mockup `#jumplive`/`#histpill`).
Pinned (hardening council):
- **Initial view** = port of mockup `viewLive()`: `view.cnt = max(30, round(n·0.6))` over the AGGREGATED buffer of the active TF (24h seed ⇒ 5M:173, 15M:58, 1H:14→clamped 30…), `view.off = n − cnt`. Re-applied on TF/product switch and by `#jumplive`/`jumpToLive()`.
- **Session shading** = maximal runs of consecutive VISIBLE bars whose UTC time falls in one HELLO session (SYDNEY 21:00–00:00 spans midnight). Shade bands with even session index (SYDNEY=0, ASIA=1, LONDON=2, NEW_YORK=3) using `mix(ink-mid, 0.045)` full-height to `H−padB`; label = session name at `bandStartX+6, y=12`, 8.5px mono ink-low (mockup `draw()` port). Recomputed per draw from the visible slice.
- **aggregate.ts:** bucket = `floor(unix_epoch / tf_seconds)`; bar time = bucket start. 1D: `get_history daily_bars {limit:120}` (rows ascending; bar time = the `time` field, midnight-UTC epoch; date-keyed paging; camelCase `bidVolume`/`askVolume`); developing candle aggregates today's 1-min buffer where today starts at 21:00 UTC (HELLO SYDNEY open): o = first open ≥ boundary, h/l running extremes, c last close, v Σvolume. Toolbar TF order: 5M 15M 1H 4H 1D (1D appended — mockup lacks it; plan governs).
- **Live tick apply:** TRADE `exchange_timestamp` is an ISO string — parsed to epoch ms ONCE in the worker; dedup = `trade_id` ring (last 4096) + non-decreasing `exchange_timestamp` guard; PRICE_TICK never contributes volume (BBO frames carry no trade). Price precedence (r2): a valid PRICE_TICK is **primary price for 5s** (each tick resets the watchdog) — during it TRADE contributes volume/side/dedup but NOT price; after 5s of tick silence TRADE.price drives OHLC (`applyPriceTick`/`applyTrade`, §2.5). A **product-change generation token** clears buffers/dedup/watchdog and discards late old-generation replies. v1 reference: `client/src/features/chart/hooks/usePriceFeed.ts` (read line-by-line first).
- **Scroll-back trigger (one executable rule):** left-edge detector: `view.off ≤ 200` aggregated bars → ONE `get_bars {before: oldestRawBarEpoch, limit:1500}` (single in-flight); disarm at empty page ("start of history") or the 168h ceiling; `#histpill` "loading older data…" while in flight; re-arm on TF/product switch. Cursors from raw wire epochs only (D-H2).
- **y-range** = [min visible lows, max visible highs] ∪ (GEX overlay enabled ? {call wall, put wall} : ∅), padded ×1.0005/×0.9995 — port verbatim. No other overlay extends the range. If real walls visibly crush the pane, STOP and log for Fable-max arbitration (do not improvise clamping). ⚑ 2026-07-18 chart-view fixes (operator order): SUPERSEDED — y-range fits visible candles only (+4% range pad); NO overlay extends it; off-range levels hidden.
- **Gutter constants:** `gut = 136` in every engine computation; the DOM gutter div stays `width:128px` (mockup values — do not reconcile them).
- **OHLC readout:** values colored bull/bear by hovered-else-last bar `c≥o` (mockup `setOhlc`); VOL uncolored; "—" before first bar.
*Perf gate (hard):* render-count probe test — 500 mock TRADEs cause ZERO React re-renders of ChartPage subtree AND schedule ≤1 engine draw per rAF frame (controller + scheduler spies).
*Gate:* lint/test/build + perf test; golden-frame procedure (executable): (1) run the mockup's `genSeries("GC","5m")` + `levelsFor` once in node, check the output in as `frontend/src/test/fixtures/mockup-golden.json`; (2) DEV-only route `/dev/golden` mounts ChartPage with that fixture injected (no WS); (3) headless shots 1440×900 dark+light; (4) assertions: candle count identical, y-axis label values identical, level-chip stack order + y positions within ±2px of the mockup's DOM gutter, last-price chip y ±2px, session bands present, zero console errors. Pixel-diff advisory only (fonts differ).
*Commit(s):* `Frontend v2 P4a-0/1/2/3: get_bars before-form, custom chart engine, controller + history paging, toolbar`

**P4b — Chart overlays + overlay settings `[L]`**
Overlay draw functions (registered into the engine's single draw pass — D22; a second synced canvas is FORBIDDEN) for: key levels (line + right-edge TWO-LINE gutter label per mockup `.lvl` — price on top line (`.p`), desc below (`.d`), right-aligned, NOT a single `{price} · {desc}` line; composition table pinned below; collision push = 24px spacing (`lastY−y<24 → y=lastY−24`), clamp top 16 / bottom `H−padB−10` — mockup gutter loop verbatim ⚑ 2026-07-18: walk keeps 24px spacing; adds 22px price-chip exclusion band; top/bottom overflow culls (no edge pile-up); .lvl bg 94%.), COB blocks (dedup vs key levels within ε ticks, D9), large trades (size modes D10, side colors, size label above the marker when `volume ≥ 3 × event.threshold` — calculations.md rule, supersedes the mock's absolute 150; 2px surface ring), stack/pull triangles (D9; default lookback 30 min, max 50 marks, both gear-configurable), GEX walls + zero-γ (walls = 1px dashed [6,4] accent @0.8α; zero-γ = 1px dashed [2,3] ink-mid @0.8α — mockup `hline` calls verbatim; DTE scope), event+signal pins (types per gear; glyph map LOCKED: absorption = square, sweep = diamond, level reaction = flag-triangle, signal = circle in signal-direction color; signal pins activate in P9). Relative marker sizing recomputes on visible-range change AND on data update, rAF-throttled (wired to `ChartController.onVisibleRangeChange`). OverlayPopover: master toggles + per-overlay gear popovers (per-gear inventory pinned below) + CHART TEXT seg (XS–XL) + SCROLL WHEEL seg; all persisted per product (`overlaySettings` slice).
Pinned (hardening council):
- **Key-level composition table** (the wire has NO `sources`/`level_type`/`naked`/`block_flag`/`score` fields — LIQUIDITY_KEY_LEVEL emits exactly `price_zone, zone_width_ticks, avg_volume, role, event_type, persistence_pct, distance_ticks` + bucket bounds): key-level set = (a) structural from live VOLUME_PROFILE: POC("POC"), VAH("VAH · VALUE EDGE"), VAL("VAL"), session_high/low("SESSION HIGH/LOW"), prior_day poc/vah/val("PD POC"…); (b) PDH/PDL = prior `daily_bars` row high/low; WEEKLY HIGH/LOW = extremes of the last 5 daily rows; (c) liquidity zones from LIQUIDITY_KEY_LEVEL: desc "LIQ {ROLE} · {persistence_pct}%", class support→sup, resistance→res, contested→new `.lvl.con {border-right-color:var(--warn)}`; (d) a COB block within ε=3 ticks of any level merges INTO it appending "+RESTING · BLK" (this IS the D9 dedup output) and is not drawn separately; (e) append "· NAKED" when a LEVEL_REACTION within 1 tick has `naked=true` (latest wins). Structural class: sup if price < last else res, per draw. Display cap 12 lines nearest view mid (label-density gear). ⚑ 2026-07-18: liq desc = "{pct}%" only; 0% never renders; ≥50% floor + nearest-{6|3} liq cap at clustered/minimal (density ALL = uncapped); global 12-line cap removed.
- **D10 relative formula:** relative radius = `clamp(22·sqrt(volume / maxSameKindInView), 6, 22)`; static = gear px (default 8).
- **Stack/pull:** marks render at `x = W−gut−116`, `y = price_level` (mockup port). ONE mark per tick-rounded price: newest within the lookback wins; ≤50 rendered newest-first. Triangle up/bull when `event_type=STACKING`, down/bear when `PULLING` (the REAL vocabulary — dynamics.py:255; data-contracts' INCREASE/DECREASE is stale); any other event_type ignored. Label = signed `volume_delta` compact ("+640"), (FS−1)px, right-aligned at x−4.
- **Pins:** colors: absorption square + sweep diamond = side color (BUY→bull, SELL→bear); level-reaction flag-triangle = `var(--warn)`; signal circle = direction color (locked). Coordinates = (event ts x, `price_level`/`level_price` y); default static 8px, D10 modes per type; ring buffer 250/type. NO hover tooltips on any canvas mark in v2.0 — crosshair only (components.md §15 tooltip manager is v1-legacy, do not port).
- **Per-gear inventory:** Key levels {label density ALL/CLUSTERED(12)/MINIMAL(6); show liquidity zones bool; show structural bool}; COB {min block size (default 0), dedup ε ticks (default 3)}; Large trades {min print size (0), size mode rel/static + static px (8), FT badges bool}; Stack/pull {lookback min (30), max marks (50), at-key-level only (off)}; GEX {DTE: FOLLOW HEADER|all|0dte|1dte|weekly|monthly; show zero-γ bool}; Sessions {per-session checkboxes SYDNEY/ASIA/LONDON/NY}; Pins {absorption/sweeps/reactions/signals checkboxes + size mode}. Persisted per product in `overlaySettings` keyed `{product}.{overlay}`. Popover = mockup `#ovPop` rows verbatim (order + labels) + CHART TEXT + SCROLL WHEEL segs.
- **COB blocks draw** (post ε-dedup, source COB_SNAPSHOT.blocks `{price,size,side,age_s}`): right-aligned bar at y=price, `w=min(90, size/8)`, h=5px, ink-mid @0.5α; gutter chip class `cob`, desc "RESTING {size}" (mockup port).
- **GEX history exclusion (§4.9):** on scroll-back the GEX overlay stays the latest live snapshot drawn across the viewport, labeled `CURRENT SNAPSHOT` — `options_snapshots` cannot reproduce DTE buckets/ladder rows; never render it as historically contemporaneous.
*Gate:* lint/test/build; headless: toggle every overlay on/off, switch themes + accents + text sizes, zoom/pan both wheel modes — zero errors; screenshot compare against mockup chart page.
*Commit:* `Frontend v2 P4b: overlay suite + per-overlay settings`

**P5 — Flow `[M]`**
SummaryStrip chips (Δ chip = the **30m** timeframe's delta + its axis-R verdict; SVI regime; regime headline = the shortest non-null rung's `tf · price · vol` from REGIME_UPDATE, e.g. `5m · DRIFT_UP · ELEVATED`; book balance) · DeltaModule (7-TF table w/ axis-R verdicts per D15) · SviModule (regime badge, 3 pressure gauges, kv stats, bucket fill; regime render map LOCKED: `TRENDING_LONG/SHORT`→"TRENDING↑/↓" bull/bear badge, `DRIFT_LONG/SHORT`→"DRIFT↑/↓" bull/bear, `ABSORBING`→warn, `CHOPPY`/`NEUTRAL`→neutral, `WARMING_UP`→muted) · RegimeModule (fed by REGIME_UPDATE; two orthogonal per-TF axes — Price signed `TRENDING_UP/DRIFT_UP/BALANCED/DRIFT_DOWN/TRENDING_DOWN`, Vol unsigned `QUIET/ELEVATED/EXPANDED`; 9 fixed rungs 5m→24h; `null` renders the `·` placeholder, never coerced to 0 or BALANCED/QUIET; header summary = shortest non-null rung; changed-cell one-shot highlight fade; default expanded, collapse persists) · CobModule (DepthBar, marker rows w/ at-key-level tags, near-BBO gauge) · SessionCvdModule (Sparkline of `full_session_cvd`; killzone stat from `killzone_cvd` — §4.3 extension fields, never the legacy `session_cvd`). Detail routes for delta (`/flow/delta` — LIVE/RANGE split pinned below) and svi (`/flow/svi`: `svi` + `svi_alerts`). History per §4.9: Delta/Svi surfaces hydrate their window on first open (backfill Phase D); RegimeModule and the session-CVD surface are live-only (explicit exclusions, backfill §6).
Pinned (hardening council):
- **Module anchors (mockup, DOM order):** DeltaModule=`#m-delta` span7 "CUMULATIVE DELTA"; SviModule=`#m-svi` span5 "SVI · FLOW REGIME"; RegimeModule=`#m-regime` span5 "REGIME MONITOR"; CobModule=`#m-cob` span7 "ORDER BOOK · COB"; SessionCvdModule=`#m-cvd` span12 "SESSION CVD". Transcribe the mockup `#m-regime` CSS block (`.rgp-*`, `.rgv-*`, `.rg-null`) verbatim.
- **/flow/delta LIVE/RANGE split** (history delta rows carry ONLY the persisted subset `timestamp/instrument/timeframe/delta/buy_volume/sell_volume/imbalance/delta_rate/trade_count` — NO returns_points/window_fill_pct, so NO axis-R in range mode; CVD history is excluded by §4.9): LIVE mode = the module's 7-TF table + a large session-CVD canvas (live ring). RANGE mode (RangePicker maxDays 30): TF Seg selects one timeframe; table columns TS/Δ/RATE/M/IMB/TRADES only (never render returns/fill/axis-R columns in range mode); above it a cumulative-Σdelta line (client cumsum of the selected TF's rows) on a plain canvas labeled "CUMULATIVE Δ (range)" — explicitly NOT session CVD.
- **Delta header badge** from the 30m row: delta ≥ +300 (D15 floor) → "BUYERS PAYING" bull; ≤ −300 → "SELLERS PAYING" bear; else "BALANCED" neut; `window_fill_pct<0.5` → "WARMING UP" neut.
- **Delta table:** columns TF/Δ/RATE/M/RET PTS/FILL/AXIS R (mockup thead verbatim); 7 rows 5m…8h (the DELTA TF set). Δ = always-signed thousands-separated int (fmtDelta FULL form, D26); RATE/M = signed int; RET PTS = `returns_points` signed 1dp, "·" when null; FILL = `round(window_fill_pct·100)`%; AXIS R per D15 (✓ REWARDED / ✗ UNREW (BUY|SELL) / muted · / —).
- **Strip chips:** Δ = fmtDelta-compact(30m delta) + short verdict {REWARDED:"✓R" up, UNREW:"✗U" dn, low-signal:"·", skip:"—"}; SVI = short regime (render-map word + arrow) + signed pressure 2dp; REGIME = "{tf} · {price} · {vol}" shortest non-null rung; BOOK = "{round(bid_pct·100)}/{100−…} {regime.state}" (COB `balance.bid_pct` is a 0–1 FRACTION; null → "—"). goto targets = m-delta/m-svi/m-regime/m-cob.
- **SviModule:** pressure gauges: value=`(1+p)/2`, color = p≥0 ? bull : bear, valueLabel = signed 2dp (reproduces the mockup's +0.31 → 65%; the built Gauge is unsigned 0..1). BUCKET row: label "BUCKET VOL", gauge value = `window_fill_pct` (accent), valueLabel "{bucket_volume} · {round(window_fill_pct·100)}%" — there is NO 500-target field on the wire; do not fabricate one. kv: RUN LENGTH=`run_length`, FLIP RATE=`sign_flip_rate` 2dp, PERSIST LAG-1=`persistence_lag1` 2dp, DIVERGENCE = `pressure_price_divergence===true` ? "DIVERGING" warn : "NONE" muted.
- **SessionCvdModule kv:** (a) "KILLZONE · {name}" (name from KILLZONE_UPDATE per P3-0; always a session — "KILLZONE · —" only before the first event, never an "inactive" state), value = `killzone_cvd` compact signed; (b) "PRIOR SESSION" = `full_session_cvd` captured client-side at the last HELLO session-boundary crossing, held in the flow store; "—" until one rollover has been observed this app session (NO wire source exists for it). Sparkline = `full_session_cvd` ring (sample ≤1/10s, cap 360) color auto; header badge = current `full_session_cvd` compact.
- **RegimeModule:** cell classes per mockup CSS (`rgp-tu/td/du/dd/bal`, `rgv-q/e/x`, `rg-null`); EXPANDED = `var(--bear)` (mockup `.rgv-x` — there is no `--critical` token in v2); changed-cell one-shot highlight = 10% background (price → side color, vol → warn/bear) fading 1s (components.md §11 Live updates).
- **CobModule:** header badge "{regime.state} {confidence 2dp}". DepthBar bidPct = `balance.bid_pct·100` (null → "book empty" EmptyState row). Labels "BID {pct}% · {Σbins.bid compact}" / "{Σbins.ask compact} · {pct}% ASK" (totals = client sums over bins — not on the wire). Marker rows = 4 newest LIQUIDITY_MARKERs: Badge by event_type, price, "{side} · size {size_bucket} · {volume_delta signed}", tag "AT KEY LEVEL" only when `at_key_level` (no level NAME exists — render none), right age (<60s "Ns", else "Nm Ss"). NEAR-BBO gauge = `near_bid_pct·100`.
*Gate:* lint/test/build; mock-mode headless: strip chips update live, collapse persists across reload, detail range queries render.
*Commit:* `Frontend v2 P5: flow dashboard + delta/svi detail`

**P6 — Orderflow `[M]`**
TapePage: virtualized event tape (@tanstack/react-virtual; merged stream of ABSORPTION, SWEEP, LARGE_TRADE(+FT), LIQUIDITY_MARKER, LEVEL_REACTION; newest-top; filter row pinned below — the word *severity* is DROPPED, no tape event carries a severity field; sticky). Each row: ts, type badge, price, size, key fields per the normalization table below, **Locate** → navigates `/chart?t=<ts>` (ChartPage reads the param, scrolls to that ts and flashes a marker; if ts is older than the loaded buffer it pages history backward — max 5 `get_bars` pages, then toast "outside loaded range"). Stat tiles: formulas pinned below — computed from `get_history` over the visible range (default: today since 21:00 UTC). RangePicker for the whole page (history mode replaces the live tape). History per §4.9: the tape hydrates its historical window on first open (backfill Phase D — absorption, sweeps, large trades(+FT), liquidity markers, level reactions; merged by event time, deduped by stable identity against live + warm-start replay).
Pinned (hardening council):
- **TapeEvent normalization table** (six wire shapes → one row model; these ids are the D-H9 dedup identities across live + hydrate + replay): ABSORPTION {ts:`timestamp`, px:`price_level`, size:`volume`, id:`timestamp+price_level+side`, fields "ABSORB {side} · {volume} @ {px} · impact {price_impact}"}; SWEEP same shape with SWEEP; LARGE_TRADE {ts:`ts`, px:`price`, size:`volume`, id:`trade_id`, "{side} {volume} @ {price} (≥{threshold})", row bold when `volume ≥ 3×threshold`}; LARGE_TRADE_FT {ts:`ts`, px:—, size:`volume_total`, id:`originating_trade_id+stage`, "FT {stage} · {side} {volume_total} (from #{originating_trade_id})"}; LIQUIDITY_MARKER {ts:`timestamp`, px:`price_level`, size:`|volume_delta|`, id:`timestamp+price_level+event_type`, "{event_type} {side} · Δ{volume_delta} · {size_bucket}" + " · AT LEVEL" when `at_key_level`}; LEVEL_REACTION {ts:`ts`, px:`level_price`, size:—, id:`ts+level_price+state`, "{kind} {tier} · {prev_state}→{state}" + outcome + NAKED tags}. Badges: trades/absorption/sweeps side color; markers bull=STACKING bear=PULLING; reactions neut, terminal outcome S1→bull S2→bear. Sort newest-first by ts epoch.
- **Filter row (single sticky row):** type multi-chips (6 types) · side Seg ALL/BUY/SELL · MIN SIZE numeric input (applies to `volume` / `volume_total` / `|volume_delta|`; size-less events always pass).
- **Stat tiles (3, span-4 row above the tape):** HELD/BROKEN = LEVEL_REACTION terminal outcomes — HELD=count(S1_CONFIRMED), BROKEN=count(S2_CONFIRMED), tile "{held}/{broken} · {held/(held+broken)}%" (S3–S6 excluded); FT FIRE RATE = distinct `originating_trade_id` in `large_trade_fts` ÷ count(`large_trades`) as %; EVENTS/SESSION = tape event count ÷ HELLO sessions intersecting the range. Sources: the `get_history` domains over the visible range.
- **Layout top→bottom:** SummaryStrip (title ORDERFLOW; chips EV/HR (rolling 1h count), FT RATE, HELD%, LAST LT (age of last LARGE_TRADE); live dot) → stat tile row → sticky filter row → virtualized list (28px rows, newest-top, @tanstack/react-virtual). Locate = crosshair icon button per row. (The mockup page is an explicit placeholder — this layout is the plan's to pin.)
- **Locate flash:** ChartPage on `?t=`: `controller.scrollToTs(t)` centers the bar; flash = `flashAt(t)` — 1px accent vertical line + 12px accent ring at the bar close fading over 1.2s (one-shot). Outside buffer → ≤5 `get_bars` before-pages then toast "outside loaded range".
- ⚠️ **SUPERSEDED 2026-09-08: the tape row is now SIX COLUMNS plus Locate, so the `fields` strings in the normalization table above no longer describe what ships.** Operator ruling, taken from options I wrote, so the design is mine and the ratification is theirs (D298). Row and header are one CSS grid, `TIME | EVENT | SIDE | PRICE | SIZE | DETAIL | Locate`, and the header sits outside the scroll region so it survives an empty tape. `TapeEvent.fields` is renamed `detail` and carries only what the five columns did not take: no normalizer repeats time, side, price, or size in prose. Per-kind detail strings and the reasons they are what they are: `frontend/src/features/orderflow/tapeEvent.ts`. The LIQUIDITY_MARKER delta keeps its sign in DETAIL because the SIZE column shows `Math.abs(volume_delta)` for the MIN SIZE filter, so without it nothing on the row separates liquidity added from pulled.
  **Severity stays dropped**, which confirms rather than changes the pin in the paragraph above: no severity column, no new doctrine, and the 3x bold rule plus the badge colours remain the only intensity signals.
  🔑 **What made the old row read as messy was not the content, it was `.tp-badge` being auto-width** against labels from 6 characters (ABSORB) to 18 (LOADING_AGGRESSIVE), which put PRICE and SIZE at a different x on every row. A fixed 136px EVENT track sized from the longest label is the fix, and header and row share one `grid-template-columns` so the two cannot drift. Red `7154594e`, green `84adba18`; seven mutants applied and all seven killed.
*Gate:* standard + virtualization perf sanity (5k mock rows scroll smoothly, no console warnings).
*Commit:* `Frontend v2 P6: orderflow tape + stats`

**P7 — Structure `[M]`**
KeyLevelsModule (DataTable — column set pinned below; external sort control at call-site (§3.3 API constraints); NO row action in v2.0 — levels are permanently visible on the chart overlay and time-locate is meaningless for a price level) · VolumeProfileModule (Histogram bins from the PERSISTED snapshot's `price_buckets` via `get_history volume_profile` — the LIVE event has NO bins array; live kv from the 30s VOLUME_PROFILE event; composition pinned below; detail = day browser) · LevelReactionsModule (live state-machine list per tracked level + outcome badges — vocabularies pinned below; detail = ranged S1–S6 outcome stats by tier from `level_reactions`) · SessionRangesModule (session hi/lo/range table from bars, client-computed — rule pinned below). History per §4.9: KeyLevels/LevelReactions hydrate their windows on first open (backfill Phase D); VolumeProfile seeds from the persisted snapshot (full-snapshot read incl. per-bin buckets — backfill A4).
Pinned (hardening council):
- **KeyLevels columns** (the wire has no `level_type`/`sources`/`score`/`block flag`/`naked` fields — see P4b composition note): PRICE(`price_zone`) / ROLE(Badge: support bull, resistance bear, contested warn) / EVENT(`event_type`) / REST VOL(`avg_volume` — this IS the resting size) / PERSIST(`persistence_pct`%) / DIST(`distance_ticks`) / WIDTH(`zone_width_ticks`) / AGE(now−`timestamp`, the D-H9 history field) / BLK(✓ when a COB_SNAPSHOT block lies within ε=3 ticks — client cross-ref) / NAKED(✓ when a LEVEL_REACTION within 1 tick has `naked=true`). Sorting = call-site via an EXTERNAL Seg/select control above the table (cycles asc/desc on the chosen numeric) — the P0 `DataTable` headers are noninteractive (no built-in or header-click sort; §3.3 API constraints).
- **VolumeProfileModule:** histogram bins = newest `get_history volume_profile` row's `price_buckets` (map `{price,volume}` → HistogramBin; hydrate on open, refresh every 5 min; label the snapshot date); POC/VAH/VAL markers + session hi/lo + `value_area_pct` + `prior_day` kv update from the LIVE 30s VOLUME_PROFILE event; `hvns` render as a small kv list (price · volume · delta). Header badge "VA {value_area_pct}%". No snapshot row → Histogram area shows EmptyState "no persisted profile yet" while the live kv still renders. Detail `/structure/profile` = day browser (date-keyed paging, limit 1 per step).
- **LevelReactions vocabularies** (level_reaction.py:43-52): live list = latest LEVEL_REACTION per `level_price`: "{price} · {kind} {tier}" + state Badge (TRACKING neut; APPROACH/TEST/REVERSAL_WATCH/BREAK_TEST warn) or terminal outcome Badge (S1_CONFIRMED bull "HELD", S2_CONFIRMED bear "BROKEN", S3_CONFIRMED warn "TRAP", S4_BALANCE neut, S5_WATCH neut, S6_PHANTOM muted) + NAKED tag. Tiers A/B/C. Detail `/structure/reactions` = S1–S6 × tier A/B/C count matrix over the range (`level_reactions` domain, maxDays 730).
- **SessionRangesModule:** rows = the 4 HELLO sessions of the current trading day (SYDNEY window = [21:00 prev UTC day, 00:00)); HIGH/LOW = extremes of the shared 24h 1-min buffer within the window (partial coverage → "—"); RANGE = hi−lo points; STATUS = LIVE (accent dot) / CLOSED / UPCOMING (muted). Columns SESSION/HIGH/LOW/RANGE/STATUS. Live-only (no history).
- **Layout + strip** (mockup page is a placeholder — plan pins): modules KeyLevels `#m-levels` span7, VolumeProfile `#m-profile` span5, LevelReactions `#m-reactions` span7, SessionRanges `#m-ranges` span5 (DOM order as listed). Strip: title STRUCTURE; chips POC, VA "{val}–{vah}", NEAREST LVL "{price} · {dist}t", RANGE (current session); live dot. Detail routes: `/structure/profile` and `/structure/reactions` ONLY (other modules render no expand button — ModuleCard omits it without `detailTo`; route table §2.1.1).
*Gate:* standard.
*Commit:* `Frontend v2 P7: structure dashboard`

**P8-0 — Backend sub-slice: D-H9 stable live-event identity `[S — additive, P1 conventions]`**
The live UOA `event_id` differs from the history-derived id (D-H9) — cross-source dedup on raw `event_id` would collapse or duplicate rows. Add the stable identity fields to the **live UOA serializer** (and the live key-level / tape serializers per D-H9) so `live id == history-derived id`; the P6 tape + P8 UOA hydrates then dedup cross-source on that id. Update `ws_contract.json`, mock fixtures, and a serializer field test (§4.7 conventions). Pure addition — existing fields byte-identical (new identity fields only); EventBus only, no NATS from the WS layer. Until P8-0 lands, dedup is **source-local only** and must NOT be represented as cross-source no-duplicate. ⚑ FLAGGED FOR OPERATOR: adds a small additive backend slice P8-0 (D-H9 live-serializer identity), same pattern as P3-0/P4a-0; alternatively waive D-H9 and accept source-local-only dedup.
*Gate:* backend baseline-diff per §0.2 (no NEW pytest failures vs the pre-P1 captured baseline, `--continue-on-collection-errors`) + ruff clean; `graphify update .`
*Commit:* `Frontend v2 P8-0: D-H9 stable event-identity fields`

**P8 — Options `[M]`**
GexLadderModule (LadderBars per DTE tab from OPTIONS_LADDER buckets; walls + zero-γ annotated; basis + gex_basis + oi_coverage displayed) · HedgingDetailModule (score history sparkline via `get_history hedging`; component gauges rendered **dynamically from the payload's components object** — one gauge per key, label prettified from the key name; do NOT hardcode a component list, the engine's mix includes the revived `oi_shift_score`; regime + intensity) · UoaFeedModule (live UOA + ranged `uoa`; severity/dte/moneyness chips) · ZeroDteModule (0dte bucket focus: ladder + hedging + volume-preferred note) · HealthModule (snapshot age, feed status, spot source). **Degradation contract:** anything absent in payload renders "—" or an explanatory EmptyState (CBOE snapshot-grade for ES/NQ later: show `asof` age + basis prominently; never fabricate). History per §4.9: HedgingDetail + UoaFeed hydrate their windows on first open (backfill Phase D; hedging keyed on the options-analytics `symbol`, UOA on `underlying` — backfill D-H3).
Pinned (hardening council):
- **Module anchors/layout/strip** (mockup page is a placeholder — plan pins): GexLadder `#m-gex` span7 (Seg tabs ALL/0DTE/1DTE/WEEKLY/MONTHLY atop the body; LadderBars rows = `bucket.ladder.map(r → {strike:r.strike, value:r.gex})`, callWall/putWall = `bucket.call_wall?.strike`/`put_wall?.strike`, zeroGamma = `bucket.zero_gamma`; kv row NET GEX/GROSS/P/C/OI COV(top-level)/GEX BASIS/BASIS("—" — serializer emits null today)); HedgingDetail `#m-hedging` span5; UoaFeed `#m-uoa` span7; ZeroDte `#m-0dte` span5; Health `#m-health` span12. Strip: NET GEX (header-DTE bucket), ZERO-Γ, P/C, UOA·8H (count of UOA events last 8h), SNAP AGE. Missing bucket → every dependent element "—" (absent-key rule §4.3). Detail routes: `/options/uoa` (ranged UOA + RangePicker) and `/options/hedging` (ranged score history) ONLY.
- **GEX ladder is LIVE-only (§4.9 exclusion):** `get_history` cannot reproduce the per-DTE GEX ladder (`options_snapshots` has no bucket key or ladder shape) — only the hedging SCORE sparkline is historical. The ladder always renders the latest OPTIONS_LADDER payload.
- **HedgingDetail component gauges** (components are SIGNED [−1,1] — engine.py:890-899; the built Gauge is unsigned 0..1): for each numeric key in `bucket.hedging.components` → Gauge value=`(1+v)/2`, color = v≥0?bull:bear, label = key uppercased, underscores→spaces, trailing " SCORE" stripped, valueLabel = signed 2dp; NON-numeric component values render as kv text rows instead (never crash a numeric gauge). Iterate payload key order. Score history sparkline: seed via `get_history hedging {limit 300, symbol-keyed}`; live appends the ALL bucket's `hedging.score` per OPTIONS_LADDER event.
- **UoaFeed row:** ts · severity Badge (payload value verbatim; distinct values present form the filter set) · "{strike_display} {option_type} {dte}d" · `signal_type` · "{volume}/{open_interest} ({volume_oi_ratio}×)" · premium compact · bias Badge. Filter chips: severity (observed values), dte buckets 0 / ≤1 / ≤7 / >7, moneyness (payload values). Hydrate: `get_history uoa` (underlying-keyed — D-H3), dedup by the **P8-0 stable identity** (live id == history-derived id — NOT raw `event_id`, which differs across sources per D-H9); before P8-0, source-local dedup only. `UOA_STATUS.degraded=true` → warn banner atop the module listing `supported_signals`.
- **ZeroDte volume-preferred note:** when top-level `gex_basis ∈ {volume, volume_fallback}` render a warn chip "GEX weighted by VOLUME (low OI coverage)". Module body = 0dte bucket ladder + its hedging gauges + `pc_ratio` kv; absent 0dte bucket → EmptyState "no 0DTE chain today".
- **Health kv:** SNAP AGE = now − OPTIONS_LADDER.ts (1s tick); FEED = OPTIONS_STATUS connected/message; SPOT = ladder `spot`; SOURCE/PROVIDER = latest `get_history options_snapshots` row's `spot_source` + `provider` (hydrate `{limit:1}` on open; "—" when none — the live event has no spot_source field).
*Gate:* standard.
*Commit:* `Frontend v2 P8: options dashboard`

**P9 — Intel `[M]`**
BriefsReader (sources pinned below; `parseBrief.ts` tolerant 5-section split (PRIMARY HYPOTHESIS / ALTERNATIVE HYPOTHESES / KEY EVIDENCE / KEY LEVELS & TRIGGERS / ACTION WINDOW) falling back to raw markdown — NEVER throws) · SignalBoard (sessions → signals via existing actions; live SIGNAL_CREATED/UPDATED reducer pinned below; lifecycle timeline per signal from `signal_events`; card field set pinned below) · signal pins overlay wiring (P4b's pins consume the signal store).
Pinned (hardening council):
- **Signal card field set** = the `normalize_signal_full` reply (serializers.py:474-491) EXHAUSTIVELY: `entry_price` / `targets[{label,price,hit}]` / `stop_loss` / `confidence` / `status` / `bias_reasoning` (expandable "▸ View reasoning") / `ai_provider`+`ai_model` tags. "conviction" = `confidence`. The six-dimension vote view is NOT on the wire — omitted from v2.0 (the mockup placeholder chip is void).
- **Lifecycle reducer:** CONFIRMATION → status ACTIVE (from WAITING); INVALIDATION or STOP_HIT → INVALIDATED; TARGET_HIT → `targets[target_index].hit = true`, status = every target hit ? HIT : unchanged; unknown `update_type` → ignore + console.warn. Board columns ACTIVE+WAITING / HIT / INVALIDATED. Timeline per signal = `signal_events` domain rows (timestamp, update_type, target_index) as a vertical list, Check green for targets, X bear for stop.
- **BriefsReader sources:** initial list = `get_history market_briefs {limit 50}` (summaries `{id, created_at, brief_type, killzone}`, newest-first); content lazy per selection via `get_brief` (mock handler required); live MARKET_BRIEF prepends (bind camelCase `briefId`/`isWeekly` EXACTLY — do not rename) and auto-selects when the reader is on the newest; dedup `id==briefId`. `list_briefs` remains legacy-only, unused in v2. `parseBrief`: tolerant match of the five ALL-CAPS headings (allow ###/numbered/bold variants) → section cards; no match → raw react-markdown. NEVER throws.
- **Layout + strip** (mockup page is a placeholder — plan pins): BriefsReader `#m-briefs` span7 (left list pane 240px + reader pane), SignalBoard `#m-signals` span5. Strip: title INTEL; chips LATEST BRIEF (age + brief_type), ACTIVE (active signal count), LAST OUTCOME (most recent terminal signal status); live dot. No detail routes — the section IS the detail (route table §2.1.1).
*Gate:* standard + headless: briefs render, signal lifecycle updates live in mock.
*Commit:* `Frontend v2 P9: intel — briefs + signal board`

**P10 — Serving + deploy + security `[M]`**
`deploy/docker-compose.caddy.yml` (the ONLY compose file that defines caddy — `docker-compose{,.dev,.staging}.yml` do not) mounts `../frontend/dist:/srv/booksmart-ui:ro` (path relative to `deploy/`). `deploy/Caddyfile` becomes: `root * /srv/booksmart-ui`; `handle /ws/gc* { reverse_proxy booksmart:8765 }` (+ commented `/ws/es*`, `/ws/nq*` blocks); `handle { try_files {path} /index.html; file_server }`; TLS/domain lines unchanged (the current Caddyfile reverse-proxies EVERYTHING to booksmart:8765 — path scoping is new). `deploy.ps1`: SPA build step (`npm ci; if ($?) { npm run build }` in frontend/, PS 5.1-safe — no `&&`), abort before container restart on failure; add `frontend/dist/` to `.gitignore`. `.env.example`: `VITE_WS_URL`, `VITE_USE_MOCK` documented. `.gitignore`: VERIFY the P2-committed whitelist is intact (`!docs/frontend-v2-sprint-plan.md`, `!docs/frontend-v2-mockup.html`, `!docs/frontend-v2-sprint-state.md`, `!docs/archive/frontend-v2-run-report.md`). Run `/security-review` over the branch; findings triaged (fix or explicitly accept) before P11.
Pinned (hardening council r2):
- **Compose invocations:** `deploy.ps1` production/rollback compose calls use BOTH files: `-f docker-compose.yml -f deploy/docker-compose.caddy.yml`.
- **Atomic dist swap:** build into `frontend/dist.next`, then swap (`rm dist.rollback` → `mv dist dist.rollback` → `mv dist.next dist`); `-Rollback` restores `dist.rollback`.
- **Prod build env:** `VITE_USE_MOCK=false`, `VITE_MOCK_DEMO_MODE=false`, and `VITE_WS_URL` UNSET (same-origin `wss://{location.host}/ws/{product}`).
- **Caddy image pinned** to a specific immutable tag (record the resolved digest in the run report) — no floating `caddy:2`.
- **Caddyfile security headers + CSP:** `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Permissions-Policy: camera=(),microphone=(),geolocation=(),payment=()`, and CSP `default-src 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'; form-action 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self' ws: wss:`. BLOCKING/MAJOR security findings may not be accepted (§6.6).
*Gate:* `docker compose config` valid; built dist served locally via caddy container smoke: GET `/` over caddy returns the login screen (200, contains "BOOKSMART"); WS upgrade on `/ws/gc` returns 101.
*Commit:* `Frontend v2 P10: SPA serving via Caddy + deploy pipeline`

**P11 — Old client deletion + final sweep `[S]`** — terminal phase; the sprint ends on a clean, zero-residual delete of `client/`.
Delete the ENTIRE `client/` directory; purge EVERY `client/` reference repo-wide across operational/code files — README, `deploy/Caddyfile`, `docker-compose*`, `scripts/`, compose mounts, `.gitignore`, any `src/`/config (broaden beyond the earlier partial glob); README frontend section rewritten (dev: `npm run dev` + mock mode; prod: deploy.ps1). knip + full FE gate + full BE gate + headless full-app pass (all 6 sections, both themes, zero console errors). README frontend section content: dev = `cd frontend && npm run dev` (`VITE_USE_MOCK=true` for offline); prod = `scripts/deploy.ps1` (builds SPA + restarts caddy); WS endpoint `/ws/gc`; settings persist server-side (`ui.v1`). Then the **100% model council** (§0.2) over the whole branch diff; fixes applied; ALL gates re-run.
Pinned (hardening council r2):
- **Legacy-client gate script:** the single `rg "client/"` is replaced by a node gate `frontend/scripts/check-no-legacy-client.mjs` that ALSO catches `client\` (backslash), `./client`, `.\client`, `cd client` — case-insensitively; scans **tracked AND untracked** text files (prunes `.git`, `node_modules`, binaries); excludes `docs/**`, this plan's own §2.6 port-list prose, and `git show …:client/…` history refs; IO/parse errors are FAILURES; exit 1 on any hit.
- **Ruff precondition:** `PYTHONPATH=src python -m ruff check src scripts tests` must ALREADY exit zero at P11; the pre-existing F841 `shadow_orchestrator` is NOT baseline-diffed here — if present, STOP for a separately-authorized cleanup (P11 must not silently repair it).
- **Placeholder-body comparison scope:** for the four placeholder-body sections (orderflow/structure/options/intel), §6.8/P11 compares only the shared shell/dash/strip/grid/mod geometry to the mockup + the section BODY to the deterministic P6–P9 screenshots — never full-page vs the `.ph` placeholder.
*Gate:* everything green; **residual-`client/` gate (HARD) — a repo-wide search for `client/` references returns EMPTY**, and the phase does not pass until it does. Scope EXCLUDES: this plan's own §2.6 port-list / §0 / §0.4 descriptive and `git show …:client/…` git-history references, `.git/`, `node_modules/`, **and `docs/**` entirely** (historical spec/plan references stay intact — docs/frontend-spec/* and the backfill plan cite `client/src` paths pervasively; the gate can never return empty over docs). Gate command: `node frontend/scripts/check-no-legacy-client.mjs` (r2 — supersedes the earlier single `rg -n "client/"`; pattern/scope per the pinned block above) — must return clean over `src/`, `frontend/`, `scripts/`, `deploy/`, `docker-compose*`, README, `.gitignore`, configs. Final council verdicts recorded in the run report `docs/archive/frontend-v2-run-report.md`.
*Commit:* `Frontend v2 P11: retire legacy client, final sweep`
*Milestone:* **100% model council** (Fable max + GPT-5.6-sol xhigh, §0.2 — the single council) — reviews the whole branch; replaces the former GPT-5.5 + Opus 4.8-max verify.

---

## §5W2 — Wave 2 (P12–P15): signal-redesign surfaces (amended 2026-07-14; runs AFTER P11)

**Standing rules for every Wave-2 phase:** (1) runs only after P11 is committed and the phase's PREFLIGHT passes — preflights grep the MERGED BACKEND CODE, not the sheets; if a preflight fails, the phase is BLOCKED, not improvised (STOP + log, next Wave-2 phase may still run if independent). (2) The mockup does not show these surfaces → THIS PLAN is appearance authority; match the existing module/dash/strip idiom and both themes. (3) Backend sub-slices (P12-0/P13-0/P14-0) are additive-only in `websocket/{history_api.py,serializers.py,server.py}` + tests, exactly the P3-0/P4a-0/P8-0 pattern; zero behavioral change to existing events/domains; backend gate = zero net-new failures vs the captured baseline. (4) Every surface ships a designed EMPTY STATE naming its enable dependency (these tables fill only as the signal-redesign plans roll out). (5) Field names come from the four locked build sheets (`tasks/emission-gates-score-build-sheet.md`, `tasks/regime-transitions-build-sheet.md`, `tasks/mech-directive-build-sheet.md`, `tasks/archetype-construction-build-sheet.md`) — on any shape mismatch vs merged code, the MERGED CODE wins and the deviation is logged in the run report.

**P12 — Intel: SPECIALISTS tab `[M]`** — the state-of-the-specialists dashboard (operator ask 2026-07-14).
*Data exists TODAY* (`booksmart_data.staging_specialist_findings` + `staging_fusion_panels` + `staging_market_briefs` have been written hourly since the specialist runtime went live) — no dependency on Plans 1–4.
**P12-0 (backend sub-slice):** two new `get_history` domains — `specialist_findings` → `booksmart_data.staging_specialist_findings` (row fields: `generated_at, cycle_id, panel_id, specialist_key, bias, state, trajectory, confidence, one_line, primary_level, primary_level_role, degraded, failure_class, retry_count, latency_ms, provider, model`; `params.cycle_id` optional filter) and `fusion_panels` → `booksmart_data.staging_fusion_panels` (`generated_at, cycle_id, panel_id, alignment_score, dimensions_aligned, long_alignment_score, short_alignment_score, dominant_side, shared_level_weight, flow_vote` (JSON string passed through), `cycle_mode, cycle_complete`). Standard paging contract; retention mapping → `events` (365). Serializer size-tests per house pattern. No new WS event — the tab hydrates on open and refetches the newest cycle whenever a live `MARKET_BRIEF` arrives (briefs are written at the end of the same hourly cycle, so a new brief ⇒ a new panel exists).
**UI (route `/{product}/intel/specialists`, in-section tab strip INTEL | SPECIALISTS at the strip level; DetailRoute pattern from P5):**
1. **Panel Now** (`#m-panel-now`, span12, top): the CURRENT cycle as cards. One FLOW super-card containing SVI + CUM-DELTA sub-cells (mirrors the collinearity fold: two readings, ONE fused vote badge from `flow_vote.vote/direction/agreement`), then four dimension cards (BOOK-LIQUIDITY, VOLUME-PROFILE, LARGE-PRINTS, OPTIONS/GAMMA). Card = key name · bias glyph (▲ long / ▼ short / ● neutral, semantic colors) · `state` label · `confidence` as a 0–1 bar · `one_line` as truncated sub-text (full text on title/hover) · `primary_level` chip (`{price} {role}`) when present · DEGRADED badge (+ `failure_class`) that dims the card when `degraded`. Cards are read-only; no per-card routes.
2. **Fusion strip** (`#m-fusion`, span12, under Panel Now): `dominant_side` badge · `dimensions_aligned` as 6 pips (N filled) · a two-sided horizontal bar of `long_alignment_score` vs `short_alignment_score` · flow `agreement` label (COHERENT / INTERNAL_DISAGREE / INCONCLUSIVE / WARMING / EMERGING) · "co-located ×1.5" badge when `shared_level_weight > 1` · directive badge from the cycle's `staging_market_briefs` row (`directive_ok` ✓ / `directive_repaired` ⟳, brain `dimensions_aligned` vs `code_dimensions_aligned` shown as `LLM n / code n` — red when unequal).
3. **Cycle timeline** (`#m-panel-history`, span12): a heatmap — ROWS: FLOW, LIQ, VP, PRINTS, OPTIONS (the five fused dimensions), then a separator, then **FUSION** (`dominant_side`) and **DIRECTIVE** (the cycle brief's parsed bias, from the same `staging_market_briefs` row). COLUMNS: hourly cycles, newest right (default last 24; RANGE picker reuse pages older via `before`). CELL: bias color (long/short/neutral), opacity scaled by `confidence` (dimension rows) — degraded cells render hatched/dimmed. Clicking a column loads that cycle into Panel Now + Fusion strip (time-travel; ESC/live-dot returns to newest). **The point of this view: the FUSION row disagreeing with the DIRECTIVE row is the failure mode the signal redesign exists to catch (2026-07-08: machine rows flipped LONG while the directive stayed SHORT) — an operator reads it at a glance.** When Plan 3's `staging_mech_directives` table exists (preflight: table present), an additional **MECH** row renders (mech `bias` per cycle + a small ✕ on `match_bias == false` cells); until then the row is absent, not empty.
4. **Health tiles** (`#m-spec-health`, span12, bottom): per-specialist 24h aggregates computed CLIENT-side from the fetched findings — degrade %, avg `latency_ms`, max `retry_count`, provider/model tag. Tile idiom from P6 stats.
*Note:* this supersedes P9's "six-dimension vote view is NOT on the wire — omitted" at the PANEL level (per-cycle via P12-0 domains); the per-SIGNAL vote view remains out of scope.
*Preflight:* `staging_specialist_findings` and `staging_fusion_panels` tables exist and are non-empty (SELECT 1 via the domain handler test fixture path); P11 committed.
*Gate:* standard FE gate + headless: tab renders live cycle, timeline pages older, time-travel works, empty-state renders when domains return zero rows (fresh DB), zero console errors, both themes.
*Commit:* `Frontend v2 P12: intel specialists dashboard`

**P13 — Signal decision panel: "why emitted / why blocked" `[M]`**
*Consumes Plan 1's emission decision.* Every attempt (emitted or gated) carries `decision_json`; every emitted signal's payload carries `emission_decision` + `declared_confidence` (emission sheet §§1.1–1.5, B.3/B.4).
**P13-0 (backend sub-slice):** (a) new `get_history` domain `signal_attempts` → `booksmart_data.signal_attempts` (row fields: `created_at, outcome, signal_id, signal_type, confidence, failed_gate, veto_reason, bias_status, suppressed_duplicate, decision_json` (raw JSON string; client parses); `params.outcome` optional filter, e.g. `"GATED"`; retention mapping → `signal_events` (730)). (b) `normalize_signal_full` passes through THREE payload keys verbatim when present: `emission_decision`, `declared_confidence`, `placement_path` (the last one is P15's data — one serializer touch covers both phases). Additive; absent keys omitted.
**UI:** (1) the P9 signal card gains an expandable **"▸ Decision"** section rendering `emission_decision`: gates as PASS/FAIL/SKIP chips with reason codes (H1…B1; FAIL red), components as small signed horizontal bars (E1/E3/E4/P1/P2 + any populated reserved rows, value labels), `net` vs `floor` marker with the tier bands, final tier badge — plus `declared {declared_confidence}` beside the tier whenever it differs (the veto/code-owned distinction made visible). Renders nothing (no section) when the key is absent (pre-Plan-1 signals). (2) **Blocked attempts** — a collapsible list under the SignalBoard (`#m-gated`, default collapsed, badge = count in range): newest-first GATED attempts via the `signal_attempts` domain (`params.outcome="GATED"`), each row = time · side · `failed_gate` (primary reason) · net; expanding a row renders the same Decision panel from its parsed `decision_json`. Empty state: "no gated attempts — emission enforcement is not active yet (Plan 1 ships in shadow)".
*Preflight:* `grep -q "decision_json" src/booksmart/signals/attempts.py` AND `grep -q "OUTCOME_GATED\|emission_decision" src/booksmart/signals/emission.py src/booksmart/ai/orchestrator.py` (Plan 1 Commits B+D merged; shadow mode alone already populates the card section — the GATED list just stays empty until enforce).
*Gate:* standard + headless: card decision section renders from a fixture `emission_decision`, GATED list renders + expands, absent-key signals render unchanged (byte-identical card vs P9 fixtures).
*Commit:* `Frontend v2 P13: signal decision panel + gated attempts`

**P14 — Regime transitions ribbon (Flow) `[S]`**
*Consumes Plan 2's `regime_transitions` table + event.*
**P14-0 (backend sub-slice):** (a) new `get_history` domain `regime_transitions` → `booksmart_data.regime_transitions` (row fields: `created_at, axis, window, previous_label, new_label, kind, direction` (derive from `new_label` server-side or client-side — pick one, be consistent), `magnitude, vol_regime, window_fill_pct, confirmed_minutes, grade, conjunction_json, advisory_sent`; retention → `events`). (b) additive live broadcast `REGIME_TRANSITION` (topic `flow`): server subscribes the in-proc `RegimeTransition` event exactly as SVI_ALERT is bridged, serializer mirrors the row fields. Both additive; dark until Plan 2's detector enables.
**UI:** a horizontal time ribbon module (`#m-regime-transitions`, span12) directly under the Regime Monitor in Flow: markers on a 24h axis (RANGE reuse) — glyph by `kind` (ONSET ▲/▼ per direction · REVERSAL ⇄ · ESCALATION ↟ · FADE ↓ · FLAP_RESOLVE · · VOL_SHIFT ◆), color by `grade` (ALIGNED accent / WATCH amber / MUTE dim grey; non-conjunction kinds neutral), a small ✉ tick when `advisory_sent`. Hover/tooltip = the full story: `{previous_label} → {new_label} ({window}) · {magnitude:+.1f} pts · vol {vol_regime} · held {confirmed_minutes}m` + conjunction ✓/✗ triplet (C1 vol / C3 flow / C4 brief) for ONSET/REVERSAL. Live `REGIME_TRANSITION` frames append with the standard dedup guard. Empty state: "no confirmed transitions — the detector is dark until `AI_REGIME_TRANSITION_ENABLED` (Plan 2 rollout)".
*Preflight:* `regime_transitions` table exists (Plan 2 Commit B merged).
*Gate:* standard + headless: ribbon renders fixture transitions incl. one of each kind/grade, tooltip complete, live append dedups, empty state correct.
*Commit:* `Frontend v2 P14: regime transitions ribbon`

**P15 — Placement quality on the signal card (MFE/MAE) `[S]`**
*Consumes Plan 4's `placement_path` payload telemetry (archetype sheet §1.11); data reaches the card via P13-0's passthrough — no new domain.*
**UI:** the P9 signal card gains a **"Placement"** section when `placement_path` is present: state badge (`PENDING_ENTRY` / `ACTIVE` / `TERMINAL: {terminal_reason}`), activation price+time (or "entry never touched"), then a single horizontal excursion bar — stop ◄——— entry ———► farthest target, with MFE tick (green) and MAE tick (red) placed at their prices — and a numeric row: `MFE {mfe_points} pts ({mfe_points/planned_risk_points:.1f}R) · MAE {mae_points} pts · T1 capture {t1_reward/max(mfe,ε):.0%}` (guard zero denominators; R omitted when `planned_risk_points` absent). `target_crosses` render as small ✓ ticks on the bar. Absent key → no section (byte-identical vs P9). Recipe identity, when present in the decision JSON (P13), shows as a chip on the card header (`S3_TRAP_REVERSAL` etc.).
*Preflight:* `grep -q "placement_path" src/booksmart/signals/path_metrics.py` (Plan 4 Commit 3 merged).
*Gate:* standard + headless: fixture-driven all three states render, zero-risk guards hold, absent-key unchanged.
*Commit:* `Frontend v2 P15: signal placement telemetry`

---

## §6 Acceptance (§A — run after P11, before merge)

1. Mock-mode e2e (headless Chromium): login bypass, all 6 sections render live-updating data, chart overlays all toggle, product switch GC→ES(offline tile)→GC, peek on mock-NQ, settings persist across reload, ZERO console/pageerrors.
2. Live-GC smoke (requires running stack; may defer to deploy window like booksmart-data A.7): real login, HELLO received, chart streams ticks + history scroll-back, Flow/Orderflow populate, subscriptions verified (chart-only view receives no UOA frames, per the §2.2.1 topic matrix — assert via diagnostics panel).
3. Contract parity: `test_frontend_contract.py` (BE) + fixture-validation suite (FE) both green against the same `ws_contract.json` (BE measured as **no NEW failures vs the pre-P1 captured baseline** — the wider suite is NOT green: ~140 pre-existing failures + 8 collection errors; run with `--continue-on-collection-errors`).
4. Perf: P4a render-count gate re-run; tape 5k-row scroll sanity.
5. Payload: size tests green; live OPTIONS_LADDER frame logged < 256 KiB.
6. Security: `/security-review` findings closed or accepted; WS still 401s without token; Origin allowlist intact; no token in localStorage (sessionStorage/memory only).
7. Old-client eradication: `client/` directory fully removed; zero residual `client/` references repo-wide (P11 grep gate green — scope excludes this plan's descriptive/git-history refs, `.git/`, `node_modules/`, `docs/**`); `rg "VPIN|LIQUIDITY_DYNAMICS" frontend/src` empty; knip clean.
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
| R8 | Auth lockout UX (rate limiter) | LoginScreen maps `rate_limited` to a static message (NO countdown — the built reply carries no retry-after field, D16); no auto-retry |
| R9 | New WS loops adding load to the feed process | Loops are read-only snapshots at 10–30s cadence, market-hours gated; no per-tick work added |
| R10 | ES/NQ payload realities differ when CBOE lands (WP7b/7c) | Options section renders payload-driven fields with "—" fallbacks; zero_delta/vanna/charm slots render when fields appear (additive) |
| R11 | Wave-2 (P12–P15) shape drift: the four signal-redesign sheets may merge with field/table differences | Per-phase PREFLIGHT greps the MERGED code before building; merged code wins over sheet text (deviation logged); every surface no-ops/empty-states on absent keys so nothing breaks pre-rollout |

## §8 Files & env summary

**New env:** none server-side. Frontend: `VITE_WS_URL` (dev), `VITE_USE_MOCK`, `VITE_MOCK_DEMO_MODE` (carried).
**Backend files touched (P1 + additive sub-slices P3-0/P4a-0/P8-0):** `src/booksmart/websocket/{server.py,serializers.py,hello.py(new),history_api.py(new)}`, `src/booksmart/main.py` (loops + bus publishes; P3-0 adds the killzone loop), `alembic/versions/<next>_user_settings.py`, `tests/websocket/*` (P3-0: KILLZONE_UPDATE serializer + VALID_TOPICS; P4a-0: `get_bars` before-form; P8-0: D-H9 stable identity fields).
**Deploy files (P10):** `deploy/Caddyfile`, `deploy/docker-compose.caddy.yml` (the only caddy compose — dist mount), `scripts/deploy.ps1`, `.env.example`, `.gitignore` (whitelist lands in P2; P10 verifies + adds `frontend/dist/`).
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
| Specialists dashboard in Intel (state of the 6 specialists + fusion + directive divergence) | §5W2 P12 (+P12-0 domains) |
| Why-emitted / why-blocked signal panel + gated attempts | §5W2 P13 (+P13-0 domain/passthrough) |
| Regime transitions ribbon (REGIME WATCH surface) | §5W2 P14 (+P14-0 domain/broadcast) |
| Post-trade MFE/MAE placement telemetry on the signal card | §5W2 P15 (via P13-0 passthrough) |
| Token-efficient build (Sonnet/Haiku for mechanical) | §0.2 routing |

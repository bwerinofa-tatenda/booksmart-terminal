# Section 23 — React Application Structure

> **STATUS — LEGACY / OPTIONAL**
>
> The Python runtime is Telegram-first (see Section 1.5 and Section 28). The React dashboard is **not** started by `docker-compose up` and is **not** required for normal BookSmart operation. The `client/` source tree is preserved and can be run manually via `npm run dev` against an externally-started `WebSocketServer` (Section 22), but the runtime ships without it.
>
> Sections 23–26 (frontend Part VIII) describe the dashboard as it exists in source. The default frontend build at `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\client\src\App.tsx` defaults `VITE_USE_MOCK=true` so the React app comes up against a `MockDataSource` — a real WebSocket connection is opt-in via `VITE_USE_MOCK=false` + `VITE_WS_URL`.

> **Scope:** This section covers the frontend tech stack, `App.tsx` layout orchestration, the component hierarchy, the CSS custom-property design-token system, and the responsive drawer layout.

---

## 23.1 Tech Stack — React 19, TypeScript, Vite, Lightweight Charts v5, Zustand, Lucide

**Files:** `client/package.json`, `client/vite.config.ts`, `client/src/App.tsx`

| Library | Version | Role |
|---|---|---|
| React | 19 | UI framework — concurrent mode, `useTransition`, `useDeferredValue` available |
| TypeScript | 5 | Type safety across all components and service layers |
| Vite | 6 | Build tool and dev server — sub-second HMR, `VITE_*` env vars |
| Lightweight Charts v5 | 5.x | `createChart`, `addSeries`, `LineSeries` for the price and CVD charts |
| Zustand | 5 | Global state management — three slices: UI, Chart, UOA |
| Lucide React | latest | Icon set (`Menu`, `Moon`, `Sun`, `X`, etc.) |
| TailwindCSS | 4 | Utility classes — used selectively alongside CSS custom properties |

**Design Decision:** Lightweight Charts was chosen over `recharts` or `Victory` because it is purpose-built for financial time-series and handles high-frequency trade data (50+ price updates/second) without React re-render overhead. It renders to a `<canvas>` element outside React's reconciliation cycle, making it ideal for a live trading dashboard.

**Design Decision:** Zustand was chosen over Redux because the state tree is simple (three slices, no complex selectors), and Zustand's minimal boilerplate removes the action/reducer ceremony that would add noise without value.

---

## 23.2 `App.tsx` — Layout Orchestration, Data Source Selection, MockOrchestrator Dev Mode

**File:** `client/src/App.tsx`

`App.tsx` is the root component. It owns two critical responsibilities:

### Data Source Selection

```tsx
const dataSource = useMemo(() => {
  // VITE_USE_MOCK defaults to true. Real WebSocket path is opt-in: set
  // VITE_USE_MOCK=false AND provide VITE_WS_URL.
  const useMockRaw = import.meta.env.VITE_USE_MOCK;
  const useMock =
    useMockRaw === undefined ||
    (useMockRaw !== 'false' && useMockRaw !== '0');
  const wsUrl = import.meta.env.VITE_WS_URL;

  if (!useMock && wsUrl) {
    return new WebSocketDataSource(wsUrl, setConnectionStatus);
  }
  if (!useMock && !wsUrl) {
    console.warn('[App] VITE_USE_MOCK=false but VITE_WS_URL is not set — falling back to MockDataSource');
  }
  setConnectionStatus('connected');
  return new MockDataSource();
}, [setConnectionStatus]);
```

Two flags govern the data source: `VITE_USE_MOCK` (defaults to `true` — anything other than the strings `false` or `0` is treated as truthy) and `VITE_WS_URL` (the backend URL). A real `WebSocketDataSource` is only instantiated when both `VITE_USE_MOCK=false` and `VITE_WS_URL` are set; otherwise the mock path runs and `connectionStatus` is set to `connected` so the UI does not display a disconnected banner. This default-to-mock model lets the dashboard load without a backend, which is helpful given the Python runtime no longer starts a `WebSocketServer` by default. The `dataSource` instance is wrapped in `useMemo` to ensure it is created once for the lifetime of the app.

### MockOrchestrator Dev Mode

```tsx
useEffect(() => {
  if (import.meta.env.DEV && !import.meta.env.VITE_WS_URL) {
    const orch = new MockOrchestrator(dataSource as MockDataSource);
    orch.start();
    return () => orch.stop();
  }
}, [dataSource]);
```

When running in `DEV` mode without `VITE_WS_URL`, `MockOrchestrator` is started automatically. It drives the `MockDataSource` with synthetic data for all 21 event types, enabling full UI development without a running backend.

**Warning:** `MockOrchestrator` is only started when `import.meta.env.DEV` is `true` AND `VITE_WS_URL` is not set. Setting `VITE_WS_URL=ws://localhost:8765` in `.env.local` switches to live backend mode even in dev builds. This is the intended workflow during backend integration testing.

---

## 23.3 Component Hierarchy — Header → Central View → Sidebar → Overlay Tree

The rendered layout structure:

```
App
├── DataSourceProvider (context)
├── header.layout-header
│   ├── DateTimeKillzone
│   ├── HedgingPressure
│   ├── ThemeToggleButton
│   └── HamburgerButton (mobile)
├── div.drawer-overlay (mobile only)
└── div.layout-body
    ├── main.layout-central
    │   └── div.central-card
    │       ├── PriceChart (75% height)
    │       ├── div.central-bottom (25% height)
    │       │   ├── CVDChart
    │       │   ├── LargeTradeTracker
    │       │   └── UnusualOptionsActivity
    └── aside.layout-sidebar
        ├── ProgramGauge
        ├── VPINMonitor
        └── div.sidebar-signals-brief-group
            ├── Signals
            └── MarketBrief
```

**Design Decision:** `PriceChart` takes approximately 75% of the central view height, with the bottom row (CVD + LargeTradeTracker + UOA) taking the remaining 25%. This ratio was chosen to maximise chart visibility on 1080p displays. On smaller screens, the sidebar collapses to a drawer (see Section 23.5).

---

## 23.4 CSS Custom Properties — Design Token System

**File:** `client/src/index.css`

All colours, shadows, and spacing tokens are defined as CSS custom properties on `:root` (dark theme) and `[data-theme="light"]`:

```css
:root {
  --bg-primary: #0d1117;
  --bg-secondary: #161b22;
  --text-primary: #e6edf3;
  --accent-green: #39d353;
  --accent-red: #f85149;
  /* ... */
}
[data-theme="light"] {
  --bg-primary: #ffffff;
  --accent-green: #1a7f37;
  /* ... */
}
```

Theme switching is implemented by toggling the `data-theme` attribute on `document.documentElement` in `App.tsx`:

```tsx
useEffect(() => {
  document.documentElement.setAttribute('data-theme', theme);
}, [theme]);
```

All components reference only CSS variables — never raw colour values. This means all components are automatically theme-aware without any React prop drilling or context consumption.

**Warning:** Lightweight Charts does not consume CSS variables directly. `PriceChart` reads the current CSS variable values via `getComputedStyle(document.documentElement)` and passes them as explicit chart options. When the theme changes, `PriceChart` rebuilds the chart with new options. Any new CSS variable added to the design system must also be registered in `PriceChart`'s theme extraction logic.

---

## 23.5 Responsive Layout — Drawer Pattern for Mobile Sidebar

**File:** `client/src/App.tsx`, `client/src/index.css`

The sidebar switches to a drawer (slide-in overlay) below the breakpoint defined in CSS. The `drawerOpen` state in `App.tsx` controls the `layout-sidebar--open` modifier class and the `drawer-overlay--visible` backdrop:

```tsx
<div className={`drawer-overlay${drawerOpen ? ' drawer-overlay--visible' : ''}`}
     onClick={closeDrawer} />
<aside className={`layout-sidebar${drawerOpen ? ' layout-sidebar--open' : ''}`}>
```

The hamburger button (`Menu` / `X` from Lucide) is only visible below the breakpoint. Above the breakpoint, the sidebar is always visible and the hamburger is hidden via CSS.

**Assumptions:** The breakpoint is defined purely in CSS, not in JavaScript. `App.tsx` has no `useMediaQuery` or `window.innerWidth` checks. This means the `drawerOpen` state variable exists and is managed even on desktop — it is simply irrelevant when the sidebar is always shown. This is intentional: it simplifies the component and avoids layout jank during orientation changes.

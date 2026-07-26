# Section 25 — State Management (Zustand Store)

> **STATUS — LEGACY / OPTIONAL.** Part of the dormant React frontend (see Section 23 banner). Preserved for reference; not part of the default Telegram-first runtime.

> **Scope:** This section covers the Zustand store structure, all three slices (UI, Chart, UOA), the `localStorage` persistence strategy, and selector patterns used to minimise re-renders.

---

## 25.1 Store Architecture — Three Slices: UI, Chart, UOA

**File:** `client/src/store/index.ts`

The store is a single Zustand `create()` call combining three logical slices into one `BooksmartStore` type:

```typescript
type BooksmartStore = UiSlice & ChartSlice & UOASlice;

export const useStore = create<BooksmartStore>()((set) => ({
  // --- UI ---
  // --- Chart ---
  // --- UOA ---
}));
```

**Design Decision:** Three slices in one store rather than three separate stores. Zustand supports split stores but the inter-slice reads (e.g. Chart settings read by overlay components that also need UOA filter state) would require importing from multiple hooks. One combined store simplifies selector authoring and avoids the risk of state sync issues between stores.

There is no middleware (no Redux DevTools, no immer). The state mutations are simple enough that `immer` adds no value, and DevTools were not needed during development given the small state surface.

---

## 25.2 UI Slice — Theme Persistence and Panel Collapse State via `localStorage`

**File:** `client/src/store/index.ts` — `UiSlice`

| Key | `localStorage` Key | Default |
|---|---|---|
| `theme` | `booksmart:theme` | `"dark"` |
| `collapsed.program` | `booksmart:sidebar:program:collapsed` | `false` |
| `collapsed.vpin` | `booksmart:sidebar:vpin:collapsed` | `false` |
| `collapsed.signals` | `booksmart:sidebar:signals:collapsed` | `false` |
| `collapsed.brief` | `booksmart:sidebar:brief:collapsed` | `false` |

On store initialisation, `loadTheme()` and `loadCollapsed()` read `localStorage` synchronously. This means the initial render always uses the user's last-known preference, eliminating flash-of-wrong-theme on page load.

`setTheme()` writes to `localStorage` and then calls `set({ theme })` atomically — the store update and the persistence happen in the same function, so there is no window where the store and localStorage are out of sync.

`toggleCollapsed()` uses a functional update to compute the new collapsed state from the previous:

```typescript
toggleCollapsed: (panelKey) =>
  set((state) => {
    const next = !state.collapsed[panelKey];
    localStorage.setItem(`${COLLAPSED_PREFIX}${panelKey}:collapsed`, String(next));
    return { collapsed: { ...state.collapsed, [panelKey]: next } };
  }),
```

**Warning:** Panel collapse state is stored with the key format `booksmart:sidebar:{panelKey}:collapsed`. The `panelKey` strings (`"program"`, `"vpin"`, `"signals"`, `"brief"`) must match exactly between `loadCollapsed()` and the sidebar components that call `toggleCollapsed(panelKey)`. A typo in a component's `panelKey` argument will create a new `localStorage` entry silently, and the panel will never restore its collapsed state.

---

## 25.3 Chart Slice — Threshold, Time Window, Marker Sizes, Visibility Flags, Key Level Filters

**File:** `client/src/store/index.ts` — `ChartSlice`

The chart slice manages all user-tunable overlay parameters:

| State Field | Purpose | `localStorage` Key |
|---|---|---|
| `threshold` | Large trade minimum volume filter | `booksmart:chart:threshold` |
| `timeWindow` | Chart visible time range (null = default) | Not persisted |
| `markerSizes.ltmMin/ltmMax` | Large trade marker size range | `booksmart:chart:marker:ltm-*` |
| `markerSizes.spoofSize` | Spoof dot size on chart | `booksmart:chart:marker:spoof-size` |
| `markerSizes.pullSize` | Pulling dot size | `booksmart:chart:marker:pull-size` |
| `markerSizes.stackSize` | Stacking dot size | `booksmart:chart:marker:stack-size` |
| `visibility.*` | Per-overlay show/hide flags | `booksmart:chart:show:{key}` |
| `keyLevelMinSize` | Key level minimum resting volume filter | `booksmart:chart:keylevel-min-size` |
| `keyLevelMinPersist` | Key level minimum persistence score filter | `booksmart:chart:keylevel-min-persist` |

`timeWindow` is intentionally not persisted — the chart resets to its default view on each page load, so users always see current price action rather than a stale historical zoom.

`visibility` is an object with boolean flags for each overlay type. `loadVisibility()` reads each flag individually from `localStorage`, defaulting to `true` (all overlays visible). This allows a user to hide individual layers and have that preference persist across sessions.

`setMarkerSizes()` accepts a `Partial<MarkerSizes>`, merges it into the existing sizes, and persists every field in the merged result. This means a single call can update one or all marker sizes atomically.

---

## 25.4 UOA Slice — Event Ring Buffer (100-Event Cap), Filter State, Deduplication Guard

**File:** `client/src/store/index.ts` — `UOASlice`

```typescript
const MAX_UOA_EVENTS = 100;

addUOAEvent: (event) =>
  set((state) => {
    if (state.uoaEvents.some((e) => e.event_id === event.event_id)) return state;
    return { uoaEvents: [event, ...state.uoaEvents].slice(0, MAX_UOA_EVENTS) };
  }),
```

New events are prepended (newest first) and the array is capped at 100 entries. The deduplication check (`some(e => e.event_id === event.event_id)`) prevents duplicate events from appearing if the WebSocket reconnects and replays events that were already received.

`uoaFilter` persists the active filter tab (`"ALL"`, `"CALLS"`, `"PUTS"`) to `localStorage` under `booksmart:uoa:filter`. A user who was looking at `"PUTS"` when they closed the tab will return to the `"PUTS"` view on reload.

**Scalability:** The 100-event ring buffer is intentional. The UOA panel renders all events in `uoaEvents` using a virtualised list or standard `map()`. At 100 events, no virtualisation is needed. If unusual options activity is extremely high (macro event day), the oldest events fall off naturally — the trader's focus should be on recent activity anyway.

---

## 25.5 `localStorage` Key Namespace Convention (`booksmart:*`)

All `localStorage` keys use the `booksmart:` prefix followed by a hierarchical path:
- `booksmart:theme`
- `booksmart:sidebar:{panelKey}:collapsed`
- `booksmart:chart:{setting}`
- `booksmart:uoa:filter`

This namespace prevents collision with other apps running on the same domain (e.g. if the frontend is served from `localhost:5173` alongside another Vite dev server).

---

## 25.6 Zustand Selector Pattern — Minimising Re-Renders

Components access store state via targeted selectors:

```tsx
const theme = useStore((s) => s.theme);
const setTheme = useStore((s) => s.setTheme);
```

Each selector subscribes only to the specific slice of state it references. A change to `uoaEvents` does not re-render `DateTimeKillzone` because `DateTimeKillzone` only selects `killzone`-related state.

**Warning:** Selecting object or array references directly causes re-renders on every state update, even when the object's contents are unchanged. Always select primitive values or use shallow equality where possible:

```tsx
// Bad: re-renders on every store update (new object reference)
const markerSizes = useStore((s) => s.markerSizes);

// Better: select specific values
const ltmMin = useStore((s) => s.markerSizes.ltmMin);
const ltmMax = useStore((s) => s.markerSizes.ltmMax);
```

When multiple values from one slice are needed together, use Zustand's `shallow` comparator from `zustand/shallow` to prevent unnecessary re-renders from equivalent-value object references.

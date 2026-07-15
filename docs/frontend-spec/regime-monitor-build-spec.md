# Regime Monitor — Zero-Decision Build Spec

**Planner: Fable max effort · Implementer: Opus 4.8 high · zero-decision build spec.**

**Scope:**
1. Frontend Regime Monitor panel (sidebar panel 1) + Mock generator — buildable and testable today, entirely offline.
2. **Live Wiring (Monday)** — the exact backend `RegimeUpdate` serialization change plus the low-latency robustness measures, so connecting real data on Monday is a drop-in flag-flip (see §8). The backend change is a *separate, ordered step* (data-contracts.md "Backend status" callout: the regime axes are computed in `DeltaTracker._compute_state` but today rendered only into the AI prompt — they are not on the websocket serializer).

**Supersedes** the terse Conv C3 step in `docs/frontend-rebuild-plan.md` (line ~515, "Conv C3 — Regime Monitor"). Where this document and Conv C3 differ, this document wins.

**Authoritative visual contract:** `docs/frontend-spec/components.md` §11. **Wire contract:** `docs/frontend-spec/data-contracts.md` (`RegimeUpdate`). **Classification (server-side only):** `docs/frontend-spec/calculations.md` "Regime Monitor — Cell Classification".

All paths below are relative to the repo root `C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal` unless absolute.

---

## 1. Preconditions — Program Gauge removal verification

The retired Buy/Sell Program gauge was **never built in `client/src`**. Verified 2026-07-11 with:

```
rg -i "ProgramGauge|PROGRAM_DETECTION|program_detection|ProgramDetection|program gauge|BuySellProgram" client
```

Result: **no matches**. There is no `ProgramGauge.tsx`, no `PROGRAM_DETECTION` entry in the `EventType` const (`client/src/services/data-source/DataSource.ts:1-24`), no mock generator, no store slice, no sidebar slot.

**Dead references to delete: none — removal already complete in code.** The only remaining mentions of the retired gauge are intentional historical notes in the design docs (`components.md` §11 line "Replaces the retired Buy/Sell Program gauge", `data-contracts.md` `RegimeUpdate` preamble). Leave those.

Do **not** touch BUY/SELL *trade-side* code (CVD delta, `LargeTradeTracker`, absorption `side` fields) — that is the trade side, not the program detector.

Re-run the grep above before starting; if it now matches anything under `client/src`, stop and report.

---

## 2. Files to CREATE / EDIT

### Create (3 files)

| Path | Purpose |
|---|---|
| `client/src/components/panels/RegimeMonitor.tsx` | The panel. Mirrors `SVIMonitor.tsx` structure exactly. |
| `client/src/services/mocks/fixtures/RegimeGenerator.ts` | Mock `RegimeUpdate` emitter. Mirrors `SVIGenerator.ts` shape. |
| `client/src/components/panels/RegimeMonitor.test.tsx` | Vitest tests. Mirrors `LargeTradeTracker.test.tsx` harness (no testing-library in this repo). |

### Edit (5 files)

| Path | Edit |
|---|---|
| `client/src/types/events.ts` | Add `PriceRegime`, `VolRegime`, `RegimeTimeframe`, `RegimeRow`, `RegimeUpdate` types. |
| `client/src/services/data-source/DataSource.ts` | Add `REGIME: 'REGIME'` to the `EventType` const. |
| `client/src/store/index.ts` | Add `"regime"` to the `loadCollapsed()` keys array (persisted collapse key `booksmart:sidebar:regime:collapsed`). |
| `client/src/services/mocks/MockOrchestrator.ts` | Register + start/stop `RegimeGenerator`. |
| `client/src/sections/chart/ChartSection.tsx` | Render `<RegimeMonitor />` as sidebar panel 1, above SVI Monitor. |

Backend files for the Monday live wiring (§8, **not part of the mock build**): `src/booksmart/core/types.py`, `src/booksmart/websocket/serializers.py`, `src/booksmart/websocket/server.py`, `src/booksmart/main.py`.

---

## 3. Exact edits — existing files

### 3.1 `client/src/services/data-source/DataSource.ts`

Anchor: line 3 (`DELTA: 'DELTA',`). Insert immediately after it:

```ts
  REGIME: 'REGIME',
```

Resulting head of the const:

```ts
export const EventType = {
  TRADE: 'TRADE',
  DELTA: 'DELTA',
  REGIME: 'REGIME',
  SVI: 'SVI',
  ...
```

Nothing else in this file changes. (`EventType` is a `as const` object + derived union, DataSource.ts:1-26 — the pattern needs no enum edit elsewhere.)

### 3.2 `client/src/types/events.ts`

Anchor: the closing `}` of `export interface DeltaUpdate` (events.ts:130). Insert **after** it, before `export interface SVIUpdate`:

```ts
// Two orthogonal per-timeframe regime axes derived from the price stream.
// Wire contract: docs/frontend-spec/data-contracts.md (RegimeUpdate). Labels
// are classified SERVER-side (booksmart/indicators/delta/price_regime.py /
// vol_regime.py); the client only maps label → glyph/color. `null` on either
// axis means the window is unfilled or off-ladder — render the `·`
// placeholder, never coerce to 0 or to BALANCED/QUIET.
export type PriceRegime =
  | 'BALANCED'
  | 'DRIFT_UP'
  | 'DRIFT_DOWN'
  | 'TRENDING_UP'
  | 'TRENDING_DOWN';

export type VolRegime = 'QUIET' | 'ELEVATED' | 'EXPANDED';

export type RegimeTimeframe =
  | '5m'
  | '10m'
  | '15m'
  | '30m'
  | '1h'
  | '4h'
  | '8h'
  | '12h'
  | '24h';

export interface RegimeRow {
  price_regime: PriceRegime | null;
  vol_regime: VolRegime | null;
  returns_points: number | null;
  range_points: number | null;
}

export interface RegimeUpdate {
  instrument: string;
  timestamp: string;
  timeframes: {
    '5m': RegimeRow;
    '10m': RegimeRow;
    '15m': RegimeRow;
    '30m': RegimeRow;
    '1h': RegimeRow;
    '4h': RegimeRow;
    '8h': RegimeRow;
    '12h': RegimeRow;
    '24h': RegimeRow;
  };
}
```

This matches the declaration style of the file (explicit per-key `timeframes` object like `DeltaUpdate`, events.ts:116-130; exported string-union types like `UOASeverity`, events.ts:247-249). `events.ts` is types-only — do not add runtime consts here.

### 3.3 `client/src/store/index.ts`

Anchor: `loadCollapsed()` (store/index.ts:23-31). Change line 24 from

```ts
  const keys = ["vpin", "signals", "brief"];
```

to

```ts
  const keys = ["regime", "vpin", "signals", "brief"];
```

That is the whole store edit. `toggleCollapsed` (store/index.ts:231-239) already persists to `` `${COLLAPSED_PREFIX}${panelKey}:collapsed` `` with `COLLAPSED_PREFIX = "booksmart:sidebar:"` (store/index.ts:21) — so panel key `"regime"` yields exactly the spec key **`booksmart:sidebar:regime:collapsed`** (layout.md "Panel Collapsing").

> Discrepancy (flagged, do not fix): layout.md says every sidebar panel persists collapse, but the existing panels use unpersisted local `useState` (`SVIMonitor.tsx:59`, `LargeTradeTracker.tsx:267`) and nothing currently calls `toggleCollapsed`. The store mechanism exists and works; RegimeMonitor follows the spec via the store. Leave SVI/LTT as they are (surgical-changes rule).

### 3.4 `client/src/services/mocks/MockOrchestrator.ts`

Four insertions, each anchored to the existing `SVIGenerator` line:

1. Imports (after line 9 `import { SVIGenerator } ...`):
```ts
import { RegimeGenerator } from "./fixtures/RegimeGenerator";
```
2. Field (after line 34 `private sviGen: SVIGenerator;`):
```ts
  private regimeGen: RegimeGenerator;
```
3. Constructor (after line 54 `this.sviGen = new SVIGenerator(ds);`):
```ts
    this.regimeGen = new RegimeGenerator(ds);
```
4. `start()` (after line 74 `this.sviGen.start();`) and `stop()` (after line 92 `this.sviGen.stop();`):
```ts
    this.regimeGen.start();
```
```ts
    this.regimeGen.stop();
```

### 3.5 `client/src/sections/chart/ChartSection.tsx`

1. Import (after line 5 `import SVIMonitor ...`):
```tsx
import RegimeMonitor from "@/components/panels/RegimeMonitor";
```
2. Sidebar (lines 53-57). The current markup is:
```tsx
      <aside className="layout-sidebar">
        <div className="panel-standard">
          <SVIMonitor />
        </div>
```
Insert a new `panel-standard` wrapper ABOVE the SVI one, so it reads:
```tsx
      <aside className="layout-sidebar">
        <div className="panel-standard">
          <RegimeMonitor />
        </div>

        <div className="panel-standard">
          <SVIMonitor />
        </div>
```
`.panel-standard` (index.css:167-172) provides the card background/border/radius; `.layout-sidebar` provides the 12px gap. Do not touch the Signals/Brief group.

---

## 4. New file: `client/src/components/panels/RegimeMonitor.tsx`

Near-complete skeleton — transcribe, do not redesign. Every pattern below is lifted from a sibling: DataSource subscription (`SVIMonitor.tsx:65-78`), `.panel-header` + chevron button (`SVIMonitor.tsx:111-145`), one-shot highlight fade via `color-mix` + 16ms timeout (`LargeTradeTracker.tsx` `TradeRow`, lines 63-84), connection status read (`PanelSkeleton.tsx:8-10`).

```tsx
import { useEffect, useMemo, useRef, useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import { useDataSource } from '@/contexts/DataSourceContext';
import { EventType } from '@/services/data-source/DataSource';
import { useStore } from '@/store';
import type {
  PriceRegime,
  RegimeRow,
  RegimeTimeframe,
  RegimeUpdate,
  VolRegime,
} from '@/types/events';

// ---------------------------------------------------------------------------
// Constants (components.md §11)
// ---------------------------------------------------------------------------

/** Fixed rung order — 9 rungs. NOT the CVD panel's 6 timeframes. */
const RUNGS: readonly RegimeTimeframe[] = [
  '5m', '10m', '15m', '30m', '1h', '4h', '8h', '12h', '24h',
];

const ROW_HEIGHT = 22;

interface CellStyle {
  glyph: string;
  /** Final rendered color (drift/null opacity pre-baked via color-mix). */
  color: string;
  /** Full-opacity token used for the changed-cell highlight wash. */
  flashColor: string;
}

/** Placeholder cell: window unfilled / off-ladder / unknown label. */
const NULL_CELL: CellStyle = {
  glyph: '·',
  color: 'color-mix(in srgb, var(--text-tertiary) 40%, transparent)',
  flashColor: 'var(--text-tertiary)',
};

// Price axis (displacement — signed). Drift rungs = side color at 55%.
const PRICE_CELLS: Record<PriceRegime, CellStyle> = {
  TRENDING_UP: {
    glyph: '▲',
    color: 'var(--bullish)',
    flashColor: 'var(--bullish)',
  },
  DRIFT_UP: {
    glyph: '▲',
    color: 'color-mix(in srgb, var(--bullish) 55%, transparent)',
    flashColor: 'var(--bullish)',
  },
  BALANCED: {
    glyph: '—',
    color: 'var(--text-tertiary)',
    flashColor: 'var(--text-tertiary)',
  },
  DRIFT_DOWN: {
    glyph: '▼',
    color: 'color-mix(in srgb, var(--bearish) 55%, transparent)',
    flashColor: 'var(--bearish)',
  },
  TRENDING_DOWN: {
    glyph: '▼',
    color: 'var(--bearish)',
    flashColor: 'var(--bearish)',
  },
};

// Vol axis (range — unsigned, independent of Price).
const VOL_CELLS: Record<VolRegime, CellStyle> = {
  QUIET: {
    glyph: '○',
    color: 'var(--text-tertiary)',
    flashColor: 'var(--text-tertiary)',
  },
  ELEVATED: {
    glyph: '●',
    color: 'var(--warning)',
    flashColor: 'var(--warning)',
  },
  EXPANDED: {
    glyph: '◆',
    color: 'var(--critical)',
    flashColor: 'var(--critical)',
  },
};

/** Defensive lookups: null OR an unknown/misspelled label from the wire both
 *  render the placeholder — a contract drift must degrade to `·`, not crash. */
function priceCell(label: PriceRegime | null | undefined): CellStyle {
  if (label != null && label in PRICE_CELLS) return PRICE_CELLS[label];
  return NULL_CELL;
}

function volCell(label: VolRegime | null | undefined): CellStyle {
  if (label != null && label in VOL_CELLS) return VOL_CELLS[label];
  return NULL_CELL;
}

// ---------------------------------------------------------------------------
// RegimeCell — one grid cell with a one-shot changed-cell highlight.
// Remounted (via key change in the parent) whenever its flash counter bumps,
// so the mount effect re-runs. Mirrors TradeRow's fade (LargeTradeTracker):
// background at 10% → 0 over 1s via a CSS transition — a one-shot transition,
// NOT a keyframe animation (design-system "exactly two animations" holds).
// ---------------------------------------------------------------------------

function RegimeCell({
  label,
  cell,
  flashing,
}: {
  label: string;
  cell: CellStyle;
  flashing: boolean;
}) {
  const [highlight, setHighlight] = useState(flashing ? 0.1 : 0);

  useEffect(() => {
    if (!flashing) return;
    const timeout = setTimeout(() => setHighlight(0), 16);
    return () => clearTimeout(timeout);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // runs once on mount; parent remounts this cell via key on change

  return (
    <span
      className="font-mono"
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 4,
        height: ROW_HEIGHT,
        fontSize: 12,
        color: cell.color,
        borderRadius: 3,
        padding: '0 4px',
        backgroundColor: `color-mix(in srgb, ${cell.flashColor} ${Math.round(highlight * 100)}%, transparent)`,
        transition: 'background-color 1s ease-out',
      }}
    >
      <span aria-hidden="true">{cell.glyph}</span>
      {label}
    </span>
  );
}

// ---------------------------------------------------------------------------
// RegimeMonitor (Sidebar Panel 1) — components.md §11
// ---------------------------------------------------------------------------

export default function RegimeMonitor() {
  const dataSource = useDataSource();
  const collapsed = useStore((s) => s.collapsed['regime']);
  const toggleCollapsed = useStore((s) => s.toggleCollapsed);
  const connectionStatus = useStore((s) => s.connectionStatus);

  const [data, setData] = useState<RegimeUpdate | null>(null);
  // Per-cell change counters, keyed `${tf}:price` / `${tf}:vol`. Bumping a
  // counter changes the corresponding RegimeCell's key → remount → one-shot
  // highlight. Bounded at 18 keys.
  const [flash, setFlash] = useState<Record<string, number>>({});
  const prevRef = useRef<RegimeUpdate | null>(null);

  useEffect(() => {
    const unsub = dataSource.subscribe<RegimeUpdate>(
      EventType.REGIME,
      (incoming) => {
        const prev = prevRef.current;
        // Dedup + stale guard (rebuild-plan Decision 4): Strict Mode double
        // delivery and out-of-order frames are both dropped. RegimeUpdate is
        // a full snapshot — state is REPLACED, never accumulated.
        if (prev) {
          const prevTs = Date.parse(prev.timestamp);
          const nextTs = Date.parse(incoming.timestamp);
          if (Number.isFinite(prevTs) && Number.isFinite(nextTs) && nextTs <= prevTs) {
            return;
          }
        }
        const changed: string[] = [];
        if (prev) {
          for (const tf of RUNGS) {
            const p: RegimeRow | undefined = prev.timeframes?.[tf];
            const n: RegimeRow | undefined = incoming.timeframes?.[tf];
            if ((p?.price_regime ?? null) !== (n?.price_regime ?? null)) {
              changed.push(`${tf}:price`);
            }
            if ((p?.vol_regime ?? null) !== (n?.vol_regime ?? null)) {
              changed.push(`${tf}:vol`);
            }
          }
        }
        prevRef.current = incoming;
        setData(incoming);
        if (changed.length > 0) {
          setFlash((f) => {
            const next = { ...f };
            for (const key of changed) next[key] = (next[key] ?? 0) + 1;
            return next;
          });
        }
      },
    );
    return unsub;
  }, [dataSource]);

  // Header summary: the SHORTEST rung with both axes non-null, rendered as
  // `5m · DRIFT_UP · ELEVATED`; "warming up" before the first qualifying rung.
  const summary = useMemo(() => {
    if (!data) return 'warming up';
    for (const tf of RUNGS) {
      const row = data.timeframes?.[tf];
      if (row && row.price_regime !== null && row.vol_regime !== null) {
        return `${tf} · ${row.price_regime} · ${row.vol_regime}`;
      }
    }
    return 'warming up';
  }, [data]);

  // Last-known state stays visible across a drop; flag it as stale.
  const isStale =
    data !== null &&
    (connectionStatus === 'disconnected' || connectionStatus === 'reconnecting');

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 'auto', width: '100%' }}>
      {/* Panel header */}
      <div className="panel-header" style={{ padding: '6px 10px', flexShrink: 0 }}>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: 8, minWidth: 0 }}>
          <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)' }}>
            Regime Monitor
          </span>
          <span
            className="font-mono"
            style={{
              fontSize: 11,
              color: 'var(--text-secondary)',
              whiteSpace: 'nowrap',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
            }}
          >
            {summary}
          </span>
          {isStale && (
            <span style={{ fontSize: 11, color: 'var(--warning)' }}>stale</span>
          )}
        </div>
        <button
          onClick={() => toggleCollapsed('regime')}
          style={{
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            color: 'var(--text-secondary)',
            padding: 2,
            lineHeight: 0,
            transition: 'color 150ms ease-out',
          }}
          aria-label={collapsed ? 'Expand panel' : 'Collapse panel'}
        >
          {collapsed ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
        </button>
      </div>

      {/* Panel body */}
      {!collapsed && (
        <div style={{ padding: '4px 10px 8px' }}>
          {/* Column headings */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: '34px 1fr 1fr',
              fontSize: 10,
              color: 'var(--text-tertiary)',
              marginBottom: 2,
            }}
          >
            <span>TF</span>
            <span>Price</span>
            <span>Vol</span>
          </div>

          {/* One row per rung — always render all 9; a missing/partial rung
              renders placeholders, it never blanks the panel. */}
          <div style={{ display: 'grid', gridTemplateColumns: '34px 1fr 1fr' }}>
            {RUNGS.map((tf) => {
              const row: RegimeRow | undefined = data?.timeframes?.[tf];
              const p = priceCell(row?.price_regime ?? null);
              const v = volCell(row?.vol_regime ?? null);
              const pFlash = flash[`${tf}:price`] ?? 0;
              const vFlash = flash[`${tf}:vol`] ?? 0;
              return (
                <div key={tf} style={{ display: 'contents' }}>
                  <span
                    className="font-mono"
                    style={{
                      fontSize: 11,
                      color: 'var(--text-tertiary)',
                      height: ROW_HEIGHT,
                      display: 'flex',
                      alignItems: 'center',
                    }}
                  >
                    {tf}
                  </span>
                  <RegimeCell
                    key={`${tf}-price-${pFlash}`}
                    label={row?.price_regime ?? ''}
                    cell={p}
                    flashing={pFlash > 0}
                  />
                  <RegimeCell
                    key={`${tf}-vol-${vFlash}`}
                    label={row?.vol_regime ?? ''}
                    cell={v}
                    flashing={vFlash > 0}
                  />
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
```

Notes locking the remaining details:
- **Empty state** (components.md §11): before the first `RegimeUpdate`, `data === null` → every cell is `NULL_CELL` (`·` at 40% tertiary) and the summary reads `warming up`. Do NOT render `PanelSkeleton` — §11 defines its own empty state.
- Labels render **verbatim** (`TRENDING_UP`), never abbreviated.
- The lookup consts are module-level (hoisted out of render) — do not move them inside the component.
- The two grid columns share `1fr` widths; TF column is fixed 34px. Row height 22px, values monospace 12px, TF labels monospace 11px — all per §11.
- The `key={...-${pFlash}}` remount is the entire highlight trigger; there is no interval, no keyframe, no loop.

---

## 5. New file: `client/src/services/mocks/fixtures/RegimeGenerator.ts`

Mirrors `SVIGenerator.ts` (class with `start()`/`stop()`, `setInterval`, immediate first emit, publishes via `ds.publish`). It random-walks `returns_points`/`range_points` per rung and classifies them with the exact server ladders (`src/booksmart/indicators/delta/price_regime.py:26-36`, `vol_regime.py:25-35`) so mock visuals match live behavior. Longer rungs start `null` for the first N emits to exercise the placeholder path.

```ts
import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type {
  PriceRegime,
  RegimeRow,
  RegimeTimeframe,
  RegimeUpdate,
  VolRegime,
} from '@/types/events';

const UPDATE_INTERVAL_MS = 5_000;
const INSTRUMENT = 'GCQ6';

// Per-rung thresholds — byte-identical to the backend GC ladders
// (booksmart/indicators/delta/price_regime.py PRICE_REGIME_THRESHOLDS and
// vol_regime.py VOL_REGIME_THRESHOLDS), so the mock classifies exactly like
// the server will on Monday. `warmupEmits`: rung stays null for the first N
// emits, exercising the `·` placeholder path.
interface RungSpec {
  drift: number;
  trend: number;
  elevated: number;
  expanded: number;
  warmupEmits: number;
}

const RUNGS: Record<RegimeTimeframe, RungSpec> = {
  '5m':  { drift: 10, trend: 20,  elevated: 15,  expanded: 28,  warmupEmits: 0 },
  '10m': { drift: 10, trend: 20,  elevated: 15,  expanded: 28,  warmupEmits: 0 },
  '15m': { drift: 10, trend: 20,  elevated: 15,  expanded: 28,  warmupEmits: 0 },
  '30m': { drift: 20, trend: 30,  elevated: 30,  expanded: 45,  warmupEmits: 1 },
  '1h':  { drift: 20, trend: 30,  elevated: 30,  expanded: 45,  warmupEmits: 2 },
  '4h':  { drift: 30, trend: 45,  elevated: 55,  expanded: 70,  warmupEmits: 4 },
  '8h':  { drift: 30, trend: 55,  elevated: 55,  expanded: 85,  warmupEmits: 6 },
  '12h': { drift: 40, trend: 70,  elevated: 75,  expanded: 105, warmupEmits: 8 },
  '24h': { drift: 60, trend: 105, elevated: 115, expanded: 160, warmupEmits: 10 },
};

const RUNG_ORDER = Object.keys(RUNGS) as RegimeTimeframe[];

function classifyPrice(returnsPoints: number, s: RungSpec): PriceRegime {
  const magnitude = Math.abs(returnsPoints);
  if (magnitude < s.drift) return 'BALANCED';
  const direction = returnsPoints > 0 ? 'UP' : 'DOWN';
  if (magnitude < s.trend) return `DRIFT_${direction}` as PriceRegime;
  return `TRENDING_${direction}` as PriceRegime;
}

function classifyVol(rangePoints: number, s: RungSpec): VolRegime {
  if (rangePoints < s.elevated) return 'QUIET';
  if (rangePoints < s.expanded) return 'ELEVATED';
  return 'EXPANDED';
}

function clamp(val: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, val));
}

export class RegimeGenerator {
  private ds: DataSource;
  private interval: ReturnType<typeof setInterval> | null = null;
  private emits = 0;
  private returns: Record<RegimeTimeframe, number>;
  private range: Record<RegimeTimeframe, number>;

  constructor(ds: DataSource) {
    this.ds = ds;
    this.returns = {} as Record<RegimeTimeframe, number>;
    this.range = {} as Record<RegimeTimeframe, number>;
    for (const tf of RUNG_ORDER) {
      const s = RUNGS[tf];
      // Seed inside the DRIFT band / around ELEVATED so every state is
      // reachable within a few emits.
      this.returns[tf] = (Math.random() - 0.5) * 2 * s.drift;
      this.range[tf] = s.elevated * (0.6 + Math.random() * 0.8);
    }
  }

  start(): void {
    if (this.interval) return;
    this.emit();
    this.interval = setInterval(() => this.emit(), UPDATE_INTERVAL_MS);
  }

  stop(): void {
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
  }

  private emit(): void {
    this.emits++;

    const timeframes = {} as RegimeUpdate['timeframes'];
    for (const tf of RUNG_ORDER) {
      const s = RUNGS[tf];

      // Random-walk both axes; range is clamped positive.
      this.returns[tf] = clamp(
        this.returns[tf] + (Math.random() - 0.5) * s.trend * 0.5,
        -1.6 * s.trend,
        1.6 * s.trend,
      );
      this.range[tf] = clamp(
        this.range[tf] + (Math.random() - 0.5) * s.elevated * 0.4,
        s.elevated * 0.3,
        s.expanded * 1.4,
      );

      // Warm-up: long windows surface as null (unfilled) initially — the
      // panel must render `·`, never coerce to BALANCED/QUIET.
      if (this.emits <= s.warmupEmits) {
        timeframes[tf] = {
          price_regime: null,
          vol_regime: null,
          returns_points: null,
          range_points: null,
        } satisfies RegimeRow;
        continue;
      }

      const returnsPoints = Math.round(this.returns[tf] * 10) / 10;
      const rangePoints = Math.round(this.range[tf] * 10) / 10;
      timeframes[tf] = {
        price_regime: classifyPrice(returnsPoints, s),
        vol_regime: classifyVol(rangePoints, s),
        returns_points: returnsPoints,
        range_points: rangePoints,
      } satisfies RegimeRow;
    }

    const update: RegimeUpdate = {
      instrument: INSTRUMENT,
      timestamp: new Date().toISOString(),
      timeframes,
    };

    this.ds.publish(EventType.REGIME, update);
  }
}
```

Cadence is a fixed 5s (matches the Monday backend loop in §8.1; no `isDemoMode` dependency — regimes already churn visibly at 5s, and `SVIGenerator.ts` sets the fixed-interval precedent).

---

## 6. New file: `client/src/components/panels/RegimeMonitor.test.tsx`

Harness rules (from `LargeTradeTracker.test.tsx:1-71`): **no testing-library** — `createRoot` + `act` from `react`, `DataSourceProvider` around the component, a fresh `MockDataSource` per test, style-substring assertions via `querySelectorAll('[style*="…"]')`. Run with `npm run test` (vitest, `client/package.json:12`).

```tsx
/**
 * RegimeMonitor — empty state, grid rendering, null placeholders, header
 * summary, changed-cell highlight trigger, and stale-frame guard.
 *
 * No testing-library in the repo: render via createRoot against a
 * MockDataSource (same harness as LargeTradeTracker.test.tsx).
 */
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { act } from 'react';
import { createRoot, type Root } from 'react-dom/client';

import { DataSourceProvider } from '@/contexts/DataSourceContext';
import { MockDataSource } from '@/services/data-source/MockDataSource';
import { EventType } from '@/services/data-source/DataSource';
import type { RegimeRow, RegimeTimeframe, RegimeUpdate } from '@/types/events';
import RegimeMonitor from './RegimeMonitor';

let container: HTMLDivElement;
let root: Root;
let ds: MockDataSource;

const RUNGS: RegimeTimeframe[] = [
  '5m', '10m', '15m', '30m', '1h', '4h', '8h', '12h', '24h',
];

const NULL_ROW: RegimeRow = {
  price_regime: null,
  vol_regime: null,
  returns_points: null,
  range_points: null,
};

function baseUpdate(
  overrides: Partial<Record<RegimeTimeframe, RegimeRow>> = {},
  timestamp = '2026-07-11T12:00:00Z',
): RegimeUpdate {
  const timeframes = {} as RegimeUpdate['timeframes'];
  for (const tf of RUNGS) {
    timeframes[tf] = overrides[tf] ?? {
      price_regime: 'BALANCED',
      vol_regime: 'QUIET',
      returns_points: 1.0,
      range_points: 5.0,
    };
  }
  return { instrument: 'GCQ6', timestamp, timeframes };
}

function placeholderCount(): number {
  return (container.textContent?.match(/·/g) ?? []).length;
}

beforeEach(() => {
  ds = new MockDataSource();
  container = document.createElement('div');
  document.body.appendChild(container);
  root = createRoot(container);
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
});

function mount() {
  act(() => {
    root.render(
      <DataSourceProvider dataSource={ds}>
        <RegimeMonitor />
      </DataSourceProvider>,
    );
  });
}

describe('RegimeMonitor', () => {
  it('renders the warming-up empty state before any RegimeUpdate', () => {
    mount();
    const text = container.textContent ?? '';
    expect(text).toContain('Regime Monitor');
    expect(text).toContain('warming up');
    // 9 rows × 2 cells, all placeholders. (Summary is "warming up" so no
    // separator dots leak into the count.)
    expect(placeholderCount()).toBe(18);
    // All 9 rung labels present.
    for (const tf of RUNGS) expect(text).toContain(tf);
  });

  it('renders labels, glyphs, and colors from a RegimeUpdate', () => {
    mount();
    act(() => {
      ds.publish(
        EventType.REGIME,
        baseUpdate({
          '5m': {
            price_regime: 'DRIFT_UP',
            vol_regime: 'ELEVATED',
            returns_points: 12.5,
            range_points: 18.0,
          },
          '15m': {
            price_regime: 'TRENDING_UP',
            vol_regime: 'EXPANDED',
            returns_points: 25.0,
            range_points: 30.0,
          },
          '4h': {
            price_regime: 'TRENDING_DOWN',
            vol_regime: 'QUIET',
            returns_points: -50.0,
            range_points: 10.0,
          },
        }),
      );
    });

    const text = container.textContent ?? '';
    expect(text).toContain('TRENDING_UP');
    expect(text).toContain('TRENDING_DOWN');
    expect(text).toContain('DRIFT_UP');
    expect(text).toContain('BALANCED');
    expect(text).toContain('EXPANDED');
    // Header summary = shortest rung with both axes non-null.
    expect(text).toContain('5m · DRIFT_UP · ELEVATED');
    // Colors: full-strength trend cell + critical EXPANDED cell + drift 55% mix.
    expect(container.querySelector('[style*="var(--critical)"]')).not.toBeNull();
    expect(
      container.querySelector('[style*="color-mix(in srgb, var(--bullish) 55%"]'),
    ).not.toBeNull();
  });

  it('renders the null placeholder for unfilled rungs and skips them in the summary', () => {
    mount();
    act(() => {
      ds.publish(
        EventType.REGIME,
        baseUpdate({ '5m': NULL_ROW, '24h': NULL_ROW }),
      );
    });
    const text = container.textContent ?? '';
    // Two null rows × 2 cells = 4 placeholders; summary skips 5m → 10m leads.
    expect(placeholderCount()).toBe(4);
    expect(text).toContain('10m · BALANCED · QUIET');
  });

  it('flashes only the cells whose label changed', () => {
    mount();
    act(() => {
      ds.publish(EventType.REGIME, baseUpdate({}, '2026-07-11T12:00:00Z'));
    });
    // No highlight on the first frame (nothing changed yet).
    expect(container.querySelector('[style*="10%"]')).toBeNull();

    act(() => {
      ds.publish(
        EventType.REGIME,
        baseUpdate(
          {
            '5m': {
              price_regime: 'TRENDING_UP',
              vol_regime: 'QUIET',
              returns_points: 25.0,
              range_points: 5.0,
            },
          },
          '2026-07-11T12:00:05Z',
        ),
      );
    });
    // Exactly one changed cell (5m price) carries the 10% wash.
    expect(container.querySelectorAll('[style*="10%"]').length).toBe(1);
  });

  it('ignores stale/duplicate frames (timestamp guard)', () => {
    mount();
    act(() => {
      ds.publish(EventType.REGIME, baseUpdate({}, '2026-07-11T12:00:05Z'));
    });
    act(() => {
      // Older frame with a different label must NOT overwrite state.
      ds.publish(
        EventType.REGIME,
        baseUpdate(
          {
            '5m': {
              price_regime: 'TRENDING_DOWN',
              vol_regime: 'EXPANDED',
              returns_points: -25.0,
              range_points: 30.0,
            },
          },
          '2026-07-11T12:00:00Z',
        ),
      );
    });
    const text = container.textContent ?? '';
    expect(text).not.toContain('TRENDING_DOWN');
    expect(text).toContain('5m · BALANCED · QUIET');
  });
});
```

Note: `MockDataSource.publish` merges an `eventType` key into the payload (`MockDataSource.ts:6-11,45-53`) — harmless extra field, same as every other panel receives.

---

## 7. Wiring checklist (mock build)

Do these in order; each is fully specified above.

1. `client/src/services/data-source/DataSource.ts` — `REGIME: 'REGIME'` (§3.1).
2. `client/src/types/events.ts` — `PriceRegime` / `VolRegime` / `RegimeTimeframe` / `RegimeRow` / `RegimeUpdate` (§3.2).
3. `client/src/components/panels/RegimeMonitor.tsx` — new (§4).
4. `client/src/services/mocks/fixtures/RegimeGenerator.ts` — new (§5).
5. `client/src/services/mocks/MockOrchestrator.ts` — import/field/ctor/start/stop (§3.4).
6. `client/src/store/index.ts` — `"regime"` collapse key (§3.3).
7. `client/src/sections/chart/ChartSection.tsx` — panel-1 render slot (§3.5).
8. `client/src/components/panels/RegimeMonitor.test.tsx` — new (§6).

No other file may be touched for the mock build.

---

## 8. Live Wiring (Monday) — Backend Serialization + Low-Latency Robustness

The mock build above is complete without any of this section. This section makes Monday's turn-on boring: the panel already consumes `EventType.REGIME` through the `DataSource` interface, so going live is (a) one backend change set, (b) two env flags, (c) `VITE_USE_MOCK=false`. **Zero frontend component changes.**

### 8.1 Backend serializer contract (the Monday backend change)

**Where the data already exists.** `DeltaTracker._compute_state` (`src/booksmart/main.py` constructs the tracker at 1514-1520; tracker at `src/booksmart/indicators/delta/tracker.py:261-375`) tags every standard timeframe row with `price_regime` (tracker.py:317-320) and `range_points`/`vol_regime` (tracker.py:321-333), and appends 12h/24h returns-only rows (tracker.py:336-369) — **only when** `include_price_regime` / `include_vol_regime` are True, which today happens **only** via `get_state` (tracker.py:398-404), the AI-prompt context path. `_emit_delta_update` (tracker.py:377-396) deliberately calls `_compute_state` with both flags default-False, so `DeltaUpdate` frames never carry regime keys (byte-identity guarantee, tracker.py:117-126 comment). **Do not add regime keys to the DELTA path** — `serialize_delta` (`serializers.py:124-137`) passes through every timeframe key except `signal_horizon`, so leaking regime keys into `_emit_delta_update` would change the DELTA wire bytes.

**Enable-gate reality.** The regime axes are computed only if the tracker was constructed with the flags on: `price_regime_enabled=ai_config.price_regime_enabled` / `vol_regime_enabled=ai_config.vol_regime_enabled` (main.py:1518-1519), sourced from `AI_PRICE_REGIME_ENABLED` / `AI_VOL_REGIME_ENABLED` (config.py:298, 304 — **both default False**). Additionally the providers exist only when bars are enabled (`returns_provider=... if bars_cfg.enabled else None`, main.py:1516-1517) — without them every label is `None`. Co-requirement documented at config.py:293-297 and 300-304: **`BARS_LOOKBACK_HOURS=25`**, else the 24h rung permanently renders `·` (BarSeries maxlen must be ≥ 1440 minutes). If the flags are off, the REGIME event **never fires** — that is the first thing to check when "nothing shows".

**Change 1 — `src/booksmart/core/types.py`: the event dataclass.** Anchor: `class DeltaUpdate` (types.py:303-314). Add below it, same style:

```python
@dataclass
class RegimeUpdate:
    """Per-timeframe price/vol regime snapshot for the frontend Regime Monitor.

    ``timeframes`` maps each of the 9 rungs (5m..24h) to a row with exactly
    ``price_regime`` / ``vol_regime`` / ``returns_points`` / ``range_points``
    (docs/frontend-spec/data-contracts.md). Values may be None (unfilled /
    off-ladder) — the client renders a placeholder, never coerces.
    """

    instrument: str
    timestamp: datetime
    timeframes: dict[str, dict[str, Any]] = field(default_factory=dict)
```

(Confirm the file's existing `@dataclass` decorator usage right above `class DeltaUpdate` and match it — e.g. `frozen`/`slots` options if present on `DeltaUpdate`.)

**Change 2 — `src/booksmart/indicators/delta/tracker.py`: the builder.** Add a module const next to `RETURNS_ONLY_TIMEFRAMES` (tracker.py:123-126):

```python
# Fixed rung order for the frontend Regime Monitor (RegimeUpdate event).
REGIME_TIMEFRAME_ORDER = ("5m", "10m", "15m", "30m", "1h", "4h", "8h", "12h", "24h")
```

and a method on `DeltaTracker` (place after `get_state`, tracker.py:398-418; add `RegimeUpdate` to the existing `from ...core.types import (...)` block at tracker.py:17-22):

```python
    def build_regime_update(self) -> RegimeUpdate | None:
        """Build the frontend RegimeUpdate snapshot, or None when dark.

        Returns None unless at least one regime flag is on AND a trade has
        set the instrument. Field names/enums are the wire contract
        (docs/frontend-spec/data-contracts.md) — do not rename.
        """
        if not (self._price_regime_enabled or self._vol_regime_enabled):
            return None
        if self._instrument is None:
            return None
        state = self._compute_state(
            self._instrument,
            include_price_regime=self._price_regime_enabled,
            include_vol_regime=self._vol_regime_enabled,
        )
        timeframes: dict[str, dict[str, Any]] = {}
        for name in REGIME_TIMEFRAME_ORDER:
            row = state["timeframes"].get(name, {})
            timeframes[name] = {
                "price_regime": row.get("price_regime"),
                "vol_regime": row.get("vol_regime"),
                "returns_points": row.get("returns_points"),
                "range_points": row.get("range_points"),
            }
        return RegimeUpdate(
            instrument=self._instrument,
            timestamp=datetime.now(timezone.utc),
            timeframes=timeframes,
        )
```

Why `.get(...)`: when only one flag is on, the other axis's keys are absent from the `_compute_state` rows (tracker.py:317-333) — `.get` maps absence to `None`, which the client renders as `·`. This also strips the extra keys `_compute_state` carries (`delta`, `returns_pct`, `window_fill_pct`, `signal_horizon`, …) so the wire payload is exactly the 4-field contract.

**Change 3 — `src/booksmart/websocket/serializers.py`: the serializer.** Add `RegimeUpdate` to the `from booksmart.core.types import (...)` block (serializers.py:16-33, alphabetical — after `MarketHolidayEvent`/before `SignalGenerated` per current ordering) and register, placed after `serialize_delta` (serializers.py:124-137):

```python
@register(RegimeUpdate)
def serialize_regime(event: RegimeUpdate) -> dict:
    """Serialize RegimeUpdate to the frontend RegimeUpdate interface."""
    return {
        "eventType": "REGIME",
        "instrument": event.instrument,
        "timestamp": _serialize_datetime(event.timestamp),
        "timeframes": event.timeframes,
    }
```

`event.timeframes` is already the exact 9-key × 4-field dict built above.

**Change 4 — `src/booksmart/websocket/server.py`: subscribe + snapshot semantics.**
- Add `RegimeUpdate` to the `from booksmart.core.types import (...)` block (server.py:26-42).
- Append `RegimeUpdate,` to `EVENT_TYPES` (server.py:98-115) — this is the only registration mechanism; `_install_subscriptions` (server.py:289-292) subscribes every listed type to `_on_event`, which serializes (server.py:584) and broadcasts.
- Add `"REGIME"` to `_LATEST_ONLY_TYPES` (server.py:148-158). RegimeUpdate is a full state snapshot: latest-only buffering means (a) reconnecting/new clients get the freshest snapshot replayed on connect via `_replay_buffer` (server.py:551-575) — the panel populates immediately on page load without waiting for the next tick — and (b) no stale-history replay.
- Do **not** add it to `_HOT_EVENT_TYPES` (server.py:145) — at 5s cadence it belongs on the per-client control queue (never dropped, flushed before hot ticks; server.py:498-519).

**Change 5 — `src/booksmart/main.py`: the producer loop.** There is no existing per-second regime emit and we must not piggyback on `_emit_delta_update` (byte-identity, above; also `_compute_state` re-sums up to 14 400 buckets per 4h window — doubling that every second is avoidable hot-path cost). Add a dedicated 5-second loop, mirroring the named-loop pattern of `delta_snapshot_loop` (main.py:4243-4278). Place it directly after `delta_snapshot_loop`:

```python
    async def regime_update_loop():
        """Publish the frontend RegimeUpdate snapshot every 5s (flag-gated)."""
        if not (ai_config.price_regime_enabled or ai_config.vol_regime_enabled):
            logger.info("regime_update_loop dark (AI_PRICE_REGIME_ENABLED / AI_VOL_REGIME_ENABLED off)")
            return
        while True:
            try:
                now = datetime.now(timezone.utc)
                if market_data_allowed(now):
                    event = delta.build_regime_update()
                    if event is not None:
                        await event_bus.publish(event)
            except Exception:
                logger.exception("Error in regime update loop")
            await asyncio.sleep(5)
```

(`ai_config`, `delta`, `event_bus`, `market_data_allowed`, `logger` are all already in scope at that point — see main.py:1518, 1514, 4250.) Then create the task next to `delta_task` (main.py:5065):

```python
    regime_task = asyncio.create_task(regime_update_loop())
```

and mirror `delta_task` at **every** other occurrence (shutdown/gather lists): run `rg -n "delta_task" src/booksmart/main.py` and add `regime_task` alongside each hit, identically.

**Cadence:** 5s. Regimes are slow labels (drift/trend over ≥5m windows); 5s matches the mock generator (§5) so the live panel feels identical to the demo. The server's latest-only buffer makes cadence purely a freshness knob.

### 8.2 Frontend live path — zero component change

The panel subscribes via `useDataSource()` (§4), which is whatever `DataSourceProvider` supplies. Mode selection is `AuthGate.tsx`: `VITE_USE_MOCK` defaults **true** (mock, `AuthGate.tsx:24-27,42-64`); set `VITE_USE_MOCK=false` to route through login → `WebSocketDataSource` (`AuthGate.tsx:73-106`). The component never knows which.

End-to-end event routing for `REGIME` (verified, nothing to add):
- Server sends `{"eventType": "REGIME", ...}` JSON, transcoded to MessagePack per-client if the binary subprotocol was negotiated (server.py:460-479).
- The worker decodes frames generically — `decodeFrame` (`wsWorkerProtocol.ts:80-88`) JSON-parses or msgpack-decodes and returns the object; **there is no event-type whitelist anywhere in `ws.worker.ts`/`wsWorkerProtocol.ts`** — dispatch narrows only on `REPLY` (`isReplyFrame`, wsWorkerProtocol.ts:118-124).
- The main-thread shim fans out by `msg.event.eventType as EventType` to `listeners.get(eventType)` (`WebSocketDataSource.ts:90-104`). Adding `REGIME: 'REGIME'` to the client `EventType` const (§3.1) is the **only** client-side wire change needed — an unknown eventType is silently dropped, a known one reaches the panel.
- On-connect replay (server.py:436, `_replay_buffer`) delivers the latest buffered REGIME snapshot immediately after upgrade, so the panel fills without waiting up to 5s.

**Worker protocol needs nothing new.** No schema, no whitelist, no version bump.

### 8.3 Contract single-source-of-truth checklist

One string mismatch = silent "nothing shows". Before Monday, diff these **byte-for-byte**:

| Contract element | Python source of truth | TS mirror | Drift failure signature |
|---|---|---|---|
| Event name `"REGIME"` | `serialize_regime` `"eventType": "REGIME"` (§8.1 Change 3) | `EventType.REGIME = 'REGIME'` (DataSource.ts, §3.1) + panel `subscribe(EventType.REGIME, …)` | Panel never updates — `listeners.get(eventType)` returns `undefined` and the frame is dropped silently (WebSocketDataSource.ts:95-102). |
| Field names `price_regime`, `vol_regime`, `returns_points`, `range_points` | `build_regime_update` row dict (§8.1 Change 2) | `RegimeRow` (events.ts, §3.2) | Wrong/renamed field → `row.price_regime` is `undefined` → defensive `priceCell` (§4) renders `·` everywhere; summary stuck at "warming up". |
| Price enum: `BALANCED` `DRIFT_UP` `DRIFT_DOWN` `TRENDING_UP` `TRENDING_DOWN` | `classify_price_regime` returns (`price_regime.py:61-66`) | `PriceRegime` union + `PRICE_CELLS` keys (§3.2, §4) | Unknown string (e.g. `TREND_UP`) → falls through the `label in PRICE_CELLS` guard → `·` placeholder (never a crash). |
| Vol enum: `QUIET` `ELEVATED` `EXPANDED` | `classify_vol_regime` returns (`vol_regime.py:58-62`) | `VolRegime` union + `VOL_CELLS` keys | Same as above. |
| Timeframe keys: `5m 10m 15m 30m 1h 4h 8h 12h 24h` | `TIMEFRAMES` (tracker.py:107-115) + `RETURNS_ONLY_TIMEFRAMES` (tracker.py:123-126) → `REGIME_TIMEFRAME_ORDER` (§8.1) | `RegimeTimeframe` union + `RUNGS` const (§3.2, §4) | Wrong key (e.g. `24H`) → that rung reads `undefined` → placeholder row; other rungs unaffected. |
| `null` semantics | classifier returns `None` for unavailable/off-ladder (`price_regime.py:55-59`, `vol_regime.py:53-57`); JSON `null` | `RegimeRow` fields `\| null` → `NULL_CELL` | Coercing null→0/BALANCED on either side is a contract violation (data-contracts.md consumer note). Neither side does. |

Lock-step rule: the ladders and enums live server-side (`price_regime.py` / `vol_regime.py`); the client holds **no thresholds** — only the label→glyph/color map. Any enum change must touch exactly three places: the classifier, `events.ts`, and the `*_CELLS` maps, plus `components.md` §11.

Verified consistency (2026-07-11): the backend classifier strings, the backend timeframe key names, `data-contracts.md`, and the TS types in §3.2 are already byte-identical. The GC ladders in `calculations.md` match `PRICE_REGIME_THRESHOLDS` / `VOL_REGIME_THRESHOLDS` exactly.

### 8.4 Low-latency robustness catalog

Each item: failure mode → mitigation, and where it already lives in this spec's code.

1. **Nothing renders on load.** The panel never gates on data: all 9 rows render as placeholders with summary "warming up" from first paint (§4 body renders `RUNGS.map` off `data?.timeframes?.[tf] ?? undefined`). A partial payload (missing rung, one axis absent) renders placeholders for the missing pieces only — never a blank panel, never a crash (defensive `priceCell`/`volCell`). Server-side, `_LATEST_ONLY_TYPES` replay (§8.1 Change 4) fills the panel at connect time instead of after the first live tick.
2. **Re-render storms / lag under a fast stream.** `RegimeUpdate` is a full snapshot → the handler **REPLACES** state (`setData(incoming)`), never appends/accumulates — there is no unbounded array anywhere in this panel (contrast rebuild-plan Decision 11's append-only *marker* semantics, which do NOT apply here). At the contract cadence (5s live, 5s mock; worst realistic case ~1 Hz) React 18/19 automatic batching makes further coalescing unnecessary — deliberately **no** rAF loop (design-system allows exactly two looping animations; rebuild-plan reserves rAF batching for canvas overlays). If the backend cadence is ever pushed below ~100ms, coalesce-to-latest in the subscribe callback (stash frame in a ref, flush on `requestAnimationFrame`) — documented contingency, not built. Cheap-render hygiene is built in: lookup consts hoisted to module scope (§4), `summary` memoized, stable `key={tf}` per row, 18-key bounded flash map.
3. **Out-of-order / stale / duplicate messages.** Timestamp guard in the subscribe handler (§4): `nextTs <= prevTs` → drop. This covers server-side reordering, reconnect replays racing live frames, and React StrictMode double-delivery (`main.tsx:7` wraps the app in `StrictMode`; the dev double-mount registers two subscriptions before cleanup — same frame, same timestamp, second delivery dropped; the effect returns the unsubscribe like `SVIMonitor.tsx:74-77`). This is the rebuild-plan **Decision 4** dedup guard (`frontend-rebuild-plan.md` Bug 5) applied to a snapshot event: dedup key = `timestamp`, not `trade_id`.
4. **Null / partial payloads.** `null` axis → `·` at 40% tertiary (never 0, never BALANCED/QUIET — data-contracts.md consumer rule). Missing rung object → same placeholder via `data?.timeframes?.[tf]` optional chaining. Unknown enum string → placeholder via the `in`-guard. The whole-panel state is never cleared by a bad frame.
5. **Reconnect / dropped socket.** Last-known grid stays on screen (state is not cleared on disconnect); the header gains a `stale` tag in `--warning` when `connectionStatus` is `disconnected`/`reconnecting` (§4, same store field `PanelSkeleton.tsx:8-10` uses; driven by `WebSocketDataSource`'s `onStatusChange` → `setConnectionStatus`, `AuthGate.tsx:81-87`). The worker reconnects with jittered exponential backoff (`computeBackoffMs`, wsWorkerProtocol.ts:130-144); on re-upgrade the server replays the latest REGIME snapshot (§8.1), and the timestamp guard makes the replay idempotent against anything already shown.
6. **Backpressure / slow client.** Server-side, REGIME frames ride the **control** queue — unbounded, never dropped, flushed before hot TRADE/PRICE_TICK/DEPTH frames (server.py:145,498-549). A hot-path flood can therefore never starve or drop regime snapshots; conversely a 5s snapshot can never build meaningful queue depth.
7. **"Things not showing" diagnosability.** Three distinguishable states: (a) no connection → header `stale` tag + the app-wide status; (b) connected but flags off → panel stays at "warming up" forever and the §8.5 wire check shows zero REGIME frames; (c) connected + flags on but providers cold (bars disabled / `BARS_LOOKBACK_HOURS` too small / warm-up) → REGIME frames arrive with `null` axes and the panel shows placeholders on exactly the cold rungs. Each state has a different visual signature; the runbook below pins the cause in order.

### 8.5 Monday turn-on runbook

Ordered and mechanical. Do not skip steps; each has a pass/fail assertion. Steps 1-3 are backend (a separate change set from the mock build); 4-6 are operator actions.

1. **Implement §8.1 Changes 1-5** (types.py, tracker.py, serializers.py, server.py, main.py).
   *Pass:* `PYTHONPATH=src python -c "from booksmart.core.types import RegimeUpdate; from booksmart.websocket.serializers import serialize; from datetime import datetime, timezone; import json; print(json.dumps(serialize(RegimeUpdate(instrument='GCQ6', timestamp=datetime.now(timezone.utc), timeframes={'5m': {'price_regime': 'DRIFT_UP', 'vol_regime': 'ELEVATED', 'returns_points': 12.5, 'range_points': 18.0}})), indent=2))"` prints a dict whose `eventType` is exactly `REGIME` and whose row has exactly the 4 contract fields.
   *Also:* run the backend test suite **diff-based** (baseline is NOT green — ~140 pre-existing failures; compare against a pre-change run, per the repo's test-env memory): `PYTHONPATH=src python -m pytest tests/ -x -q -k "serializ or delta"` before and after; no new failures.
2. **Set env flags** on the backend host before start: `AI_PRICE_REGIME_ENABLED=true`, `AI_VOL_REGIME_ENABLED=true`, `BARS_LOOKBACK_HOURS=25` (co-req, config.py:293-304), bars feed enabled.
   *Pass:* startup logs do NOT contain `regime_update_loop dark`; they do show the delta tracker constructed (and after the first trades, no `delta.emit_skipped` warnings).
3. **Verify the event is on the wire** (backend running, market data flowing). Save and run this script — note two gotchas it already handles: the server 403s any connection whose `Origin` is absent/not allowlisted when an allowlist is configured (server.py:681-684), and auth rides a `booksmart-auth.<token>` subprotocol (server.py:699-706):

   ```python
   # verify_regime_wire.py — prints the first REGIME frame then exits.
   import asyncio, json, websockets

   WS = "ws://127.0.0.1:8765"
   ORIGIN = "http://localhost:5173"     # must be in the WS auth origin allowlist
   PASSPHRASE = "<operator passphrase>"

   async def main():
       async with websockets.connect(WS, subprotocols=["booksmart-json-v1"], origin=ORIGIN) as ws:
           await ws.send(json.dumps({"action": "login", "reqId": "1", "passphrase": PASSPHRASE}))
           reply = json.loads(await ws.recv())
           assert reply.get("ok"), reply
           token = reply["data"]["token"]
       async with websockets.connect(
           WS,
           subprotocols=["booksmart-json-v1", f"booksmart-auth.{token}"],
           origin=ORIGIN,
       ) as ws:
           async for raw in ws:
               frame = json.loads(raw)
               if frame.get("eventType") == "REGIME":
                   print(json.dumps(frame, indent=2))
                   return

   asyncio.run(main())
   ```
   *Pass:* within ~10s (5s cadence + connect replay) a frame prints with `eventType == "REGIME"`, all 9 rung keys, and each row containing exactly `price_regime` / `vol_regime` / `returns_points` / `range_points`. Warm rungs show ladder enum strings; cold rungs show `null` (not `0`, not `"BALANCED"`).
   *Fail triage:* no frame at all → step 2 flags (loop dark) or no trades yet (`build_regime_update` returns None until the first trade sets `_instrument`, tracker.py:225-226). Frame with all-null rows → bars feed cold / `BARS_LOOKBACK_HOURS` too small / providers not injected (`bars_cfg.enabled`, main.py:1516-1517).
4. **Flip the client to live**: build/serve the client with `VITE_USE_MOCK=false` (AuthGate.tsx:24-27) and `VITE_WS_URL` pointing at the server; log in.
   *Pass:* Regime Monitor populates within one connect (replayed snapshot) — no "warming up" beyond the genuinely cold rungs.
5. **Visual check against components.md §11**: 9 rows in fixed order; glyph/label/color per the §4/§5 tables; independent axes (find a row like `BALANCED / EXPANDED`); header summary = shortest both-non-null rung; on a label change exactly the changed cell flashes once (~1s fade), no looping animation; collapse persists across reload (`booksmart:sidebar:regime:collapsed` in localStorage).
   *Pass:* all of the above; *plus* pull the network cable / kill the server briefly → grid keeps last values + `stale` tag appears; restore → tag clears and updates resume with no duplicate flashing.
6. **Rollback** (if anything is wrong): unset `AI_PRICE_REGIME_ENABLED` / `AI_VOL_REGIME_ENABLED` and restart the backend — `regime_update_loop` returns immediately (dark), no REGIME frames are emitted, and every other event path is byte-identical (the flags gate everything added in §8.1; `get_state`/prompt behavior is unchanged from its pre-existing flag wiring). The frontend needs no rollback: with no REGIME frames the panel simply shows its designed empty state. To fall all the way back to demo data, serve the client with `VITE_USE_MOCK` unset/true.

---

## 9. Verification checklist (mock build)

All commands run from `client/` (scripts: `client/package.json:6-13`; test env note: the *client* vitest suite is expected green, unlike the Python suite).

1. **Typecheck:** `npx tsc -b` → exit 0. (This is the `build` script's first half; running `npm run build` also acceptable.)
2. **Tests:** `npm run test` → the 5 new `RegimeMonitor.test.tsx` tests pass; no previously-passing client test regresses. To iterate on just the new file: `npx vitest run --config vitest.config.ts src/components/panels/RegimeMonitor.test.tsx`.
3. **Lint:** `npm run lint` → no new errors (the two `eslint-disable-next-line react-hooks/exhaustive-deps` comments in §4 are the same pattern as `LargeTradeTracker.tsx:60,70`).
4. **Manual visual check** (`npm run dev`, mock mode is the default): sidebar shows **Regime Monitor as panel 1** above SVI Monitor; on load the long rungs (8h/12h/24h) show `·` placeholders that fill in over the first ~10 emits (≈50s; the 5m-15m rungs are live immediately); the header summary shows e.g. `5m · DRIFT_UP · ELEVATED`; individual cells flash once for ~1s when their label changes (never the whole grid, never looping); chevron collapses to header-only and survives a page reload; theme toggle keeps all cell colors legible (tokens only — no hex in the component).
5. **Removal check:** re-run the §1 grep → still no matches.
6. **Grid sanity:** in DevTools, confirm exactly 9 rows and that a row can read `BALANCED / EXPANDED` or `TRENDING_UP / QUIET` over time (axes independent).

Done = 1-6 all pass.

---

## 10. Landmines / gotchas

Mock build:

1. **StrictMode double-subscribe** (`main.tsx:7`): two live subscriptions in dev until cleanup. The timestamp dedup guard (§4) makes double delivery a no-op — matches rebuild-plan Decision 4 (Bug 5). Without it, every dev frame would double-flash.
2. **null vs 0 / null vs BALANCED:** never coerce. `returns_points: 0` classifies as `BALANCED` (a real label) — `null` means *no data*. Compare with `=== null` / the `in`-guard, never truthiness (data-contracts.md consumer note).
3. **9 rungs ≠ the CVD panel's 6.** `DeltaUpdate.timeframes` (events.ts:119-126) has 6 keys and different row shape (`TimeframeData`). Do not reuse `TimeframeData`, `DeltaUpdate`, or the store's `ChartTimeframe` (store/index.ts:52 — a *chart* control, unrelated). `RegimeTimeframe` is its own 9-key union.
4. **"Exactly two animations":** only `killzone-pulse` and the critical pulse exist as keyframes (index.css:227+; rebuild-plan anti-pattern table). The changed-cell highlight is a one-shot CSS *transition* (the `TradeRow` pattern, LargeTradeTracker.tsx:63-84), not a new keyframe. Do not add `@keyframes`.
5. **Collapse-persistence discrepancy (docs vs code):** layout.md mandates persisted collapse keys, but `SVIMonitor`/`LargeTradeTracker` use unpersisted local state and nothing calls the store's `toggleCollapsed` today (grep: only store/index.ts defines it). RegimeMonitor follows the spec via the existing store slice; do not "fix" the other panels in this change.
6. **`MockDataSource.publish` injects `eventType`** into the payload object (MockDataSource.ts:6-11). Harmless extra field; don't add it to `RegimeRow`/`RegimeUpdate` types.
7. **No hex colors in the component** — tokens only (`--bullish` #34D399 dark / #16A34A light etc., index.css:20-26,62-68; rebuild-plan anti-pattern "hardcoded hex breaks theme switching"). The 55%/40% opacities are `color-mix` over tokens, the same mechanism LargeTradeTracker.tsx:83 already uses.
8. **Do not export the `*_CELLS` consts** — `npm run knip` flags unused exports; tests assert through the DOM.
9. **`SVIMonitor` header title is "Signed Volume Imbalance"**, not components.md §12's "SVI Monitor" (SVIMonitor.tsx:117) — an existing docs/code drift. Not our scope; noted so the implementer doesn't "align" it.

Live wiring (Monday):

10. **Live data does not exist until §8.1 ships + flags flip.** `AI_PRICE_REGIME_ENABLED` / `AI_VOL_REGIME_ENABLED` default False (config.py:298,304); with them off the loop exits at startup and **no REGIME frame ever leaves the server**. "Panel stuck on warming up in live mode" = check flags first, then step 3 of the runbook.
11. **`BARS_LOOKBACK_HOURS=25` co-req** (config.py:293-304): below 25h the 24h rung is permanently `·` (BarSeries can't cover the window). Also `bars_cfg.enabled` must be true or *both* providers are None (main.py:1516-1517) → every axis null on every rung.
12. **Never leak regime keys into the DELTA path.** `serialize_delta` (serializers.py:124-137) passes through unknown timeframe keys — adding regime fields to `_emit_delta_update`'s `_compute_state` call would silently change DELTA wire bytes and break the tracker's byte-identity guarantee (tracker.py:117-126, 271-278). The dedicated `build_regime_update` + 5s loop exists precisely to avoid this.
13. **`build_regime_update` returns None until the first trade** (`_instrument` is set in `on_trade`, tracker.py:225-226). At Monday open expect up to one quiet interval before the first frame; the panel's empty state covers it.
14. **Origin allowlist bites scripts:** when `WS_AUTH` has a non-empty origin allowlist, a connection with **no** Origin header is 403'd (`if self._allowed_origins and origin not in self._allowed_origins`, server.py:681-684) — the §8.5 verify script must pass `origin=`.
15. **Binary wire format:** browser clients negotiate MessagePack (`WIRE_PROTOCOL_BINARY`, wsWorkerProtocol.ts:15-20), so DevTools WS frames look opaque — use the §8.5 JSON-subprotocol script, not the browser network tab, to eyeball payloads.
16. **`DeltaUpdate` docs/code drift as precedent:** the backend `serialize_delta` sends no `alignment`/`alignment_score` even though `events.ts:127-129` declares them — an existing live-wiring field drift on a *different* event. It is exactly the class of bug §8.3's checklist exists to prevent for REGIME; do not fix DELTA in this change, but don't be surprised by it during Monday testing.

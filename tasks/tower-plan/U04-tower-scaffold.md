# U04: P1, Tower's scaffold (five commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U04-tower-scaffold.md`.

**What and why.** Tower is a second app beside the terminal, in `frontend/apps/tower/`, served at
`/tower/`. This unit builds it in five commits:

1. **C (prefactor):** copy the 48 files of the terminal's Intel pages, byte for byte, into
   `frontend/apps/tower/src/case/`. Nothing imports the copy yet.
2. **K (prefactor):** Tower's TypeScript program, its Vitest project `tower`, and its ESLint
   boundary. The copied tests then run as the `tower` project.
3. **R (red):** the test of Tower's shell. It fails because the shell doesn't exist yet.
4. **G (green):** the shell: routes, rail, top bar, data source, and product hub.
5. **E (green):** the entry point, `index.html`, the Vite config and the `dev:tower` and
   `build:tower` scripts. No unit test can mount an entry module; the orchestrating session
   builds Tower after your report, and U05's headless run loads it in a browser.

Don't change anything under `frontend/src/` or `frontend/packages/`. The terminal keeps its Intel
pages until a later unit removes them.

---

## Step C (prefactor): copy the Intel pages

#### C.1 COPY `frontend/src/features/intel/BriefsReader.tsx` -> `frontend/apps/tower/src/case/BriefsReader.tsx`

#### C.2 COPY `frontend/src/features/intel/DecisionPanel.tsx` -> `frontend/apps/tower/src/case/DecisionPanel.tsx`

#### C.3 COPY `frontend/src/features/intel/GatedAttempts.test.tsx` -> `frontend/apps/tower/src/case/GatedAttempts.test.tsx`

#### C.4 COPY `frontend/src/features/intel/GatedAttempts.tsx` -> `frontend/apps/tower/src/case/GatedAttempts.tsx`

#### C.5 COPY `frontend/src/features/intel/IntelPage.summary.test.tsx` -> `frontend/apps/tower/src/case/IntelPage.summary.test.tsx`

#### C.6 COPY `frontend/src/features/intel/IntelPage.tsx` -> `frontend/apps/tower/src/case/IntelPage.tsx`

#### C.7 COPY `frontend/src/features/intel/PlacementSection.tsx` -> `frontend/apps/tower/src/case/PlacementSection.tsx`

#### C.8 COPY `frontend/src/features/intel/SignalBoard.bias.test.tsx` -> `frontend/apps/tower/src/case/SignalBoard.bias.test.tsx`

#### C.9 COPY `frontend/src/features/intel/SignalBoard.columnStatus.test.tsx` -> `frontend/apps/tower/src/case/SignalBoard.columnStatus.test.tsx`

#### C.10 COPY `frontend/src/features/intel/SignalBoard.decisionSource.test.tsx` -> `frontend/apps/tower/src/case/SignalBoard.decisionSource.test.tsx`

#### C.11 COPY `frontend/src/features/intel/SignalBoard.placement.test.tsx` -> `frontend/apps/tower/src/case/SignalBoard.placement.test.tsx`

#### C.12 COPY `frontend/src/features/intel/SignalBoard.range.test.tsx` -> `frontend/apps/tower/src/case/SignalBoard.range.test.tsx`

#### C.13 COPY `frontend/src/features/intel/SignalBoard.test.tsx` -> `frontend/apps/tower/src/case/SignalBoard.test.tsx`

#### C.14 COPY `frontend/src/features/intel/SignalBoard.tsx` -> `frontend/apps/tower/src/case/SignalBoard.tsx`

#### C.15 COPY `frontend/src/features/intel/decision.test.ts` -> `frontend/apps/tower/src/case/decision.test.ts`

#### C.16 COPY `frontend/src/features/intel/decision.ts` -> `frontend/apps/tower/src/case/decision.ts`

#### C.17 COPY `frontend/src/features/intel/format.ts` -> `frontend/apps/tower/src/case/format.ts`

#### C.18 COPY `frontend/src/features/intel/gatedAttempt.test.ts` -> `frontend/apps/tower/src/case/gatedAttempt.test.ts`

#### C.19 COPY `frontend/src/features/intel/gatedAttempt.ts` -> `frontend/apps/tower/src/case/gatedAttempt.ts`

#### C.20 COPY `frontend/src/features/intel/intel.css` -> `frontend/apps/tower/src/case/intel.css`

#### C.21 COPY `frontend/src/features/intel/intelHistory.test.tsx` -> `frontend/apps/tower/src/case/intelHistory.test.tsx`

#### C.22 COPY `frontend/src/features/intel/intelRange.params.test.tsx` -> `frontend/apps/tower/src/case/intelRange.params.test.tsx`

#### C.23 COPY `frontend/src/features/intel/parseBrief.test.ts` -> `frontend/apps/tower/src/case/parseBrief.test.ts`

#### C.24 COPY `frontend/src/features/intel/parseBrief.ts` -> `frontend/apps/tower/src/case/parseBrief.ts`

#### C.25 COPY `frontend/src/features/intel/placementPath.test.ts` -> `frontend/apps/tower/src/case/placementPath.test.ts`

#### C.26 COPY `frontend/src/features/intel/placementPath.ts` -> `frontend/apps/tower/src/case/placementPath.ts`

#### C.27 COPY `frontend/src/features/intel/specialists/CycleTimeline.test.tsx` -> `frontend/apps/tower/src/case/specialists/CycleTimeline.test.tsx`

#### C.28 COPY `frontend/src/features/intel/specialists/CycleTimeline.tsx` -> `frontend/apps/tower/src/case/specialists/CycleTimeline.tsx`

#### C.29 COPY `frontend/src/features/intel/specialists/FusionStrip.test.tsx` -> `frontend/apps/tower/src/case/specialists/FusionStrip.test.tsx`

#### C.30 COPY `frontend/src/features/intel/specialists/FusionStrip.tsx` -> `frontend/apps/tower/src/case/specialists/FusionStrip.tsx`

#### C.31 COPY `frontend/src/features/intel/specialists/HealthTiles.tsx` -> `frontend/apps/tower/src/case/specialists/HealthTiles.tsx`

#### C.32 COPY `frontend/src/features/intel/specialists/IntelTabs.tsx` -> `frontend/apps/tower/src/case/specialists/IntelTabs.tsx`

#### C.33 COPY `frontend/src/features/intel/specialists/PanelNow.test.tsx` -> `frontend/apps/tower/src/case/specialists/PanelNow.test.tsx`

#### C.34 COPY `frontend/src/features/intel/specialists/PanelNow.tsx` -> `frontend/apps/tower/src/case/specialists/PanelNow.tsx`

#### C.35 COPY `frontend/src/features/intel/specialists/SpecialistsPage.test.tsx` -> `frontend/apps/tower/src/case/specialists/SpecialistsPage.test.tsx`

#### C.36 COPY `frontend/src/features/intel/specialists/SpecialistsPage.tsx` -> `frontend/apps/tower/src/case/specialists/SpecialistsPage.tsx`

#### C.37 COPY `frontend/src/features/intel/specialists/specialistCache.ts` -> `frontend/apps/tower/src/case/specialists/specialistCache.ts`

#### C.38 COPY `frontend/src/features/intel/specialists/specialistCycle.test.ts` -> `frontend/apps/tower/src/case/specialists/specialistCycle.test.ts`

#### C.39 COPY `frontend/src/features/intel/specialists/specialistCycle.ts` -> `frontend/apps/tower/src/case/specialists/specialistCycle.ts`

#### C.40 COPY `frontend/src/features/intel/specialists/specialists.css` -> `frontend/apps/tower/src/case/specialists/specialists.css`

#### C.41 COPY `frontend/src/features/intel/specialists/useSpecialistCycles.test.tsx` -> `frontend/apps/tower/src/case/specialists/useSpecialistCycles.test.tsx`

#### C.42 COPY `frontend/src/features/intel/specialists/useSpecialistCycles.ts` -> `frontend/apps/tower/src/case/specialists/useSpecialistCycles.ts`

#### C.43 COPY `frontend/src/features/intel/useBriefs.ts` -> `frontend/apps/tower/src/case/useBriefs.ts`

#### C.44 COPY `frontend/src/features/intel/useGatedAttempts.test.tsx` -> `frontend/apps/tower/src/case/useGatedAttempts.test.tsx`

#### C.45 COPY `frontend/src/features/intel/useGatedAttempts.ts` -> `frontend/apps/tower/src/case/useGatedAttempts.ts`

#### C.46 COPY `frontend/src/features/intel/useSignalEvents.ts` -> `frontend/apps/tower/src/case/useSignalEvents.ts`

#### C.47 COPY `frontend/src/features/intel/useSignalRange.test.tsx` -> `frontend/apps/tower/src/case/useSignalRange.test.tsx`

#### C.48 COPY `frontend/src/features/intel/useSignalRange.ts` -> `frontend/apps/tower/src/case/useSignalRange.ts`

### Run step C

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U04-tower-scaffold.md C`
   - Expect: 48 `OP C.<n> COPY` lines, then `APPLY C ok ops=48 files-written=48 moved=0 deleted=0`.
2. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U04-tower-scaffold.md C`
   - Expect: 48 `STAGED A frontend/apps/tower/src/case/...` lines, then
     `COMMIT C ok sha=<sha> files=48`.

#### C COMMIT

```message
chore(tower): copy the intel pages into apps/tower

A byte copy of the 48 files under frontend/src/features/intel to
frontend/apps/tower/src/case, so every blob matches its source and
the copy can be checked by hash. Nothing imports the copy yet, and
the terminal keeps its own until the removal unit.

Step C of U04 in tasks/tower-plan.md.
```

---

## Step K (prefactor): Tower's TypeScript, Vitest, and ESLint configuration

#### K.1 CREATE `frontend/tsconfig.tower.json`

```file
{
  "compilerOptions": {
    "tsBuildInfoFile": "./node_modules/.tmp/tsconfig.tower.tsbuildinfo",
    "target": "es2023",
    "lib": ["ES2023", "DOM"],
    "module": "esnext",
    "types": ["vite/client"],
    "allowArbitraryExtensions": true,
    "skipLibCheck": true,

    /* Bundler mode */
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "verbatimModuleSyntax": true,
    "moduleDetection": "force",
    "noEmit": true,
    "jsx": "react-jsx",
    "paths": { "@booksmart/kit/*": ["./packages/kit/src/*"] },

    /* Linting */
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "erasableSyntaxOnly": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["apps/tower/src", "packages/kit/src/test/setup.ts"]
}
```

#### K.2 EDIT `frontend/tsconfig.json`

```find
    { "path": "./tsconfig.kit.json" },
```

```replace
    { "path": "./tsconfig.kit.json" },
    { "path": "./tsconfig.tower.json" },
```

#### K.3 EDIT `frontend/vitest.config.ts`

```find
      { extends: true, test: { name: 'kit', include: ['packages/kit/src/**/*.test.{ts,tsx}'] } },
```

```replace
      { extends: true, test: { name: 'kit', include: ['packages/kit/src/**/*.test.{ts,tsx}'] } },
      { extends: true, test: { name: 'tower', include: ['apps/tower/src/**/*.test.{ts,tsx}'] } },
```

#### K.4 EDIT `frontend/eslint.config.js`

```find
  { ignores: ['dist', '.artifacts', 'node_modules'] },
```

```replace
  { ignores: ['dist', '.artifacts', 'node_modules', 'apps/tower/dist', 'apps/tower/dist.next', 'apps/tower/dist.rollback'] },
```

#### K.5 EDIT `frontend/eslint.config.js`

```find
  {
    files: ['scripts/**/*.mjs'],
```

```replace
  {
    files: ['apps/tower/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': ['error', {
        patterns: [{
          regex: '(^|/)(src|packages)/',
          message: 'Tower imports the kit as @booksmart/kit/<path> and never imports the terminal (tasks/tower-plan.md, TD2).',
        }],
      }],
    },
  },
  {
    files: ['scripts/**/*.mjs'],
```

### Run step K

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U04-tower-scaffold.md K`
   - Expect: `APPLY K ok ops=5 files-written=4 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs vitest --project tower apps/tower/src/case/specialists/CycleTimeline.test.tsx apps/tower/src/case/specialists/FusionStrip.test.tsx apps/tower/src/case/specialists/PanelNow.test.tsx apps/tower/src/case/specialists/SpecialistsPage.test.tsx apps/tower/src/case/specialists/specialistCycle.test.ts apps/tower/src/case/specialists/useSpecialistCycles.test.tsx apps/tower/src/case/decision.test.ts apps/tower/src/case/gatedAttempt.test.ts apps/tower/src/case/parseBrief.test.ts apps/tower/src/case/placementPath.test.ts apps/tower/src/case/intelHistory.test.tsx`
   - Expect: every file line carries `|tower|`; then `Test Files  11 passed (11)`,
     `Tests  129 passed (129)`, `CHECK vitest exit=0`. Measured at 11,170 to 15,084 ms.
   - A `stderr |` block from `SpecialistsPage.test.tsx` holding `[specialists] query failed` and
     `message: 'ws cold start'` is expected: that test feeds the page a failing query on purpose.
     The pass is the summary lines, not a quiet log.
3. `node tasks/tower-plan/check.mjs vitest --project tower apps/tower/src/case/GatedAttempts.test.tsx apps/tower/src/case/IntelPage.summary.test.tsx apps/tower/src/case/SignalBoard.bias.test.tsx apps/tower/src/case/SignalBoard.columnStatus.test.tsx apps/tower/src/case/SignalBoard.decisionSource.test.tsx apps/tower/src/case/SignalBoard.placement.test.tsx apps/tower/src/case/SignalBoard.range.test.tsx apps/tower/src/case/SignalBoard.test.tsx apps/tower/src/case/intelRange.params.test.tsx apps/tower/src/case/useGatedAttempts.test.tsx apps/tower/src/case/useSignalRange.test.tsx`
   - Expect: every file line carries `|tower|`; then `Test Files  11 passed (11)`,
     `Tests  88 passed (88)`, `CHECK vitest exit=0`. Measured at 16,300 ms.
4. `node tasks/tower-plan/check.mjs eslint eslint.config.js vitest.config.ts`
   - Expect: no problem lines, then `CHECK eslint exit=0`. Measured at 2,500 to 6,300 ms warm.
     The orchestrating session warms ESLint before dispatch, because a cold first run took over
     25,000 ms; if this one still ends `CHECK eslint TIMEOUT`, that is a STOP: report it.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U04-tower-scaffold.md K`
   - Expect: `STAGED M frontend/eslint.config.js`, `STAGED M frontend/tsconfig.json`,
     `STAGED A frontend/tsconfig.tower.json`, `STAGED M frontend/vitest.config.ts`, then
     `COMMIT K ok sha=<sha> files=4`.

#### K COMMIT

```message
build(tower): configure tower's typecheck, tests and lint

tsconfig.tower.json checks apps/tower/src with the kit alias, Vitest
gains a tower project, and ESLint refuses an import from Tower into
the terminal or into the kit by a relative path. The copied Intel
tests now run as the tower project.

Step K of U04 in tasks/tower-plan.md.
```

---

## Step R (red): the shell's test

#### R.1 CREATE `frontend/apps/tower/src/app/TowerApp.test.tsx`

```file
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { useConnectionStore } from '@booksmart/kit/store/connection';
import { TowerRouter, TowerRoutes } from './TowerApp';

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <TowerRoutes />
    </MemoryRouter>,
  );
}

async function rail() {
  return within(await screen.findByRole('navigation', { name: 'Tower pages' }));
}

// By name: a copied page's module headers also count as banners in jsdom.
function topBar() {
  return screen.findByRole('banner', { name: 'BookSmart Tower' });
}

describe("Tower's shell", () => {
  beforeEach(() => useConnectionStore.getState().reset());
  afterEach(() => window.history.replaceState(null, '', '/'));

  it('opens GC CASE at the root', async () => {
    renderAt('/');
    const link = (await rail()).getByRole('link', { name: 'CASE' });
    expect(link).toHaveAttribute('aria-current', 'page');
    expect(link).toHaveAttribute('href', '/gc/case');
  });

  it('groups CASE and SPECS under the discretionary desk', async () => {
    renderAt('/gc/case');
    const desk = (await rail()).getByRole('group', { name: 'Discretionary desk' });
    expect(within(desk).getAllByRole('link').map((a) => a.textContent)).toEqual(['CASE', 'SPECS']);
  });

  it("sends an unknown page to the same product's CASE", async () => {
    renderAt('/es/nope');
    const link = (await rail()).getByRole('link', { name: 'CASE' });
    expect(link).toHaveAttribute('aria-current', 'page');
    expect(link).toHaveAttribute('href', '/es/case');
  });

  it("sends an unknown product to GC's CASE", async () => {
    renderAt('/xx/specialists');
    const link = (await rail()).getByRole('link', { name: 'CASE' });
    expect(link).toHaveAttribute('aria-current', 'page');
    expect(link).toHaveAttribute('href', '/gc/case');
  });

  it('keeps the page when the product changes', async () => {
    renderAt('/nq/specialists');
    const products = within(await screen.findByRole('navigation', { name: 'Product' }));
    expect(products.getByRole('link', { name: 'GC' })).toHaveAttribute('href', '/gc/specialists');
    expect(products.getByRole('link', { name: 'ES' })).toHaveAttribute('href', '/es/specialists');
    expect(products.getByRole('link', { name: 'NQ' })).toHaveAttribute('aria-current', 'page');
  });

  it("links TERMINAL to the same product's chart", async () => {
    renderAt('/es/case');
    expect((await rail()).getByRole('link', { name: 'TERMINAL' })).toHaveAttribute('href', '/es/chart');
  });

  it('names the desk and the page in the top bar', async () => {
    renderAt('/gc/specialists');
    expect(await topBar()).toHaveTextContent('Discretionary desk / SPECS');
  });

  it("shows the active product's connection state, not GC's", async () => {
    renderAt('/es/case');
    expect(within(await topBar()).getByText('CONNECTED')).toBeInTheDocument();
  });

  it('serves every route under /tower and leaves TERMINAL outside it', async () => {
    window.history.pushState(null, '', '/tower/nq/specialists');
    render(<TowerRouter />);
    const r = await rail();
    expect(r.getByRole('link', { name: 'SPECS' })).toHaveAttribute('aria-current', 'page');
    expect(r.getByRole('link', { name: 'CASE' })).toHaveAttribute('href', '/tower/nq/case');
    expect(r.getByRole('link', { name: 'TERMINAL' })).toHaveAttribute('href', '/nq/chart');
  });
});
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U04-tower-scaffold.md R`
   - Expect: `APPLY R ok ops=1 files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs vitest --project tower apps/tower/src/app/TowerApp.test.tsx`
   - This must FAIL, because `TowerApp.tsx` doesn't exist yet. Expect, in this order:
     `FAIL  |tower| apps/tower/src/app/TowerApp.test.tsx`, then
     `Error: Failed to resolve import "./TowerApp" from "apps/tower/src/app/TowerApp.test.tsx". Does the file exist?`,
     then `Test Files  1 failed (1)`, `Tests  no tests`, and `CHECK vitest exit=1`. Measured at
     3,700 to 4,800 ms.
   - Any other failure (a different error line, a count of tests, exit 0) is a STOP.
3. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U04-tower-scaffold.md R`
   - Expect: `STAGED A frontend/apps/tower/src/app/TowerApp.test.tsx`, then
     `COMMIT R ok sha=<sha> files=1`.

#### R COMMIT

```message
test(tower): pin tower's routes, rail and top bar

Nine cases against the shell that doesn't exist yet: / opens GC CASE,
an unknown page goes to the product's CASE and an unknown product to
GC's, the rail groups CASE and SPECS under the discretionary desk,
product links keep the page, TERMINAL leaves /tower for the product's
chart, and the top bar names the page and the active product's
connection state. Red: TowerApp.tsx doesn't exist.

Step R of U04 in tasks/tower-plan.md.
```

---

## Step G (green): the shell

#### G.1 CREATE `frontend/apps/tower/src/app/pages.ts`

```file
import type { ComponentType } from 'react';
import { LayoutGrid, Scale, type LucideIcon } from 'lucide-react';
import { IntelPage } from '../case/IntelPage';
import { SpecialistsPage } from '../case/specialists/SpecialistsPage';

/** One routed Tower page. */
interface TowerPage {
  slug: string;
  label: string;
  desk: string;
  icon: LucideIcon;
  Page: ComponentType;
}

/** Tower's pages in rail order (TO7). The rail groups them by desk. */
export const PAGES: readonly TowerPage[] = [
  { slug: 'case', label: 'CASE', desk: 'Discretionary desk', icon: Scale, Page: IntelPage },
  { slug: 'specialists', label: 'SPECS', desk: 'Discretionary desk', icon: LayoutGrid, Page: SpecialistsPage },
];

/** The page a route slug names, or `undefined`. */
export function pageOf(slug: string | undefined): TowerPage | undefined {
  return PAGES.find((p) => p.slug === slug);
}
```

#### G.2 CREATE `frontend/apps/tower/src/app/providers.tsx`

```file
import { useEffect, useState, type ReactNode } from 'react';
import { DataSourceContext } from '@booksmart/kit/app/dataSourceContext';
import { ToastProvider } from '@booksmart/kit/components/Toast';
import { clearSession, currentValidToken } from '@booksmart/kit/services/auth/session';
import type { DataSource } from '@booksmart/kit/services/datasource/DataSource';
import { MockDataSource } from '@booksmart/kit/services/datasource/MockDataSource';
import { WebSocketDataSource } from '@booksmart/kit/services/datasource/WebSocketDataSource';
import { MockOrchestrator } from '@booksmart/kit/services/mock/orchestrator';
import { useConnectionStore } from '@booksmart/kit/store/connection';
import { initTheme } from '@booksmart/kit/theme/theme';
import { initUiScale } from '@booksmart/kit/theme/uiScale';

/** Boots the theme and UI-scale runtimes. StrictMode-safe. */
function ThemeBoot({ children }: { children: ReactNode }) {
  useEffect(() => {
    const stopTheme = initTheme();
    const stopScale = initUiScale();
    return () => {
      stopTheme();
      stopScale();
    };
  }, []);
  return children;
}

/** Theme and toast, around everything else. */
export function Providers({ children }: { children: ReactNode }) {
  return (
    <ThemeBoot>
      <ToastProvider>{children}</ToastProvider>
    </ThemeBoot>
  );
}

/**
 * Creates Tower's data source, mock or live, inside an effect so StrictMode's double mount
 * leaves one. TowerProductProvider sets its topics. No settings sync and no heatmap column.
 */
export function TowerDataSourceProvider({ children }: { children: ReactNode }) {
  const [ds, setDs] = useState<DataSource | null>(null);

  useEffect(() => {
    let source: DataSource;
    let stopMock = () => {};
    if (import.meta.env.VITE_USE_MOCK === 'true') {
      const mockDs = new MockDataSource({
        onSnapshot: (p, s) => useConnectionStore.getState().setSnapshot(p, s),
      });
      const orch = new MockOrchestrator(mockDs, { demo: import.meta.env.VITE_MOCK_DEMO_MODE === 'true' });
      // As the terminal: the replay seeds the latest frames, `?live=0` stops the live stream.
      orch.replay();
      if (new URLSearchParams(window.location.search).get('live') !== '0') {
        orch.start();
        stopMock = () => orch.stop();
      }
      source = mockDs;
    } else {
      source = new WebSocketDataSource({
        token: currentValidToken() ?? undefined,
        onUnauthorized: () => clearSession(),
      });
    }
    // One null-to-source transition per mount, as in the terminal's DataSourceProvider.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setDs(source);
    return () => {
      stopMock();
      source.destroy();
      setDs(null);
    };
  }, []);

  if (!ds) return <div className="ds-boot" aria-hidden="true" />;
  return <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>;
}
```

#### G.3 CREATE `frontend/apps/tower/src/app/TowerProductProvider.tsx`

```file
import { useEffect, useMemo, useState, type ReactNode } from 'react';
import { useParams } from 'react-router';
import { useDataSource } from '@booksmart/kit/app/dataSourceContext';
import { ProductContext, type ProductContextValue } from '@booksmart/kit/products/productContext';
import { routeProduct } from '@booksmart/kit/products/registry';
import { tolerateTopicError } from '@booksmart/kit/services/ws/subscribeSafety';
import { useConnectionStore } from '@booksmart/kit/store/connection';
import { setActiveProductForTint } from '@booksmart/kit/theme/theme';
import type { ContractEventType } from '@booksmart/kit/types/events';
import { parseProductFacts } from '@booksmart/kit/types/guards';

/** What CASE and SPECS subscribe to (tasks/tower-plan.md, W12). */
const TOWER_TOPICS: readonly ContractEventType[] = ['KILLZONE_UPDATE', 'SIGNAL_CREATED', 'SIGNAL_UPDATED', 'MARKET_BRIEF'];

/**
 * Tower's product hub: the routed product, its topics and its HELLO facts. Only the active
 * product is subscribed. `closes` stays empty because no Tower page reads it.
 */
export function TowerProductProvider({ children }: { children: ReactNode }) {
  const ds = useDataSource();
  const params = useParams();
  const active = routeProduct(params.product);
  const section = params.page;
  const [facts, setFacts] = useState<ProductContextValue['facts']>({});

  useEffect(() => {
    setActiveProductForTint(active);
  }, [active]);

  useEffect(() => {
    void ds.replaceTopics(active, TOWER_TOPICS).catch(tolerateTopicError);
  }, [ds, active]);

  useEffect(() => {
    let seeded = false;
    const apply = (raw: unknown) => {
      const f = parseProductFacts(raw);
      if (f) setFacts((prev) => ({ ...prev, [active]: f }));
    };
    const seed = () => {
      if (seeded) return;
      seeded = true;
      void ds
        .request<{ product?: unknown }>(active, 'get_hello')
        .then((r) => apply(r?.product))
        .catch(() => {
          seeded = false;
        });
    };
    const stopHello = ds.subscribe(active, 'HELLO', (ev) => apply((ev as { product?: unknown }).product));
    if (ds.connectionState(active).state === 'connected') seed();
    const stopState = useConnectionStore.subscribe((s) => {
      if (s.byProduct[active]?.state === 'connected') seed();
    });
    return () => {
      stopHello();
      stopState();
    };
  }, [ds, active]);

  const value = useMemo<ProductContextValue>(
    () => ({ active, section, facts, closes: {} }),
    [active, section, facts],
  );
  return <ProductContext.Provider value={value}>{children}</ProductContext.Provider>;
}
```

#### G.4 CREATE `frontend/apps/tower/src/app/TowerShell.tsx`

```file
import { Fragment } from 'react';
import { NavLink, Outlet, useParams } from 'react-router';
import { ChartCandlestick } from 'lucide-react';
import { useProduct } from '@booksmart/kit/products/productContext';
import { isProductEnabled, PRODUCTS } from '@booksmart/kit/products/registry';
import { useSignalFeed } from '@booksmart/kit/signals/useSignalFeed';
import { useConnectionStore } from '@booksmart/kit/store/connection';
import { PAGES, pageOf } from './pages';
import './tower.css';

const DESKS = [...new Set(PAGES.map((p) => p.desk))];

/** Tower's frame: the top bar, the rail grouped by desk, and the routed page. */
export function TowerShell() {
  const { active, facts } = useProduct();
  const page = pageOf(useParams().page) ?? PAGES[0];
  const state = useConnectionStore((s) => s.byProduct[active]?.state ?? 'idle');
  // The shared signal store is filled here, at the shell, as the terminal's App does.
  useSignalFeed(active, facts[active]?.root_symbol ?? null);

  return (
    <div className="tw-shell">
      <header className="tw-top" aria-label="BookSmart Tower">
        <span className="tw-brand">BOOKSMART · TOWER</span>
        <span className="tw-crumb">
          <b>{page.desk}</b> / {page.label}
        </span>
        <nav className="tw-products" aria-label="Product">
          {PRODUCTS.filter((p) => isProductEnabled(p.id)).map((p) => (
            <NavLink
              key={p.id}
              to={`/${p.id}/${page.slug}`}
              className={({ isActive }) => `tw-prod${isActive ? ' on' : ''}`}
            >
              {p.id.toUpperCase()}
            </NavLink>
          ))}
        </nav>
        <span className={`tw-conn${state === 'connected' ? '' : ' warn'}`}>{state.toUpperCase()}</span>
      </header>
      <nav className="tw-rail" aria-label="Tower pages">
        {DESKS.map((desk, i) => (
          <Fragment key={desk}>
            {i > 0 && <div className="tw-rhr" aria-hidden="true" />}
            <div className="tw-rg" role="group" aria-label={desk}>
              {PAGES.filter((p) => p.desk === desk).map((p) => {
                const Icon = p.icon;
                return (
                  <NavLink
                    key={p.slug}
                    to={`/${active}/${p.slug}`}
                    className={({ isActive }) => `tw-rb${isActive ? ' on' : ''}`}
                  >
                    <Icon size={15} strokeWidth={1.6} aria-hidden="true" />
                    <span>{p.label}</span>
                  </NavLink>
                );
              })}
            </div>
          </Fragment>
        ))}
        <div className="tw-rsp" />
        <div className="tw-rg">
          {/* The terminal is another app, so this is a full page load, not a route (TO10). */}
          <a className="tw-rb" href={`/${active}/chart`}>
            <ChartCandlestick size={15} strokeWidth={1.6} aria-hidden="true" />
            <span>TERMINAL</span>
          </a>
        </div>
      </nav>
      <main className="tw-main">
        <Outlet />
      </main>
    </div>
  );
}
```

#### G.5 CREATE `frontend/apps/tower/src/app/tower.css`

```file
/* Tower's frame (tasks/tower-plan.md, W83 to W85). Colour, type, radius and motion are tokens;
   geometry is px, as in the terminal's shell.css. The copied pages use .page, .dash and .grid. */
.tw-shell{display:grid;grid-template:auto 1fr / 56px 1fr;height:100vh}

.tw-top{grid-column:1/3;display:flex;align-items:center;gap:14px;height:46px;padding:0 14px;background:var(--bg1);border-bottom:1px solid var(--line);font-family:var(--font-mono);white-space:nowrap;overflow:hidden}
.tw-brand{font-weight:600;letter-spacing:.08em;font-size:var(--fs1)}
.tw-crumb{font-size:var(--fs4);letter-spacing:.1em;color:var(--ink-low)}
.tw-crumb b{font-weight:500;color:var(--ink-mid)}
.tw-products{display:flex;gap:2px;margin-left:auto;padding:2px;background:var(--bg3);border-radius:var(--radius4)}
.tw-prod{padding:3px 10px;border-radius:var(--radius3);font-size:var(--fs4);letter-spacing:.1em;color:var(--ink-mid)}
.tw-prod:hover{background:var(--bg2)}
.tw-prod.on{background:var(--bg1);box-shadow:inset 0 0 0 1px var(--line);color:var(--accent)}
.tw-conn{font-size:var(--fs5);letter-spacing:.12em;color:var(--ink)}
.tw-conn.warn{color:var(--warn)}

.tw-rail{display:flex;flex-direction:column;align-items:center;gap:2px;padding:10px 0;background:var(--bg1);border-right:1px solid var(--line)}
.tw-rg{display:flex;flex-direction:column;align-items:center;gap:2px}
.tw-rhr{width:28px;height:1px;margin:6px 0;background:var(--line)}
.tw-rsp{flex:1}
.tw-rb{display:flex;flex-direction:column;align-items:center;gap:3px;width:48px;padding:7px 0 6px;border-radius:var(--radius5);color:var(--ink-low)}
.tw-rb span{font-size:var(--fs6);letter-spacing:.08em;font-family:var(--font-mono)}
.tw-rb:hover{color:var(--ink-mid);background:var(--bg2)}
.tw-rb.on{color:color-mix(in srgb,var(--accent) 72%,var(--ink));background:color-mix(in srgb,var(--accent) 14%,transparent)}

.tw-main{position:relative;overflow:hidden;background:var(--bg0)}
.page{position:absolute;inset:0;display:flex;flex-direction:column}
@media (prefers-reduced-motion:no-preference){.page{animation:tw-pagefade var(--motion-page) ease}@keyframes tw-pagefade{from{opacity:.4}to{opacity:1}}}
.dash{flex:1;overflow-y:auto;overflow-x:hidden}
.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:10px;padding:14px 16px 24px}
.ds-boot{position:fixed;inset:0;background:var(--bg0)}
```

#### G.6 CREATE `frontend/apps/tower/src/app/TowerApp.tsx`

```file
import { BrowserRouter, Navigate, Route, Routes, useParams } from 'react-router';
import { isRoutableProduct } from '@booksmart/kit/products/registry';
import { AuthGate } from '@booksmart/kit/shell/AuthGate';
import { pageOf } from './pages';
import { Providers, TowerDataSourceProvider } from './providers';
import { TowerProductProvider } from './TowerProductProvider';
import { TowerShell } from './TowerShell';

/** The layout route: providers, the auth gate, the data source, the product hub, the shell. */
function TowerApp() {
  return (
    <Providers>
      <AuthGate>
        <TowerDataSourceProvider>
          <TowerProductProvider>
            <TowerShell />
          </TowerProductProvider>
        </TowerDataSourceProvider>
      </AuthGate>
    </Providers>
  );
}

/** An unknown product goes to GC's CASE, and an unknown page to the same product's CASE. */
function PageRoute() {
  const { product, page } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/case" replace />;
  const found = pageOf(page);
  if (!found) return <Navigate to={`/${product}/case`} replace />;
  return <found.Page />;
}

export function TowerRoutes() {
  return (
    <Routes>
      <Route element={<TowerApp />}>
        <Route path="/:product/:page" element={<PageRoute />} />
        <Route path="*" element={<Navigate to="/gc/case" replace />} />
      </Route>
    </Routes>
  );
}

/** Tower is served under /tower/ (TD5), so every route and link carries the basename. */
export function TowerRouter() {
  return (
    <BrowserRouter basename="/tower">
      <TowerRoutes />
    </BrowserRouter>
  );
}
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U04-tower-scaffold.md G`
   - Expect: `APPLY G ok ops=6 files-written=6 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs vitest --project tower apps/tower/src/app/TowerApp.test.tsx`
   - Expect: `✓ |tower| apps/tower/src/app/TowerApp.test.tsx (9 tests)`, `Test Files  1 passed (1)`,
     `Tests  9 passed (9)`, `CHECK vitest exit=0`. Measured at about 12,000 ms.
   - A `stderr |` block holding `[specialists] query failed` and `MockDataSource disposed` may
     appear, or may not: a page's query can land after the test unmounted it. The pass is the
     summary lines.
3. `node tasks/tower-plan/check.mjs eslint apps/tower/src/app`
   - Expect: no problem lines, then `CHECK eslint exit=0`. Measured at 7,400 ms.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U04-tower-scaffold.md G`
   - Expect: six `STAGED A frontend/apps/tower/src/app/...` lines, then
     `COMMIT G ok sha=<sha> files=6`.

#### G COMMIT

```message
feat(tower): add tower's shell with case and specs

Routes /:product/case and /:product/specialists under one layout,
with / and any unknown product going to /gc/case and an unknown page
to the product's CASE. The rail groups CASE and SPECS under the
discretionary desk and ends with TERMINAL, a full page load into the
terminal. The top bar names the page, links each product to the same
page, and shows the active product's connection state. Tower opens
one connection, for the active product, on four topics.

Step G of U04 in tasks/tower-plan.md.
```

---

## Step E (green): the entry point and the Vite build

#### E.1 CREATE `frontend/apps/tower/index.html`

```file
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>BookSmart Tower</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

#### E.2 CREATE `frontend/apps/tower/src/main.tsx`

```file
// Self-hosted fonts, as the terminal loads them (D21).
import '@fontsource-variable/jetbrains-mono/index.css';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@booksmart/kit/theme/tokens.css';
import '@booksmart/kit/theme/base.css';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { applyStoredTheme } from '@booksmart/kit/theme/theme';
import { applyStoredUiScale } from '@booksmart/kit/theme/uiScale';
import { TowerRouter } from './app/TowerApp';

// The theme and UI scale the terminal's settings stored, before first paint.
applyStoredTheme();
applyStoredUiScale();

const rootEl = document.getElementById('root');
if (!rootEl) throw new Error('#root element missing');

createRoot(rootEl).render(
  <StrictMode>
    <TowerRouter />
  </StrictMode>,
);
```

#### E.3 CREATE `frontend/apps/tower/src/vite-env.d.ts`

```file
/// <reference types="vite/client" />

// Typed build-time env, the terminal's keys without its app version.
interface ImportMetaEnv {
  /** `"true"` swaps the WebSocket data source for the offline MockDataSource (D24). */
  readonly VITE_USE_MOCK?: string;
  /** Dev override for the active product's WS URL. */
  readonly VITE_WS_URL?: string;
  /** `"true"` (mock only) enables scripted demo drama. */
  readonly VITE_MOCK_DEMO_MODE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
```

#### E.4 CREATE `frontend/apps/tower/vite.config.ts`

```file
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Tower is served at /tower/ (TD5). Its root is this directory, and it shares frontend/'s
// node_modules, public/ and the kit. It builds into apps/tower/dist.
export default defineConfig({
  root: fileURLToPath(new URL('.', import.meta.url)),
  base: '/tower/',
  publicDir: fileURLToPath(new URL('../../public', import.meta.url)),
  plugins: [react()],
  resolve: {
    alias: { '@booksmart/kit': fileURLToPath(new URL('../../packages/kit/src', import.meta.url)) },
  },
  server: {
    port: 5174,
    strictPort: true,
    // The terminal's dev proxy, for the same reason: see frontend/vite.config.ts.
    proxy: {
      '/ws': {
        target: 'https://localhost',
        ws: true,
        changeOrigin: true,
        secure: false,
        headers: { Origin: 'https://localhost' },
      },
    },
  },
})
```

#### E.5 EDIT `frontend/tsconfig.node.json`

```find
  "include": ["vite.config.ts"]
```

```replace
  "include": ["vite.config.ts", "apps/tower/vite.config.ts"]
```

#### E.6 EDIT `frontend/knip.json`

```find
  "project": ["src/**/*.{ts,tsx}", "packages/kit/src/**/*.{ts,tsx}", "scripts/**/*.mjs"],
```

```replace
  "project": ["src/**/*.{ts,tsx}", "packages/kit/src/**/*.{ts,tsx}", "apps/tower/src/**/*.{ts,tsx}", "scripts/**/*.mjs"],
```

Only the `project` glob changes. Don't add an `entry` list: knip finds both apps' `main.tsx` without
one, and an explicit list adds two "Remove redundant entry pattern" hints (W92).

#### E.7 EDIT `frontend/package.json`

```find
    "dev": "vite",
    "build": "tsc -b && vite build",
```

```replace
    "dev": "vite",
    "dev:tower": "vite --config apps/tower/vite.config.ts",
    "build": "tsc -b && vite build",
    "build:tower": "tsc -b && vite build --config apps/tower/vite.config.ts",
```

### Run step E

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U04-tower-scaffold.md E`
   - Expect: `APPLY E ok ops=7 files-written=7 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs eslint apps/tower/vite.config.ts apps/tower/src/main.tsx apps/tower/src/vite-env.d.ts`
   - Expect: no problem lines, then `CHECK eslint exit=0`. Measured at 2,700 ms.
3. `node tasks/tower-plan/check.mjs vitest --project tower apps/tower/src/app/TowerApp.test.tsx`
   - Expect: `Tests  9 passed (9)`, `CHECK vitest exit=0`. Measured at 8,800 ms.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U04-tower-scaffold.md E`
   - Expect: `STAGED A` for `frontend/apps/tower/index.html`, `frontend/apps/tower/src/main.tsx`,
     `frontend/apps/tower/src/vite-env.d.ts` and `frontend/apps/tower/vite.config.ts`, `STAGED M`
     for `frontend/knip.json`, `frontend/package.json` and `frontend/tsconfig.node.json`, then
     `COMMIT E ok sha=<sha> files=7`.

#### E COMMIT

```message
build(tower): add tower's entry and vite build

apps/tower/index.html is titled BookSmart Tower, so a smoke can tell
Tower from the terminal's fallback page. apps/tower/vite.config.ts
builds with base /tower/ into apps/tower/dist and serves the dev app
on port 5174. dev:tower and build:tower run it, and knip's project
glob takes in apps/tower/src.

Step E of U04 in tasks/tower-plan.md.
```

---

Then write the report U00-rules.md asks for. The orchestrating session runs `tsc -b`, the full
suite with the title comparison, the `tower` project, `npm run lint`, `npm run knip` and Tower's
build after your report.

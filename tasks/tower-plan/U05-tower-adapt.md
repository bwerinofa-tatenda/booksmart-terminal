# U05: P1, adapt the copied pages to Tower (five commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U05-tower-adapt.md`.

**What and why.** U04 copied the terminal's Intel pages into Tower unchanged, so Tower's CASE and
SPECS pages still carry the terminal's labels and links: the tab strip says INTEL and SPECIALISTS
and links `/<product>/intel`, the strips are titled INTEL and INTEL · SPECIALISTS, and the
specialists page sends an unknown product to `/gc/chart`. This unit makes five commits:

1. **R (red):** a test of the tabs, the titles, and the redirect. It fails, because the pages still
   carry the terminal's labels and links.
2. **G (green):** the tab strip links `/<product>/case` and `/<product>/specialists`, labelled CASE
   and SPECS; the strips are titled CASE and SPECS; the redirect goes to `/gc/case`.
3. **S (presentation):** 20 font sizes in the copied stylesheets that sit below the smallest step
   of the type scale become `var(--fs6)`.
4. **T (test):** the stylesheet sweep in `frontend/src/theme/uiScale.cssContract.test.ts` walks
   Tower's files as well, and fails if any root it walks holds no stylesheet.
5. **H (test):** `frontend/scripts/headless-tower.mjs`, the browser check of Tower. You don't run
   it: it starts a Vite server, which the orchestrating session runs after your report.

The copied file names, component names and CSS class names stay as they are (`IntelPage.tsx`,
`IntelTabs`, `.spc-tab`, `#m-briefs`). Don't change anything under `frontend/packages/`, and under
`frontend/src/` change only the one test file step T names.

---

## Step R (red): the tabs, titles, and redirect

#### R.1 CREATE `frontend/apps/tower/src/app/casePages.test.tsx`

```file
import { beforeEach, describe, expect, it } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router';
import { useConnectionStore } from '@booksmart/kit/store/connection';
import { SpecialistsPage } from '../case/specialists/SpecialistsPage';
import { TowerRoutes } from './TowerApp';

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <TowerRoutes />
    </MemoryRouter>,
  );
}

// The shell renders the rail and the routed page together, so once the rail is up the
// page's tabs are there too, and a missing tab strip fails at once.
async function pageTabs() {
  await screen.findByRole('navigation', { name: 'Tower pages' });
  const tabs = screen.queryByRole('navigation', { name: 'Page tabs' });
  if (!tabs) throw new Error('the page has no navigation named "Page tabs"');
  return within(tabs);
}

// The page's own title: the label anywhere outside a navigation strip.
function pageTitles(label: string) {
  return screen.queryAllByText(label).filter((el) => el.closest('nav') === null);
}

describe('CASE and SPECS in Tower', () => {
  beforeEach(() => useConnectionStore.getState().reset());

  it("tabs between the product's CASE and SPECS", async () => {
    renderAt('/es/case');
    const tabs = await pageTabs();
    expect(tabs.getAllByRole('link').map((a) => a.textContent)).toEqual(['CASE', 'SPECS']);
    expect(tabs.getByRole('link', { name: 'CASE' })).toHaveAttribute('href', '/es/case');
    expect(tabs.getByRole('link', { name: 'SPECS' })).toHaveAttribute('href', '/es/specialists');
  });

  it('titles the case page CASE and marks its tab current', async () => {
    renderAt('/es/case');
    expect((await pageTabs()).getByRole('link', { name: 'CASE' })).toHaveAttribute('aria-current', 'page');
    expect(pageTitles('CASE')).toHaveLength(1);
  });

  it('titles the specialists page SPECS and marks its tab current', async () => {
    renderAt('/nq/specialists');
    expect((await pageTabs()).getByRole('link', { name: 'SPECS' })).toHaveAttribute('aria-current', 'page');
    expect(pageTitles('SPECS')).toHaveLength(1);
  });

  it("sends the specialists page for an unknown product to GC's CASE", () => {
    render(
      <MemoryRouter initialEntries={['/xx/specialists']}>
        <Routes>
          <Route path="/:product/specialists" element={<SpecialistsPage />} />
          <Route path="/gc/case" element={<p>gc case</p>} />
          <Route path="/gc/chart" element={<p>gc chart</p>} />
        </Routes>
      </MemoryRouter>,
    );
    expect(screen.queryByText('gc case'), '/xx/specialists should land on /gc/case').not.toBeNull();
  });
});
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U05-tower-adapt.md R`
   - Expect: `APPLY R ok ops=1 files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs vitest --project tower apps/tower/src/app/casePages.test.tsx`
   - This must FAIL, because the pages still carry the terminal's labels and links. Expect four
     `×` lines, each followed by its reason:
     - three times `→ the page has no navigation named "Page tabs"`;
     - once `→ /xx/specialists should land on /gc/case: expected null not to be null`;
     - then a `Failed Tests 4` section that repeats them: four `FAIL  |tower|
       apps/tower/src/app/casePages.test.tsx > ...` headings, three followed by `Error: the page
       has no navigation named "Page tabs"` and one by `AssertionError: /xx/specialists should
       land on /gc/case: expected null not to be null`, each with a few source lines under it;
     - then `Test Files  1 failed (1)`, `Tests  4 failed (4)` and `CHECK vitest exit=1`.
     Measured at 5,884 ms and 75 lines of output on 2026-09-25.
   - A `stderr |` block holding `[specialists] query failed`, `name: 'Error'` and
     `message: 'MockDataSource disposed'` may appear, or may not: a page's query can land after
     the test unmounted it. It is not a difference.
   - Any other failure (a different reason, a test that passes, exit 0) is a STOP.
3. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U05-tower-adapt.md R`
   - Expect: `STAGED A frontend/apps/tower/src/app/casePages.test.tsx`, then
     `COMMIT R ok sha=<sha> files=1`.

#### R COMMIT

```message
test(tower): pin the case and specs tabs and titles

Four cases against the copied pages: the page tabs link the product's
CASE and SPECS, each page is titled with its own label and marks its
tab current, and the specialists page sends an unknown product to
GC's CASE. Red: the tabs still say INTEL and SPECIALISTS and link the
terminal's intel routes, and the redirect goes to /gc/chart.

Step R of U05 in tasks/tower-plan.md.
```

---

## Step G (green): labels, links, and the redirect

#### G.1 EDIT `frontend/apps/tower/src/case/specialists/IntelTabs.tsx`

```find
/**
 * In-section tab strip INTEL | SPECIALISTS (§5W2 P12) — rendered at the strip level
 * on both the plain Intel dashboard and the Specialists detail so the operator moves
 * between them. Plain routes: `/{product}/intel` and `/{product}/intel/specialists`.
 */
```

```replace
/**
 * The CASE | SPECS tab strip (§5W2 P12), rendered at the strip level on both Tower
 * pages so the trader moves between them. Routes: `/{product}/case` and
 * `/{product}/specialists`.
 */
```

#### G.2 EDIT `frontend/apps/tower/src/case/specialists/IntelTabs.tsx`

```find
export function IntelTabs({ product, active }: { product: ProductId; active: 'intel' | 'specialists' }) {
  return (
    <nav className="spc-tabs" aria-label="Intel tabs">
      <Link
        className={`spc-tab${active === 'intel' ? ' on' : ''}`}
        to={`/${product}/intel`}
        aria-current={active === 'intel' ? 'page' : undefined}
      >
        INTEL
      </Link>
      <Link
        className={`spc-tab${active === 'specialists' ? ' on' : ''}`}
        to={`/${product}/intel/specialists`}
        aria-current={active === 'specialists' ? 'page' : undefined}
      >
        SPECIALISTS
      </Link>
```

```replace
export function IntelTabs({ product, active }: { product: ProductId; active: 'case' | 'specialists' }) {
  return (
    <nav className="spc-tabs" aria-label="Page tabs">
      <Link
        className={`spc-tab${active === 'case' ? ' on' : ''}`}
        to={`/${product}/case`}
        aria-current={active === 'case' ? 'page' : undefined}
      >
        CASE
      </Link>
      <Link
        className={`spc-tab${active === 'specialists' ? ' on' : ''}`}
        to={`/${product}/specialists`}
        aria-current={active === 'specialists' ? 'page' : undefined}
      >
        SPECS
      </Link>
```

#### G.3 EDIT `frontend/apps/tower/src/case/IntelPage.tsx`

```find
 * IntelPage (§5 P9) — the Intel dashboard: a sticky SummaryStrip (INTEL; LATEST
```

```replace
 * IntelPage (§5 P9) — Tower's CASE page: a sticky SummaryStrip (CASE; LATEST
```

#### G.4 EDIT `frontend/apps/tower/src/case/IntelPage.tsx`

```find
 * The shared signal store is populated by `useSignalFeed` mounted ONCE at the
 * persistent shell level (`app/App.tsx`) so the chart's P4b pins stay live off-Intel;
 * this page only READS that store. `useBriefs` + `useSignalEvents` feed the two
 * modules; a 1s clock advances the brief-age labels.
```

```replace
 * The shared signal store is populated by `useSignalFeed` mounted ONCE in Tower's
 * shell (`app/TowerShell.tsx`); this page only READS that store. `useBriefs` +
 * `useSignalEvents` feed the two modules; a 1s clock advances the brief-age labels.
```

#### G.5 EDIT `frontend/apps/tower/src/case/IntelPage.tsx`

```find
  // The signal store is populated by useSignalFeed at the shell level (App.tsx) — this
```

```replace
  // The signal store is populated by useSignalFeed in TowerShell.tsx; this
```

#### G.6 EDIT `frontend/apps/tower/src/case/IntelPage.tsx`

```find
        <SummaryStrip title="INTEL" {...marketStripProps(market)}>
          <IntelTabs product={product} active="intel" />
```

```replace
        <SummaryStrip title="CASE" {...marketStripProps(market)}>
          <IntelTabs product={product} active="case" />
```

#### G.7 EDIT `frontend/apps/tower/src/case/specialists/SpecialistsPage.tsx`

```find
 * SpecialistsPage (§5W2 P12) — the state-of-the-specialists dashboard, the
 * `/{product}/intel/specialists` detail (DetailRoute pattern). Strip: INTEL |
 * SPECIALISTS tabs + a RANGE picker (LIVE = newest cycles + live re-hydrate; RANGE =
```

```replace
 * SpecialistsPage (§5W2 P12) — the state-of-the-specialists dashboard, Tower's SPECS
 * page at `/{product}/specialists`. Strip: CASE | SPECS tabs + a RANGE picker (LIVE =
 * newest cycles + live re-hydrate; RANGE =
```

#### G.8 EDIT `frontend/apps/tower/src/case/specialists/SpecialistsPage.tsx`

```find
          <span className="title">INTEL · SPECIALISTS</span>
```

```replace
          <span className="title">SPECS</span>
```

#### G.9 EDIT `frontend/apps/tower/src/case/specialists/SpecialistsPage.tsx`

```find
  if (!isRoutableProduct(product)) return <Navigate to="/gc/chart" replace />;
```

```replace
  if (!isRoutableProduct(product)) return <Navigate to="/gc/case" replace />;
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U05-tower-adapt.md G`
   - Expect: `APPLY G ok ops=9 files-written=3 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs vitest --project tower apps/tower/src/app/casePages.test.tsx apps/tower/src/app/TowerApp.test.tsx`
   - Expect: `Test Files  2 passed (2)`, `Tests  13 passed (13)`, `CHECK vitest exit=0`. Measured
     at 7,357 ms on 2026-09-25.
   - A `stderr |` block holding `[specialists] query failed`, `name: 'Error'` and
     `message: 'MockDataSource disposed'` may appear, or may not: a page's query can land after
     the test unmounted it. It is not a difference; the pass is the summary lines.
3. `node tasks/tower-plan/check.mjs vitest --project tower apps/tower/src/case/specialists/SpecialistsPage.test.tsx apps/tower/src/case/IntelPage.summary.test.tsx`
   - Expect: `Test Files  2 passed (2)`, `Tests  6 passed (6)`, `CHECK vitest exit=0`. Measured
     at 5,436 ms on 2026-09-25. The `stderr |` block from `SpecialistsPage.test.tsx` holding
     `[specialists] query failed`, `name: 'Error'` and `message: 'ws cold start'` is expected and
     is not a difference: that test makes the query fail on purpose.
4. `node tasks/tower-plan/check.mjs eslint apps/tower/src/app/casePages.test.tsx apps/tower/src/case/IntelPage.tsx apps/tower/src/case/specialists/IntelTabs.tsx apps/tower/src/case/specialists/SpecialistsPage.tsx`
   - Expect: no problem lines, then `CHECK eslint exit=0`. Measured at 6,973 ms on 2026-09-25.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U05-tower-adapt.md G`
   - Expect: `STAGED M` for `frontend/apps/tower/src/case/IntelPage.tsx`,
     `frontend/apps/tower/src/case/specialists/IntelTabs.tsx` and
     `frontend/apps/tower/src/case/specialists/SpecialistsPage.tsx`, then
     `COMMIT G ok sha=<sha> files=3`.

#### G COMMIT

```message
feat(tower): label and route the case and specs pages

The copied tab strip links /:product/case and /:product/specialists,
labelled CASE and SPECS, and the two strips are titled CASE and SPECS.
The specialists page sends an unknown product to /gc/case, a Tower
route. Comments that named the terminal's routes and App.tsx name
Tower's.

Step G of U05 in tasks/tower-plan.md.
```

---

## Step S (presentation): the type-scale floor

Twenty font sizes in the two copied stylesheets are below `--fs6`, the smallest step of the
type scale (`0.53125rem`, `frontend/packages/kit/src/theme/tokens.css`). Each becomes
`var(--fs6)`, and the tab comment names the new labels. This step has no red test: it changes
presentation only, and the grep in its run section is its check.

#### S.1 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.sig-tag { font-size: 0.5rem;
```

```replace
.sig-tag { font-size: var(--fs6);
```

#### S.2 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.sig-date { font-size: 0.5rem;
```

```replace
.sig-date { font-size: var(--fs6);
```

#### S.3 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.dec-verdict, .dec-tier { font-size: 0.5rem !important; }
```

```replace
.dec-verdict, .dec-tier { font-size: var(--fs6) !important; }
```

#### S.4 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.dec-reason { font-size: 0.5rem;
```

```replace
.dec-reason { font-size: var(--fs6);
```

#### S.5 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.dec-gate { display: inline-flex; align-items: center; gap: 3px; font-size: 0.5rem;
```

```replace
.dec-gate { display: inline-flex; align-items: center; gap: 3px; font-size: var(--fs6);
```

#### S.6 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.dec-comp-id { font-size: 0.5rem;
```

```replace
.dec-comp-id { font-size: var(--fs6);
```

#### S.7 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.dec-comp-val { font-size: 0.5rem;
```

```replace
.dec-comp-val { font-size: var(--fs6);
```

#### S.8 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.dec-scale-lbls { display: flex; justify-content: space-between; font-size: 0.4375rem;
```

```replace
.dec-scale-lbls { display: flex; justify-content: space-between; font-size: var(--fs6);
```

#### S.9 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.gat-side { font-size: 0.5rem !important; }
```

```replace
.gat-side { font-size: var(--fs6) !important; }
```

#### S.10 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.sig-recipe { font-size: 0.5rem;
```

```replace
.sig-recipe { font-size: var(--fs6);
```

#### S.11 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.pp-title { font-size: 0.5rem;
```

```replace
.pp-title { font-size: var(--fs6);
```

#### S.12 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.pp-target.crossed { width: auto; height: auto; background: none; color: var(--bull); font-size: 0.5rem;
```

```replace
.pp-target.crossed { width: auto; height: auto; background: none; color: var(--bull); font-size: var(--fs6);
```

#### S.13 EDIT `frontend/apps/tower/src/case/intel.css`

```find
.pp-lbls { display: flex; justify-content: space-between; font-size: 0.4375rem;
```

```replace
.pp-lbls { display: flex; justify-content: space-between; font-size: var(--fs6);
```

#### S.14 EDIT `frontend/apps/tower/src/case/specialists/specialists.css`

```find
in-section tabs (INTEL | SPECIALISTS)
```

```replace
in-section tabs (CASE | SPECS)
```

#### S.15 EDIT `frontend/apps/tower/src/case/specialists/specialists.css`

```find
.spc-degraded-badge { font-size: 0.5rem !important; }
```

```replace
.spc-degraded-badge { font-size: var(--fs6) !important; }
```

#### S.16 EDIT `frontend/apps/tower/src/case/specialists/specialists.css`

```find
.spc-colocated { font-size: 0.5rem !important; }
```

```replace
.spc-colocated { font-size: var(--fs6) !important; }
```

#### S.17 EDIT `frontend/apps/tower/src/case/specialists/specialists.css`

```find
font: inherit; font-size: 0.5rem; letter-spacing: .08em;
```

```replace
font: inherit; font-size: var(--fs6); letter-spacing: .08em;
```

#### S.18 EDIT `frontend/apps/tower/src/case/specialists/specialists.css`

```find
.spc-tl-label { height: 14px; line-height: 14px; font-size: 0.5rem;
```

```replace
.spc-tl-label { height: 14px; line-height: 14px; font-size: var(--fs6);
```

#### S.19 EDIT `frontend/apps/tower/src/case/specialists/specialists.css`

```find
.spc-htile-n { font-size: 0.5rem; }
```

```replace
.spc-htile-n { font-size: var(--fs6); }
```

#### S.20 EDIT `frontend/apps/tower/src/case/specialists/specialists.css`

```find
.spc-htile-metrics span { font-size: 0.46875rem;
```

```replace
.spc-htile-metrics span { font-size: var(--fs6);
```

#### S.21 EDIT `frontend/apps/tower/src/case/specialists/specialists.css`

```find
.spc-htile-tag { font-size: 0.46875rem;
```

```replace
.spc-htile-tag { font-size: var(--fs6);
```

### Run step S

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U05-tower-adapt.md S`
   - Expect: `APPLY S ok ops=21 files-written=2 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs grep "font-size: *0\.(5|4375|46875)rem" frontend/apps`
   - Expect: no match lines, then `CHECK grep exit=1 matches=0`.
3. `node tasks/tower-plan/check.mjs grep "font-size: var\(--fs6\)" frontend/apps/tower/src/case`
   - Expect: 25 match lines, then `CHECK grep exit=0 matches=25`. This is the positive control
     for step 2: the twenty new declarations, plus five in `intel.css` that were already there.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U05-tower-adapt.md S`
   - Expect: `STAGED M` for `frontend/apps/tower/src/case/intel.css` and
     `frontend/apps/tower/src/case/specialists/specialists.css`, then
     `COMMIT S ok sha=<sha> files=2`.

#### S COMMIT

```message
style(tower): lift the copied labels to the type scale

Twenty font sizes in the copied intel and specialists stylesheets sat
below --fs6, the smallest step of the type scale, at 0.5rem, 0.4375rem
and 0.46875rem. Each is var(--fs6) now. The tab-strip comment names
the CASE and SPECS labels.

Step S of U05 in tasks/tower-plan.md.
```

---

## Step T (test): the stylesheet sweep walks Tower

`frontend/src/theme/uiScale.cssContract.test.ts` is the only test that walks the stylesheets. It
walks the terminal and the kit; this step adds Tower's tree, and makes the sweep fail when any
root it walks holds no stylesheet, since a sweep over nothing passes. The guard sits inside the
existing sweep test, so the file keeps its six test titles.

#### T.1 EDIT `frontend/src/theme/uiScale.cssContract.test.ts`

```find
 * This is the enforcement. Every px font-size under `src/` and `packages/kit/src/` must be
 * listed below with the reason it sits outside the scale on purpose. A new one fails this
 * test, and the fix is either `rem` or an entry here saying why not.
```

```replace
 * This is the enforcement. Every px font-size under `src/`, `packages/kit/src/` and
 * `apps/tower/src/` must be listed below with the reason it sits outside the scale on
 * purpose. A new one fails this test, and the fix is either `rem` or an entry here saying
 * why not.
```

#### T.2 EDIT `frontend/src/theme/uiScale.cssContract.test.ts`

```find
const KIT_SRC = join(process.cwd(), 'packages', 'kit', 'src');
/** The trees the sweep walks: the terminal and the shared kit. */
const CSS_ROOTS = [SRC, KIT_SRC];
```

```replace
const KIT_SRC = join(process.cwd(), 'packages', 'kit', 'src');
const TOWER_SRC = join(process.cwd(), 'apps', 'tower', 'src');
/** The trees the sweep walks: the terminal, the shared kit and Tower. */
const CSS_ROOTS = [SRC, KIT_SRC, TOWER_SRC];
```

#### T.3 EDIT `frontend/src/theme/uiScale.cssContract.test.ts`

```find
  it('has no px font-size outside the documented exemptions', () => {
    const offenders = CSS_ROOTS.flatMap((root) =>
```

```replace
  it('has no px font-size outside the documented exemptions', () => {
    // A root with no stylesheet in it would pass the sweep without reading anything.
    for (const root of CSS_ROOTS) {
      expect(cssFiles(root).length, `stylesheets under ${relative(process.cwd(), root)}`).toBeGreaterThan(0);
    }
    const offenders = CSS_ROOTS.flatMap((root) =>
```

### Run step T

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U05-tower-adapt.md T`
   - Expect: `APPLY T ok ops=3 files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs vitest --project terminal src/theme/uiScale.cssContract.test.ts`
   - Expect: `Test Files  1 passed (1)`, `Tests  6 passed (6)`, `CHECK vitest exit=0`. Measured
     at 2,857 ms on 2026-09-25.
3. `node tasks/tower-plan/check.mjs eslint src/theme/uiScale.cssContract.test.ts`
   - Expect: no problem lines, then `CHECK eslint exit=0`. Measured at 1,941 ms on 2026-09-25.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U05-tower-adapt.md T`
   - Expect: `STAGED M	frontend/src/theme/uiScale.cssContract.test.ts`, then
     `COMMIT T ok sha=<sha> files=1`.

#### T COMMIT

```message
test(ui): sweep tower's stylesheets for px font sizes

The rem sweep walked the terminal and the kit. It walks Tower's tree
too, and fails when a root it walks holds no stylesheet, because a
sweep over nothing passes. The guard sits inside the existing sweep
test, so the file keeps its six test titles.

Step T of U05 in tasks/tower-plan.md.
```

---

## Step H (test): the browser check of Tower

`frontend/scripts/headless-tower.mjs` starts Tower's Vite server in mock mode on port 5230, opens
it in a headless browser and checks the shell, both pages, the tabs, and the product switch. It
exits 1 on any failed check, console error, or page error. **Don't run it.** It starts a server
and takes longer than your command limit; the orchestrating session runs it after your report.
The `package.json` line makes it a script entry, which is also how knip finds it.

#### H.1 CREATE `frontend/scripts/headless-tower.mjs`

```file
// Tower's headless check (U05, tasks/tower-plan.md). Boots Tower's dev server in mock mode
// under /tower/ and checks the shell (the root redirect, the title, the rail, the crumb, the
// TERMINAL link), the CASE page, the SPECS page (panel, fusion, timeline, health, time-travel,
// RANGE, the empty state), the tabs both ways and the product switch. A console error or a
// page error fails the run. Screenshots of both pages in both themes go to .artifacts/.
/* global document -- page.evaluate callbacks run in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5230);
const origin = `http://localhost:${PORT}`;
const outDir = path.join(root, '.artifacts');
const VIEWPORT = { width: 1440, height: 900 };
// The mock specialist series sits in May 2026 (as in headless-p12.mjs); a 2019 window is empty.
const RANGE_START = '2026-05-01';
const RANGE_END = '2026-05-31';
const EMPTY_START = '2019-01-01';
const EMPTY_END = '2019-01-02';

const viteBin = path.join(root, 'node_modules', 'vite', 'bin', 'vite.js');
const viteArgs = [viteBin, '--config', path.join('apps', 'tower', 'vite.config.ts'), '--port', String(PORT), '--strictPort'];
const server = spawn(process.execPath, viteArgs, {
  cwd: root,
  stdio: ['ignore', 'pipe', 'pipe'],
  env: { ...process.env, VITE_USE_MOCK: 'true' },
});
let serverLog = '';
server.stdout.on('data', (d) => (serverLog += String(d)));
server.stderr.on('data', (d) => (serverLog += String(d)));

async function waitForServer(url, timeoutMs = 60_000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    try {
      const res = await fetch(url);
      if (res.ok) return;
    } catch {
      /* not up yet */
    }
    await new Promise((r) => setTimeout(r, 300));
  }
  throw new Error(`dev server did not start on ${url}\n--- server log ---\n${serverLog}`);
}

const errors = [];
const failures = [];
let passed = 0;
function check(name, cond) {
  if (cond) {
    passed += 1;
    console.log(`  ok    ${name}`);
  } else {
    failures.push(name);
    console.log(`  FAIL  ${name}`);
  }
}

async function setRange(page, start, end) {
  await page.fill('input[aria-label="Range start"]', start);
  await page.fill('input[aria-label="Range end"]', end);
  await page.locator('.rangepicker .chip', { hasText: 'APPLY' }).click();
  await page.waitForTimeout(700);
}

async function screenshots(page, name) {
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(outDir, `tower-${name}-${theme}.png`) });
  }
  await page.evaluate(() => (document.documentElement.dataset.theme = 'dark'));
}

const pathOf = (page) => new URL(page.url()).pathname;
const squash = (s) => s.replace(/\s+/g, ' ').trim();

let browser;
try {
  await waitForServer(`${origin}/tower/`);
  await mkdir(outDir, { recursive: true });
  browser = await chromium.launch();
  const page = await browser.newPage({ viewport: VIEWPORT, colorScheme: 'dark' });
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[console.error] ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`));

  const rail = page.getByRole('navigation', { name: 'Tower pages' });
  const tabs = page.getByRole('navigation', { name: 'Page tabs' });
  const railLink = (name) => rail.getByRole('link', { name, exact: true });
  const tab = (name) => tabs.getByRole('link', { name, exact: true });

  // ---- the shell, on the root ----
  await page.goto(`${origin}/tower/`, { waitUntil: 'networkidle' });
  await page.waitForSelector('#m-briefs', { timeout: 15_000 });
  check('the root lands on /tower/gc/case', pathOf(page) === '/tower/gc/case');
  check('the document title is BookSmart Tower', (await page.title()) === 'BookSmart Tower');
  check('the rail reads CASE, SPECS, TERMINAL', (await rail.locator('.tw-rb').allInnerTexts()).map(squash).join(',') === 'CASE,SPECS,TERMINAL');
  check('CASE is the current rail page', (await railLink('CASE').getAttribute('aria-current')) === 'page');
  check('TERMINAL links the terminal outside /tower', (await railLink('TERMINAL').getAttribute('href')) === '/gc/chart');
  check('the crumb reads Discretionary desk / CASE', squash(await page.locator('.tw-crumb').innerText()) === 'Discretionary desk / CASE');

  // ---- CASE ----
  check('the CASE strip is titled CASE', squash(await page.locator('.strip .title').innerText()) === 'CASE');
  check('CASE shows the briefs module', (await page.locator('#m-briefs').count()) === 1);
  check('CASE shows the signals module', (await page.locator('#m-signals').count()) === 1);
  check('the page tabs read CASE, SPECS', (await tabs.getByRole('link').allInnerTexts()).map(squash).join(',') === 'CASE,SPECS');
  check('the CASE tab is current', (await tab('CASE').getAttribute('aria-current')) === 'page');
  await screenshots(page, 'case');

  // ---- SPECS, reached through its tab ----
  await tab('SPECS').click();
  await page.waitForSelector('#m-panel-now', { timeout: 15_000 });
  await page.waitForTimeout(1_500); // the three specialist domains hydrate
  check('the SPECS tab goes to /tower/gc/specialists', pathOf(page) === '/tower/gc/specialists');
  check('SPECS is the current rail page', (await railLink('SPECS').getAttribute('aria-current')) === 'page');
  check('the crumb reads Discretionary desk / SPECS', squash(await page.locator('.tw-crumb').innerText()) === 'Discretionary desk / SPECS');
  check('the SPECS strip is titled SPECS', squash(await page.locator('.strip .title').innerText()) === 'SPECS');
  check('the SPECS tab is current', (await tab('SPECS').getAttribute('aria-current')) === 'page');

  // ---- Panel Now ----
  check('panel-now module present', (await page.locator('#m-panel-now').count()) === 1);
  check('flow super-card present', (await page.locator('#m-panel-now .spc-flowcard').count()) === 1);
  check('flow fold has SVI + CUM-DELTA sub-cells', (await page.locator('#m-panel-now .spc-subcell').count()) === 2);
  check('four dimension cards present', (await page.locator('#m-panel-now .spc-card').count()) === 4);
  check('panel-now default title is PANEL NOW', (await page.locator('#m-panel-now .t').innerText()) === 'PANEL NOW');

  // ---- Fusion strip ----
  check('fusion module present', (await page.locator('#m-fusion').count()) === 1);
  check('fusion renders 4 pips', (await page.locator('#m-fusion .spc-pip').count()) === 4);
  check('fusion dominant badge renders', (await page.locator('#m-fusion .spc-dominant').count()) === 1);
  check('fusion directive badge renders', (await page.locator('#m-fusion .spc-directive').count()) === 1);
  check('fusion alignment bar renders', (await page.locator('#m-fusion .spc-align-bar').count()) === 1);

  // ---- Cycle timeline ----
  check('timeline module present', (await page.locator('#m-panel-history').count()) === 1);
  check('timeline renders cycle columns', (await page.locator('#m-panel-history .spc-tl-col').count()) > 0);
  check('timeline renders heat cells', (await page.locator('#m-panel-history .spc-cell').count()) > 0);
  const labels = await page.locator('#m-panel-history .spc-tl-labels').innerText();
  check('timeline rows run FUSION, DIRECTIVE, MECH', /FUSION[\s\S]*DIRECTIVE[\s\S]*MECH/.test(labels));
  check('timeline MECH row marks a disagreement', (await page.locator('#m-panel-history .spc-cell.spc-x').count()) > 0);

  // ---- Health tiles ----
  check('health module present', (await page.locator('#m-spec-health').count()) === 1);
  check('health tiles render', (await page.locator('#m-spec-health .spc-htile').count()) > 0);

  // ---- time-travel, then back to the newest cycle ----
  await page.locator('#m-panel-history .spc-tl-col').first().click();
  await page.waitForTimeout(250);
  check('clicking a column time-travels Panel Now', (await page.locator('#m-panel-now .t').innerText()) === 'PANEL · TIME-TRAVEL');
  await page.locator('#m-panel-history .spc-live-dot').click();
  await page.waitForTimeout(250);
  check('the live dot returns to PANEL NOW', (await page.locator('#m-panel-now .t').innerText()) === 'PANEL NOW');

  // ---- the tabs, both ways ----
  await tab('CASE').click();
  await page.waitForSelector('#m-briefs', { timeout: 10_000 });
  check('the CASE tab returns to /tower/gc/case', pathOf(page) === '/tower/gc/case');
  await tab('SPECS').click();
  await page.waitForSelector('#m-panel-now', { timeout: 10_000 });
  await page.waitForTimeout(1_000);
  check('the SPECS tab returns to /tower/gc/specialists', pathOf(page) === '/tower/gc/specialists');

  // ---- RANGE pages older ----
  await setRange(page, RANGE_START, RANGE_END);
  check('RANGE renders timeline columns', (await page.locator('#m-panel-history .spc-tl-col').count()) > 0);
  check('RANGE renders Panel Now for the window', (await page.locator('#m-panel-now .spc-flowcard').count()) === 1);
  await screenshots(page, 'specs');

  // ---- the empty state ----
  await setRange(page, EMPTY_START, EMPTY_END);
  const emptyText = await page.locator('#m-panel-now').innerText();
  check('the empty state names the hourly cycle', emptyText.includes('hourly cycle'));
  check('the empty state names no env flag', !emptyText.includes('AI_SPECIALIST_ENABLED'));

  // ---- the product switch keeps the page ----
  await page.getByRole('navigation', { name: 'Product' }).getByRole('link', { name: 'ES', exact: true }).click();
  // The URL changes before the shell renders, so wait for the render, not the URL.
  await page.waitForSelector('.tw-products a[aria-current="page"][href="/tower/es/specialists"]', { timeout: 10_000 });
  await page.waitForSelector('#m-panel-now', { timeout: 10_000 });
  check('the ES link keeps SPECS', pathOf(page) === '/tower/es/specialists');
  check('TERMINAL follows the product', (await railLink('TERMINAL').getAttribute('href')) === '/es/chart');
} catch (e) {
  failures.push(`[fatal] ${e instanceof Error ? e.message : String(e)}`);
} finally {
  await browser?.close();
  server.kill();
}

for (const e of errors) console.error(`  ${e}`);
for (const f of failures) console.error(`  failed: ${f}`);
console.log(`TOWER HEADLESS passed=${passed} failed=${failures.length} console-errors=${errors.length}`);
process.exit(failures.length + errors.length > 0 ? 1 : 0);
```

#### H.2 EDIT `frontend/package.json`

```find
    "headless:p12": "node scripts/headless-p12.mjs",
```

```replace
    "headless:p12": "node scripts/headless-p12.mjs",
    "headless:tower": "node scripts/headless-tower.mjs",
```

### Run step H

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U05-tower-adapt.md H`
   - Expect: `APPLY H ok ops=2 files-written=2 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs eslint scripts/headless-tower.mjs`
   - Expect: no problem lines, then `CHECK eslint exit=0`. Measured at 1,799 ms.
3. `node tasks/tower-plan/check.mjs grep "headless:tower" frontend/package.json`
   - Expect: one match line, then `CHECK grep exit=0 matches=1`.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U05-tower-adapt.md H`
   - Expect: `STAGED M	frontend/package.json` and `STAGED A	frontend/scripts/headless-tower.mjs`,
     then `COMMIT H ok sha=<sha> files=2`.

#### H COMMIT

```message
test(tower): add the browser check of tower

headless-tower.mjs boots Tower's dev server in mock mode under /tower/
and checks the shell, the CASE and SPECS pages, the tabs both ways and
the product switch, failing on any console or page error. It prints
one summary line with the passed and failed counts.

Step H of U05 in tasks/tower-plan.md.
```

---

Then write the report U00-rules.md asks for. The orchestrating session runs the gates below after
your report.

## Orchestrator gates

The orchestrating session runs these from `<path>/frontend` after the report, in this order, on
top of the protocol's defaults:

1. `node node_modules/typescript/bin/tsc -b`: exit 0.
2. The title report, per project: terminal and kit IDENTICAL to P0 (U05 adds and removes no
   terminal or kit test title); `--project tower` passes every test, `Test Files  24 passed (24)`
   and `Tests  230 passed (230)`, which is U04's 23 files and 226 tests plus `casePages.test.tsx`
   and its four. Measured on scratch on 2026-09-25: tower 24,059 ms.
3. `node node_modules/eslint/bin/eslint.js .`: exactly the 12 errors of P1 (W72), none in a file
   U05 touched.
4. `node scripts/run-knip.mjs`: exactly W20's sets. `headless-tower.mjs` is reached through its
   `package.json` script, so it is not an unused file.
5. `node scripts/headless-tower.mjs`: last line `TOWER HEADLESS passed=43 failed=0
   console-errors=0`, exit 0. Measured at 9,731 ms on scratch on 2026-09-25. It writes four PNGs
   to `.artifacts/`; read them before the UI passes.
6. From the worktree root: `git grep -n -E "font-size: *0\.(5|4375|46875)rem" -- frontend/apps`
   prints nothing.
7. After this unit, and before the batch review: the design's `improve-ui` and
   `fixing-accessibility` passes over the two pages (TD10, design `:338-339`).

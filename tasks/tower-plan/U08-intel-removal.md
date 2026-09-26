# U08: P3, remove Intel from the terminal (three commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U08-intel-removal.md`.

**What and why.** Tower now carries the Intel pages: CASE took the signal board and the briefs, and
SPECS the specialists page. The public edge already sends the terminal's two Intel routes to Tower
(U07). This unit removes Intel from the terminal: the `frontend/src/features/intel` folder, its
section, its two routes and its topic. The rail's INTEL slot becomes a TOWER link to Tower's CASE
page for the product on screen. It makes three commits:

1. **R (red):** three terminal tests now expect five sections, no Intel route, and the TOWER link.
   They fail, because the terminal still has Intel.
2. **G (green):** the Intel folder is deleted (48 files), the section, routes and topic go, the rail
   gets the TOWER link, and nine comments that named Intel are reworded.
3. **H (test):** the browser checks. Tower's check takes over the Intel checks of three terminal
   scripts, which are deleted with a fourth that Tower's check already replaced. Two other scripts
   drop their Intel entry. You don't run the browser checks; the orchestrating session does.

Every change is given below as exact text. Change no other file, and no other line of the files
named.

---

## Step R (red): five sections, no Intel route, and the TOWER link

#### R.1 EDIT `frontend/src/app/router.test.tsx`

```find
import { render, screen } from '@testing-library/react';
```

```replace
import { render, screen, within } from '@testing-library/react';
```

#### R.2 EDIT `frontend/src/app/router.test.tsx`

```find
  it('renders the built intel section at /{product}/{section}', () => {
    // all six sections are now built (P9 wires intel — no placeholder sections remain).
    renderAt('/gc/intel');
    expect(screen.getByText('INTEL', { selector: '.strip .title' })).toBeInTheDocument();
  });
```

```replace
  it.each(['/gc/intel', '/gc/intel/specialists'])(
    'redirects the retired route %s to /gc/chart',
    (path) => {
      renderAt(path);
      expect(document.querySelector('#chartbar'), `${path} should land on the chart`).not.toBeNull();
    },
  );
```

#### R.3 EDIT `frontend/src/app/router.test.tsx`

```find
  it('renders the shell rail with all six sections', () => {
    renderAt('/gc/chart');
    const nav = screen.getByRole('navigation', { name: 'Sections' });
    for (const label of ['CHART', 'FLOW', 'EVENTS', 'STRUCT', 'OPTIONS', 'INTEL']) {
      expect(nav).toHaveTextContent(label);
    }
  });
```

```replace
  it('renders the shell rail with the five sections and the TOWER link', () => {
    renderAt('/gc/chart');
    const nav = screen.getByRole('navigation', { name: 'Sections' });
    for (const label of ['CHART', 'FLOW', 'EVENTS', 'STRUCT', 'OPTIONS']) {
      expect(nav).toHaveTextContent(label);
    }
    const tower = within(nav).queryByRole('link', { name: 'TOWER' });
    expect(tower, 'the rail carries a TOWER link').not.toBeNull();
    expect(tower).toHaveAttribute('href', '/tower/gc/case');
    expect(nav, 'the rail no longer carries INTEL').not.toHaveTextContent('INTEL');
  });

  it('points the TOWER link at the active product', () => {
    renderAt('/es/flow');
    const nav = screen.getByRole('navigation', { name: 'Sections' });
    const tower = within(nav).queryByRole('link', { name: 'TOWER' });
    expect(tower, 'the rail carries a TOWER link').not.toBeNull();
    expect(tower).toHaveAttribute('href', '/tower/es/case');
  });
```

#### R.4 EDIT `frontend/src/app/shellIntegration.test.tsx`

```find
import { render, screen } from '@testing-library/react';
```

```replace
import { render, screen, within } from '@testing-library/react';
```

#### R.5 EDIT `frontend/src/app/shellIntegration.test.tsx`

```find
    // rail with the six sections
    const nav = screen.getByRole('navigation', { name: 'Sections' });
    for (const label of ['CHART', 'FLOW', 'EVENTS', 'STRUCT', 'OPTIONS', 'INTEL']) {
      expect(nav).toHaveTextContent(label);
    }
```

```replace
    // rail with the five sections and the TOWER link
    const nav = screen.getByRole('navigation', { name: 'Sections' });
    for (const label of ['CHART', 'FLOW', 'EVENTS', 'STRUCT', 'OPTIONS']) {
      expect(nav).toHaveTextContent(label);
    }
    const tower = within(nav).queryByRole('link', { name: 'TOWER' });
    expect(tower, 'the rail carries a TOWER link').not.toBeNull();
```

#### R.6 EDIT `frontend/src/features/heatmap/heatmapDevRoute.test.tsx`

```find
    expect(SECTIONS).toHaveLength(6);
```

```replace
    expect(SECTIONS).toHaveLength(5);
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U08-intel-removal.md R`
   - Expect six `OP` lines, `OP R.1 EDIT frontend/src/app/router.test.tsx` through
     `OP R.6 EDIT frontend/src/features/heatmap/heatmapDevRoute.test.tsx`, then
     `APPLY R ok ops=6 files-written=3 moved=0 deleted=0`. Measured at 115 ms.
2. `node tasks/tower-plan/check.mjs vitest --project terminal src/app/router.test.tsx src/app/shellIntegration.test.tsx src/features/heatmap/heatmapDevRoute.test.tsx`
   - This must FAIL, because the terminal still has Intel. Expect six `×` lines, each followed by
     its reason:
     - `× the dev-only heatmap route > arm 1: mounts on /dev/heatmap and stays off the section
       matrix`, then `→ expected [ { id: 'chart', …(6) }, …(5) ] to have a length of 5 but got 6`;
     - `× shell integration > composes the shell at /gc/chart (brand, rail, product switcher,
       chart page)`, then `→ the rail carries a TOWER link: expected null not to be null`;
     - `× router (D3) > redirects the retired route /gc/intel to /gc/chart`, then
       `→ /gc/intel should land on the chart: expected null not to be null`;
     - `× router (D3) > redirects the retired route /gc/intel/specialists to /gc/chart`, then
       `→ /gc/intel/specialists should land on the chart: expected null not to be null`;
     - `× router (D3) > renders the shell rail with the five sections and the TOWER link` and
       `× router (D3) > points the TOWER link at the active product`, each then
       `→ the rail carries a TOWER link: expected null not to be null`;
     - then a `Failed Tests 6` section that repeats the six, each as a `FAIL  |terminal| ...`
       heading, an `AssertionError: ...` line with the same reason, and a few source lines;
     - then `Test Files  3 failed (3)`, `Tests  6 failed | 14 passed (20)` and
       `CHECK vitest exit=1 ms=<t>`.
     Measured at 9,483 ms and 138 lines of output on 2026-09-26.
   - A `stderr | src/app/router.test.tsx` block holding `[specialists] query failed`,
     `name: 'Error'` and `message: 'MockDataSource disposed'` may appear, or may not: the
     specialists page's query can land after the test unmounted it. It is not a difference.
   - Any other failure (a different reason, a seventh `×`, a test that passes, exit 0) is a STOP.
3. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U08-intel-removal.md R`
   - Expect: `STAGED M	frontend/src/app/router.test.tsx`,
     `STAGED M	frontend/src/app/shellIntegration.test.tsx` and
     `STAGED M	frontend/src/features/heatmap/heatmapDevRoute.test.tsx`; git's own
     `[<branch> <sha>] test(shell): ...` summary with
     `3 files changed, 28 insertions(+), 12 deletions(-)`; then `COMMIT R ok sha=<sha> files=3`.
     Measured at 813 ms.

#### R COMMIT

```message
test(shell): pin the rail without intel and the tower link

The terminal's Intel pages moved to Tower, so the shell tests now
expect five sections in the rail, no INTEL label, and a TOWER link to
/tower/<product>/case for the product on screen; the section count in
the heatmap route test drops to five. The old Intel routes,
/gc/intel and /gc/intel/specialists, must land on the chart like any
unknown path. Red: the terminal still has the Intel section and both
routes, and the rail has no TOWER link.

Step R of U08 in tasks/tower-plan.md.
```

---

## Step G (green): Intel leaves the terminal, and the rail links to Tower

G.1 to G.21 edit eleven files; G.22 to G.69 delete the 48 files of `frontend/src/features/intel`.
The new comments never contain the word "intel" in any case, because a later gate greps for it.

#### G.1 EDIT `frontend/src/app/sections.ts`

```find
  Layers,
  Sparkles,
  Zap,
```

```replace
  Layers,
  Zap,
```

#### G.2 EDIT `frontend/src/app/sections.ts`

```find
/** The six sections (D1).
```

```replace
/** The five sections (D1).
```

#### G.3 EDIT `frontend/src/app/sections.ts`

```find
  id: 'chart' | 'flow' | 'orderflow' | 'structure' | 'options' | 'intel';
```

```replace
  id: 'chart' | 'flow' | 'orderflow' | 'structure' | 'options';
```

#### G.4 EDIT `frontend/src/app/sections.ts`

```find
    phase: 'P8',
    icon: ChartPie,
  },
  {
    id: 'intel',
    railLabel: 'INTEL',
    title: 'INTEL',
    description: 'Briefs reader + signal lifecycle dashboard; signal pins overlay onto the chart.',
    chips: [
      'Market briefs (killzone / daily / weekly)',
      'Signal lifecycle + outcomes',
      'Bias tracker state',
      'Four-dimension vote view',
    ],
    phase: 'P9',
    icon: Sparkles,
  },
];
```

```replace
    phase: 'P8',
    icon: ChartPie,
  },
];
```

#### G.5 EDIT `frontend/src/app/sectionTopics.ts`

```find
  options: ['UOA'],
  intel: ['MARKET_BRIEF'],
};
```

```replace
  options: ['UOA'],
};
```

#### G.6 EDIT `frontend/src/app/SectionRoute.tsx`

```find
import { OptionsPage } from '../features/options/OptionsPage';
import { IntelPage } from '../features/intel/IntelPage';
```

```replace
import { OptionsPage } from '../features/options/OptionsPage';
```

#### G.7 EDIT `frontend/src/app/SectionRoute.tsx`

```find
  if (section === 'options') return <OptionsPage />;
  if (section === 'intel') return <IntelPage />;
```

```replace
  if (section === 'options') return <OptionsPage />;
```

#### G.8 EDIT `frontend/src/app/DetailRoute.tsx`

```find
import { HedgingDetail } from '../features/options/detail/HedgingDetail';
import { SpecialistsPage } from '../features/intel/specialists/SpecialistsPage';
```

```replace
import { HedgingDetail } from '../features/options/detail/HedgingDetail';
```

#### G.9 EDIT `frontend/src/app/DetailRoute.tsx`

```find
 *  options routes; P12 the intel specialists tab; other section/detail combos
 *  redirect to /gc/chart until their feature phase registers them here. */
```

```replace
 *  options routes; other section/detail combos redirect to /gc/chart until their
 *  feature phase registers them here. */
```

#### G.10 EDIT `frontend/src/app/DetailRoute.tsx`

```find
  if (section === 'options' && detail === 'hedging') return <HedgingDetail />;
  if (section === 'intel' && detail === 'specialists') return <SpecialistsPage />;
```

```replace
  if (section === 'options' && detail === 'hedging') return <HedgingDetail />;
```

#### G.11 EDIT `frontend/src/shell/Rail.tsx`

```find
import { NavLink, useParams } from 'react-router';
```

```replace
import { NavLink, useParams } from 'react-router';
import { Sparkles } from 'lucide-react';
```

#### G.12 EDIT `frontend/src/shell/Rail.tsx`

```find
/** Left rail (D7): 6 sections, icon + label; active item uses the exact D7 color-mix. */
```

```replace
/** Left rail (D7): 5 sections, icon + label; active item uses the exact D7 color-mix.
 *  The TOWER link takes the sixth slot (TO10). */
```

#### G.13 EDIT `frontend/src/shell/Rail.tsx`

```find
      })}
      <div className="gap" />
```

```replace
      })}
      {/* A full page load into Tower, on the product in view (TO10). */}
      <a className="rail-btn" href={`/tower/${product}/case`}>
        <Sparkles size={15} strokeWidth={1.6} aria-hidden="true" />
        <span>TOWER</span>
      </a>
      <div className="gap" />
```

#### G.14 EDIT `frontend/src/app/App.tsx`

```find
  // section — not only while Intel is mounted. Product-scoped (re-subscribes +
```

```replace
  // section. Product-scoped (re-subscribes +
```

#### G.15 EDIT `frontend/packages/kit/src/store/signals.ts`

```find
 * consumed by BOTH the Intel SignalBoard (via the `useSignalStore` hook) AND the
```

```replace
 * consumed by BOTH Tower's SignalBoard (via the `useSignalStore` hook) AND the
```

#### G.16 EDIT `frontend/packages/kit/src/store/signals.ts`

```find
 *  hit); else the wire status is kept. SHARED by the Intel SignalBoard buckets/chips AND the
 *  IntelPage summary (ACTIVE count / LAST OUTCOME) so the board and the strip never disagree. */
```

```replace
 *  hit); else the wire status is kept. SHARED by Tower's SignalBoard buckets/chips AND its
 *  CASE page summary (ACTIVE count / LAST OUTCOME) so the board and the strip never disagree. */
```

#### G.17 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
 * P9 additions (intel): `market_briefs` (cursor `created_at`; real
```

```replace
 * P9 additions (Tower's CASE page): `market_briefs` (cursor `created_at`; real
```

#### G.18 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
 * P12 additions (intel specialists): `specialist_findings` / `fusion_panels` /
```

```replace
 * P12 additions (Tower's SPECS page): `specialist_findings` / `fusion_panels` /
```

#### G.19 EDIT `frontend/packages/kit/src/services/datasource/connectionGate.ts`

```find
 * ONE shared definition consumed by every hydrate (chart history + overlays + the P7-P9
 * structure/options/intel hydrates) — never re-copied per hook.
```

```replace
 * ONE shared definition consumed by every hydrate (chart history + overlays + the P7-P8
 * structure/options hydrates + Tower's CASE and SPECS) — never re-copied per hook.
```

#### G.20 EDIT `frontend/src/features/chart/chart.css`

```find
   fired. Same three parts as the signal list's meter (`intel.css:58-60`), toned by side
```

```replace
   fired. Same three parts as the meter on Tower's signal board (`.sig-meter`), toned by side
```

#### G.21 EDIT `frontend/src/features/flow/regimeTransition.ts`

```find
 * age (`intel/format.ts:ageLabel`): `47m` / `2h` / `3d`. Coarse on purpose — the decision the
```

```replace
 * age (Tower's `case/format.ts:ageLabel`): `47m` / `2h` / `3d`. Coarse on purpose — the decision the
```

#### G.22 DELETE `frontend/src/features/intel/BriefsReader.tsx`

#### G.23 DELETE `frontend/src/features/intel/DecisionPanel.tsx`

#### G.24 DELETE `frontend/src/features/intel/GatedAttempts.test.tsx`

#### G.25 DELETE `frontend/src/features/intel/GatedAttempts.tsx`

#### G.26 DELETE `frontend/src/features/intel/IntelPage.summary.test.tsx`

#### G.27 DELETE `frontend/src/features/intel/IntelPage.tsx`

#### G.28 DELETE `frontend/src/features/intel/PlacementSection.tsx`

#### G.29 DELETE `frontend/src/features/intel/SignalBoard.bias.test.tsx`

#### G.30 DELETE `frontend/src/features/intel/SignalBoard.columnStatus.test.tsx`

#### G.31 DELETE `frontend/src/features/intel/SignalBoard.decisionSource.test.tsx`

#### G.32 DELETE `frontend/src/features/intel/SignalBoard.placement.test.tsx`

#### G.33 DELETE `frontend/src/features/intel/SignalBoard.range.test.tsx`

#### G.34 DELETE `frontend/src/features/intel/SignalBoard.test.tsx`

#### G.35 DELETE `frontend/src/features/intel/SignalBoard.tsx`

#### G.36 DELETE `frontend/src/features/intel/decision.test.ts`

#### G.37 DELETE `frontend/src/features/intel/decision.ts`

#### G.38 DELETE `frontend/src/features/intel/format.ts`

#### G.39 DELETE `frontend/src/features/intel/gatedAttempt.test.ts`

#### G.40 DELETE `frontend/src/features/intel/gatedAttempt.ts`

#### G.41 DELETE `frontend/src/features/intel/intel.css`

#### G.42 DELETE `frontend/src/features/intel/intelHistory.test.tsx`

#### G.43 DELETE `frontend/src/features/intel/intelRange.params.test.tsx`

#### G.44 DELETE `frontend/src/features/intel/parseBrief.test.ts`

#### G.45 DELETE `frontend/src/features/intel/parseBrief.ts`

#### G.46 DELETE `frontend/src/features/intel/placementPath.test.ts`

#### G.47 DELETE `frontend/src/features/intel/placementPath.ts`

#### G.48 DELETE `frontend/src/features/intel/specialists/CycleTimeline.test.tsx`

#### G.49 DELETE `frontend/src/features/intel/specialists/CycleTimeline.tsx`

#### G.50 DELETE `frontend/src/features/intel/specialists/FusionStrip.test.tsx`

#### G.51 DELETE `frontend/src/features/intel/specialists/FusionStrip.tsx`

#### G.52 DELETE `frontend/src/features/intel/specialists/HealthTiles.tsx`

#### G.53 DELETE `frontend/src/features/intel/specialists/IntelTabs.tsx`

#### G.54 DELETE `frontend/src/features/intel/specialists/PanelNow.test.tsx`

#### G.55 DELETE `frontend/src/features/intel/specialists/PanelNow.tsx`

#### G.56 DELETE `frontend/src/features/intel/specialists/SpecialistsPage.test.tsx`

#### G.57 DELETE `frontend/src/features/intel/specialists/SpecialistsPage.tsx`

#### G.58 DELETE `frontend/src/features/intel/specialists/specialistCache.ts`

#### G.59 DELETE `frontend/src/features/intel/specialists/specialistCycle.test.ts`

#### G.60 DELETE `frontend/src/features/intel/specialists/specialistCycle.ts`

#### G.61 DELETE `frontend/src/features/intel/specialists/specialists.css`

#### G.62 DELETE `frontend/src/features/intel/specialists/useSpecialistCycles.test.tsx`

#### G.63 DELETE `frontend/src/features/intel/specialists/useSpecialistCycles.ts`

#### G.64 DELETE `frontend/src/features/intel/useBriefs.ts`

#### G.65 DELETE `frontend/src/features/intel/useGatedAttempts.test.tsx`

#### G.66 DELETE `frontend/src/features/intel/useGatedAttempts.ts`

#### G.67 DELETE `frontend/src/features/intel/useSignalEvents.ts`

#### G.68 DELETE `frontend/src/features/intel/useSignalRange.test.tsx`

#### G.69 DELETE `frontend/src/features/intel/useSignalRange.ts`

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U08-intel-removal.md G`
   - Expect 69 `OP` lines, from `OP G.1 EDIT frontend/src/app/sections.ts` to
     `OP G.69 DELETE frontend/src/features/intel/useSignalRange.ts`, then
     `APPLY G ok ops=69 files-written=11 moved=0 deleted=48`. Measured at 2,054 ms.
2. `node tasks/tower-plan/check.mjs vitest --project terminal src/app/router.test.tsx src/app/shellIntegration.test.tsx src/features/heatmap/heatmapDevRoute.test.tsx`
   - The three tests of step R now pass. Expect three `✓ |terminal|` file lines
     (`heatmapDevRoute.test.tsx (8 tests)`, `shellIntegration.test.tsx (4 tests)`,
     `router.test.tsx (8 tests)`); then `Test Files  3 passed (3)`, `Tests  20 passed (20)` and
     `CHECK vitest exit=0 ms=<t>`. Vitest may print a slow test's own `✓` line under its file's
     line; that is normal. Measured at 8,162 ms.
3. `node tasks/tower-plan/check.mjs vitest --project terminal src/app/sectionTopics.test.ts src/app/providers.test.tsx`
   - Expect `✓ |terminal| src/app/sectionTopics.test.ts (9 tests)` and
     `✓ |terminal| src/app/providers.test.tsx (2 tests)`, then `Test Files  2 passed (2)`,
     `Tests  11 passed (11)` and `CHECK vitest exit=0 ms=<t>`. Measured at 7,079 ms.
4. `node tasks/tower-plan/check.mjs eslint src/app/sections.ts src/app/sectionTopics.ts src/app/SectionRoute.tsx src/app/DetailRoute.tsx src/app/App.tsx src/shell/Rail.tsx src/app/router.test.tsx src/app/shellIntegration.test.tsx src/features/flow/regimeTransition.ts`
   - Expect no problem lines, then `CHECK eslint exit=0 ms=<t>`. Measured at 2,083 ms.
5. `node tasks/tower-plan/check.mjs eslint packages/kit/src/store/signals.ts packages/kit/src/services/mock/history.ts packages/kit/src/services/datasource/connectionGate.ts`
   - Expect no problem lines, then `CHECK eslint exit=0 ms=<t>`. Measured at 1,850 ms.
6. `node tasks/tower-plan/check.mjs grepi intel frontend/src frontend/packages`
   - Expect exactly four lines, in this order, then `CHECK grepi exit=0 matches=4 ms=<t>`:
     - `frontend/src/app/router.test.tsx:15:` (the `it.each` over the two retired paths);
     - `frontend/src/app/router.test.tsx:48:` (`'the rail no longer carries INTEL'`);
     - `frontend/src/features/heatmap/engine/uploadRange.test.ts:304:` (`Measured on Intel Iris
       Xe`);
     - `frontend/src/features/heatmap/engine/uploadRange.ts:17:` (`Measured on Intel Iris Xe`).
   - Measured at 49 ms. A fifth line is a STOP.
7. `node tasks/tower-plan/check.mjs grep "TOWER|tower/" frontend/src/shell/Rail.tsx`
   - Expect three lines, `frontend/src/shell/Rail.tsx:7:` (the comment), `:29:` (the link's
     `href`) and `:31:` (`<span>TOWER</span>`), then `CHECK grep exit=0 matches=3 ms=<t>`.
     Measured at 35 ms.
8. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U08-intel-removal.md G`
   - Expect 59 `STAGED` lines: 48 `STAGED D` lines, one per deleted file, and 11 `STAGED M`
     lines, one per edited file; then git's own `[<branch> <sha>] feat(shell): ...` summary with
     `59 files changed, 22 insertions(+), 7666 deletions(-)` and 48
     `delete mode 100644 frontend/src/features/intel/...` lines; then
     `COMMIT G ok sha=<sha> files=59`. Measured at 1,064 ms, 110 lines of output.

#### G COMMIT

```message
feat(shell): replace intel with a tower link in the rail

Tower's CASE and SPECS pages carry what the terminal's Intel section
did, and the edge already sends the two old Intel routes there. The
terminal drops features/intel (48 files), its section, its two routes
and its MARKET_BRIEF topic, and the rail's sixth slot becomes a TOWER
link to /tower/<product>/case for the product in view, a full page load
into the other app (TO10). Comments in the terminal and the kit that
named Intel now name Tower's pages.

Step G of U08 in tasks/tower-plan.md.
```

---

## Step H (test): the browser checks follow Intel to Tower

`headless-p9.mjs`, `headless-p13.mjs` and `headless-p15.mjs` each opened only `/gc/intel`, which
the terminal no longer has, so their checks move into `headless-tower.mjs` on Tower's CASE page,
and the three files go. `headless-p12.mjs` checked the specialists page, which Tower's check
already covers (U05), so it goes too. `headless-p3.mjs` lists the rail's labels, where TOWER now
takes INTEL's place, and `headless-u3.mjs` drops the Intel route from its list.

#### H.1 EDIT `frontend/scripts/headless-tower.mjs`

```find
// Tower's headless check (U05, tasks/tower-plan.md). Boots Tower's dev server in mock mode
// under /tower/ and checks the shell (the root redirect, the title, the rail, the crumb, the
// TERMINAL link), the CASE page, the SPECS page (panel, fusion, timeline, health, time-travel,
// RANGE, the empty state), the tabs both ways and the product switch. A console error or a
// page error fails the run. Screenshots of both pages in both themes go to .artifacts/.
```

```replace
// Tower's headless check (U05 and U08, tasks/tower-plan.md). Boots Tower's dev server in mock
// mode under /tower/ and checks the shell (the root redirect, the title, the rail, the crumb,
// the TERMINAL link), the CASE page (the strip chips, the briefs reader, the signal board with
// its Decision and Placement sections, the blocked attempts, live updates), the SPECS page
// (panel, fusion, timeline, health, time-travel, RANGE, the empty state), the tabs both ways and
// the product switch. A console error or a page error fails the run. Screenshots of both pages
// in both themes go to .artifacts/.
```

#### H.2 EDIT `frontend/scripts/headless-tower.mjs`

```find
// The mock specialist series sits in May 2026 (as in headless-p12.mjs); a 2019 window is empty.
```

```replace
// The mock specialist series sits in May 2026; a 2019 window is empty.
```

#### H.3 EDIT `frontend/scripts/headless-tower.mjs`

```find
  check('the CASE tab is current', (await tab('CASE').getAttribute('aria-current')) === 'page');
  await screenshots(page, 'case');
```

```replace
  check('the CASE tab is current', (await tab('CASE').getAttribute('aria-current')) === 'page');
  await screenshots(page, 'case');

  // After the screenshots: the checks below click, and a click scrolls the page.
  // ---- CASE: the strip chips and the briefs reader ----
  await page.waitForSelector('#m-signals .sig-card', { timeout: 15_000 });
  await page.waitForTimeout(4_000); // the sessions, then the signals, load; live events arrive
  const chipKeys = await page.locator('.strip .chip .k').allInnerTexts();
  for (const k of ['LATEST BRIEF', 'ACTIVE', 'LAST OUTCOME', 'KZ']) {
    check(`strip chip "${k}" present`, chipKeys.includes(k));
  }
  const briefCount = await page.locator('#m-briefs .br-item').count();
  check('the brief list renders items', briefCount > 0);
  check('the reader shows the newest brief', (await page.locator('#m-briefs .br-reader .md').count()) >= 1);
  // The mock's get_brief returns a weekly recap, which has no section headers, for every third id.
  let sawSections = false;
  let sawRawFallback = false;
  for (let i = 0; i < Math.min(briefCount, 14); i += 1) {
    await page.locator('#m-briefs .br-item').nth(i).click();
    await page.waitForTimeout(220); // the brief loads when it is selected
    const sections = await page.locator('#m-briefs .br-section').count();
    const md = await page.locator('#m-briefs .br-reader .md').count();
    if (sections > 0) sawSections = true;
    if (sections === 0 && md > 0) sawRawFallback = true;
    if (sawSections && sawRawFallback) break;
  }
  check('a brief parses into section cards', sawSections);
  check('a brief without section headers falls back to raw markdown', sawRawFallback);

  // ---- CASE: the signal board ----
  check('signal cards render', (await page.locator('#m-signals .sig-card').count()) > 0);
  check('the board has 3 lifecycle columns', (await page.locator('#m-signals .sig-col').count()) === 3);
  const boardText = await page.locator('#m-signals').innerText();
  check('the column labels are present', /ACTIVE|WAITING/.test(boardText) && boardText.includes('HIT') && boardText.includes('INVALIDATED'));
  check('the cards show the entry field', boardText.includes('ENTRY'));
  const reasonToggles = page.locator('#m-signals .sig-reason-toggle');
  if ((await reasonToggles.count()) > 0) {
    await reasonToggles.first().click();
    await page.waitForTimeout(150);
    check('the reasoning expands on its toggle', (await page.locator('#m-signals .sig-reason').count()) >= 1);
  } else {
    check('a reasoning toggle is present on at least one card', false);
  }
  check('per-signal timeline rows render', (await page.locator('#m-signals .sig-tl-row').count()) > 0);

  // ---- CASE: a card's Decision section ----
  const decisionToggles = page.locator('#m-signals .sig-decision-toggle');
  const decisionCount = await decisionToggles.count();
  check('at least one card carries a Decision section', decisionCount > 0);
  check('some cards have no Decision section', decisionCount < (await page.locator('#m-signals .sig-card').count()));
  if (decisionCount > 0) {
    await decisionToggles.first().click();
    await page.waitForTimeout(200);
    check('the Decision panel renders on expand', (await page.locator('#m-signals .dec-panel').count()) >= 1);
    check('the gate chips render', (await page.locator('#m-signals .dec-panel .dec-gate').count()) >= 1);
    check('the component bars render', (await page.locator('#m-signals .dec-panel .dec-comp').count()) >= 1);
    check('the net-against-floor scale renders', (await page.locator('#m-signals .dec-panel .dec-scale').count()) >= 1);
    check('the final tier badge renders', (await page.locator('#m-signals .dec-panel .dec-tier').count()) >= 1);
  }

  // ---- CASE: the blocked attempts (#m-gated) ----
  const gated = page.locator('#m-gated');
  check('the gated module is present', (await gated.count()) === 1);
  check('the gated module starts collapsed', (await gated.getAttribute('class'))?.includes('collapsed') === true);
  check('the gated body is hidden while collapsed', (await page.locator('#m-gated .body').count()) === 0);
  check('the gated count badge is present', (await page.locator('#m-gated .badge').count()) === 1);
  await page.locator('#m-gated .mbtn').click();
  await page.waitForTimeout(300);
  check('the gated body renders on expand', (await page.locator('#m-gated .body').count()) === 1);
  const gatedRows = page.locator('#m-gated .gat-row');
  const gatedCount = await gatedRows.count();
  // The mock streams some GATED outcomes, but an empty list is valid too; one must show.
  check('the gated list renders rows or its empty state', gatedCount > 0 || (await page.locator('#m-gated .empty').count()) > 0);
  if (gatedCount > 0) {
    const head = gatedRows.first().locator('.gat-row-head');
    check('a gated row shows its net', (await head.innerText()).includes('net'));
    await head.click();
    await page.waitForTimeout(200);
    check('an expanded gated row renders a Decision panel', (await gatedRows.first().locator('.dec-panel').count()) >= 1);
  } else {
    const emptyText = await page.locator('#m-gated .body').innerText();
    check('the empty state names what enables it', emptyText.includes('no gated attempts') && emptyText.includes('Plan 1 ships in shadow'));
  }

  // ---- CASE: a card's Placement section ----
  await page.waitForSelector('#m-signals .sig-place', { timeout: 10_000 });
  const placeCount = await page.locator('#m-signals .sig-place').count();
  check('at least the three forced Placement sections render', placeCount >= 3);
  check('some cards have no Placement section', placeCount < (await page.locator('#m-signals .sig-card').count()));
  const placeStates = await page.$$eval('#m-signals .sig-place', (els) =>
    els.map((e) => e.querySelector('.badge')?.textContent?.trim() ?? ''),
  );
  check('the PENDING_ENTRY state renders', placeStates.some((s) => s.includes('PENDING')));
  check('the ACTIVE state renders', placeStates.some((s) => s === 'ACTIVE'));
  check('the TERMINAL state renders', placeStates.some((s) => s.startsWith('TERMINAL')));
  check('the excursion bar renders', (await page.locator('#m-signals .pp-track').count()) >= 1);
  check('the MFE tick renders', (await page.locator('#m-signals .pp-tick.pp-mfe').count()) >= 1);
  check('the MAE tick renders', (await page.locator('#m-signals .pp-tick.pp-mae').count()) >= 1);
  check('the target ticks render', (await page.locator('#m-signals .pp-tick.pp-target').count()) >= 1);
  check('the numeric row renders', (await page.locator('#m-signals .pp-nums').count()) >= 1);
  check('a never-activated placement says entry never touched', (await page.locator('#m-signals .pp-untouched').count()) >= 1);
  check('the header recipe chip renders', (await page.locator('#m-signals .sig-recipe').count()) >= 1);

  // ---- CASE: live updates (the mock streams signal and brief events) ----
  const dashBefore = await page.locator('.dash').innerText();
  await page.waitForTimeout(4_000);
  check('the CASE page updates live', dashBefore !== (await page.locator('.dash').innerText()));
```

#### H.4 EDIT `frontend/scripts/headless-p3.mjs`

```find
    'rail has 6 labels CHART/FLOW/EVENTS/STRUCT/OPTIONS/INTEL',
    JSON.stringify(shell.railLabels) === JSON.stringify(['CHART', 'FLOW', 'EVENTS', 'STRUCT', 'OPTIONS', 'INTEL']),
```

```replace
    'rail has 5 sections and the TOWER link CHART/FLOW/EVENTS/STRUCT/OPTIONS/TOWER',
    JSON.stringify(shell.railLabels) === JSON.stringify(['CHART', 'FLOW', 'EVENTS', 'STRUCT', 'OPTIONS', 'TOWER']),
```

#### H.5 EDIT `frontend/scripts/headless-u3.mjs`

```find
// Every page that renders SummaryStrip. The design note says four; Intel is a fifth and is
// included here because the fix lands in the one stylesheet all five share.
const ROUTES = ['flow', 'orderflow', 'structure', 'options', 'intel'];
```

```replace
// Every terminal page that renders SummaryStrip, the four the design note names. The fix lands
// in the one kit stylesheet they share.
const ROUTES = ['flow', 'orderflow', 'structure', 'options'];
```

#### H.6 EDIT `frontend/package.json`

```find
    "headless:p9": "node scripts/headless-p9.mjs",
    "headless:p12": "node scripts/headless-p12.mjs",
    "headless:tower": "node scripts/headless-tower.mjs",
    "headless:p13": "node scripts/headless-p13.mjs",
    "headless:p14": "node scripts/headless-p14.mjs",
    "headless:p15": "node scripts/headless-p15.mjs",
```

```replace
    "headless:tower": "node scripts/headless-tower.mjs",
    "headless:p14": "node scripts/headless-p14.mjs",
```

#### H.7 DELETE `frontend/scripts/headless-p9.mjs`

#### H.8 DELETE `frontend/scripts/headless-p12.mjs`

#### H.9 DELETE `frontend/scripts/headless-p13.mjs`

#### H.10 DELETE `frontend/scripts/headless-p15.mjs`

### Run step H

Run each command from the worktree root. Don't run any `headless-*.mjs` script yourself: each one
starts a dev server and a browser, and the orchestrator runs them after your report.

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U08-intel-removal.md H`
   - Expect ten `OP` lines, `OP H.1 EDIT frontend/scripts/headless-tower.mjs` through
     `OP H.10 DELETE frontend/scripts/headless-p15.mjs`, then
     `APPLY H ok ops=10 files-written=4 moved=0 deleted=4`.
   - Measured on the dry run: 315 ms.
2. `node tasks/tower-plan/check.mjs eslint scripts/headless-tower.mjs scripts/headless-p3.mjs scripts/headless-u3.mjs`
   - Expect exactly one line, `CHECK eslint exit=0 ms=<n>`. Any line above it is a lint problem:
     STOP.
   - Measured on the dry run: 1,721 ms.
3. `node tasks/tower-plan/check.mjs grep "headless-p(9|12|13|15)\b|headless:p(9|12|13|15)\b" frontend`
   - Expect exactly one line, `CHECK grep exit=1 matches=0 ms=<n>`: nothing in `frontend/` names
     the four deleted scripts. Before this step the same grep printed five lines (four in
     `package.json` and `headless-tower.mjs:20`). Any match line is a STOP.
   - Measured on the dry run: 45 ms.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U08-intel-removal.md H`
   - Expect these eight `STAGED` lines, in this order:
     ```
     STAGED M	frontend/package.json
     STAGED D	frontend/scripts/headless-p12.mjs
     STAGED D	frontend/scripts/headless-p13.mjs
     STAGED D	frontend/scripts/headless-p15.mjs
     STAGED M	frontend/scripts/headless-p3.mjs
     STAGED D	frontend/scripts/headless-p9.mjs
     STAGED M	frontend/scripts/headless-tower.mjs
     STAGED M	frontend/scripts/headless-u3.mjs
     ```
   - Then git's summary: `[<branch> <sha>] test(frontend): move the intel browser checks to
     tower`, `8 files changed, 118 insertions(+), 584 deletions(-)`, four `delete mode 100644
     frontend/scripts/headless-p<n>.mjs` lines (p12, p13, p15, p9), and last
     `COMMIT H ok sha=<sha> files=8`. Any other line, or `COMMIT FAILED`, is a STOP.
   - Measured on the dry run: 843 ms.

#### H COMMIT

```message
test(frontend): move the intel browser checks to tower

The terminal has no Intel page left for headless-p9, p13 and p15 to
open, so their checks now run in headless-tower on Tower's CASE page:
the strip chips, the briefs reader, the signal board with its Decision
and Placement sections, the blocked attempts and the live updates.
Tower's own check already covers the specialists page that
headless-p12 checked, so it goes too. The rail check in headless-p3
reads TOWER where it read INTEL, and headless-u3 no longer visits the
Intel page.

Step H of U08 in tasks/tower-plan.md.
```

---

Then write the report U00-rules.md asks for, naming the three shas of R, G and H. The orchestrating
session runs the gates below after your report.

## Orchestrator gates

For the orchestrating session, not the implementer. `<path>` is the unit's worktree, `<base>` the
`tower/integration` tip it was cut from (U07's G), `<R>`, `<G>` and `<H>` the shas in the report's
three `COMMIT` lines, and `<p0.json>` the P0 title report the protocol compares against (W79,
W93). Every command runs in PowerShell. Times are from the dry run on scratch branch `run3-u08`
(base `abc7f3f`, R `705c8b1`, G `24ee3d7`, H `908da3b`), 2026-09-25 UTC; `tsc`, the title report
and the tower project ran at an earlier H, `dfe0d5f`, which differs only in where
`headless-tower.mjs` takes its CASE screenshots (W129).

**Before dispatch.** U08 has no ruling gate. From the main tree, in this order:

1. **Batch 1 is on `main`.** This prints `1`:
   ```powershell
   @(git log main --format=%s | Where-Object { $_ -ceq 'chore(tower): copy the intel pages into apps/tower' }).Count
   ```
   `0` means batch 1 hasn't landed: U08 waits for it, because the next check can only pass once
   it has. `2` or more: STOP, back to the planner. On `main` today it prints `0`; on scratch
   `run3-u08` the same filter matches one commit, `a075eba`.
2. **The freeze check** (departure 16, RK7). This prints `0`:
   ```powershell
   @(git diff --name-only tower/integration main -- frontend/src/features/intel).Count
   ```
   Anything else: STOP, and U08 goes back to the planner with the output of `git diff --stat
   tower/integration main -- frontend/src/features/intel`, so the change is carried into Tower
   first (design `:273`). On scratch the same comparison, the copy's parent against U07's G,
   printed nothing; over a range holding P0 it printed 41 files (W127).
3. The protocol's steps 1 and 2. Then warm the two files a cold run timed out on (W126), from
   `<path>`: `node tasks/tower-plan/check.mjs vitest --project terminal src/app/router.test.tsx`
   and `node tasks/tower-plan/check.mjs eslint src/shell/Rail.tsx`. Rerun either once if it
   printed `TIMEOUT`; a second timeout stops the unit.
4. The protocol's step 3, the dispatch.

**After the report** (protocol step 4 first):

5. `git -C <path> log --oneline <base>..HEAD` prints three lines: `<H> test(frontend): move the
   intel browser checks to tower`, `<G> feat(shell): replace intel with a tower link in the rail`,
   `<R> test(shell): pin the rail without intel and the tower link`.
6. **Every changed path is under `frontend/`, and none is Python.** These print `70`, then `0`,
   then nothing, then seven paths (the control, which shows the third reads the range):
   ```powershell
   @(git -C <path> diff --name-only <base>..HEAD).Count
   @(git -C <path> diff --name-only <base>..HEAD | Where-Object { $_ -notlike 'frontend/*' }).Count
   git -C <path> diff --name-only <base>..HEAD -- src tests scripts alembic
   git -C <path> diff --name-only <base>..HEAD -- frontend/src/app
   ```
   So the full pytest run and ruff aren't run for this unit (PD49).
7. **R was red for the stated reason**: the report's output for Run step R, command 2, shows
   `Tests  6 failed | 14 passed (20)` with the six failures and messages that command names. A
   different count or message goes back to the planner.
8. From `<path>/frontend`: `node node_modules/typescript/bin/tsc -b` exits 0 (12,924 ms).
9. **The title report.** `node node_modules/vitest/vitest.mjs run --project terminal --project kit
   --reporter=json --outputFile=<absolute path>\titles-u08-tk.json` exits 0 (87,975 ms). Then,
   from `<path>`, `node tasks/tower-plan/titles.mjs <p0.json> <absolute path>\titles-u08-tk.json`
   exits 1 and its last line is `TITLES before=2697 after=2482 missing=219 added=4
   duplicates-before=0 duplicates-after=0 not-passed-before=0 not-passed-after=0 DIFFERENT`. The
   four `ADDED` lines are exactly:
   ```
   ADDED router (D3) points the TOWER link at the active product
   ADDED router (D3) redirects the retired route /gc/intel to /gc/chart
   ADDED router (D3) redirects the retired route /gc/intel/specialists to /gc/chart
   ADDED router (D3) renders the shell rail with the five sections and the TOWER link
   ```
   Then `node tasks/tower-plan/missing-by-file.mjs <p0.json> <absolute path>\titles-u08-tk.json`
   prints exactly these 24 lines (count, a tab, the file), 77 ms:
   ```
   2	src/app/router.test.tsx
   5	src/features/intel/GatedAttempts.test.tsx
   1	src/features/intel/IntelPage.summary.test.tsx
   16	src/features/intel/SignalBoard.bias.test.tsx
   3	src/features/intel/SignalBoard.columnStatus.test.tsx
   4	src/features/intel/SignalBoard.decisionSource.test.tsx
   14	src/features/intel/SignalBoard.placement.test.tsx
   9	src/features/intel/SignalBoard.range.test.tsx
   13	src/features/intel/SignalBoard.test.tsx
   12	src/features/intel/decision.test.ts
   6	src/features/intel/gatedAttempt.test.ts
   6	src/features/intel/intelHistory.test.tsx
   7	src/features/intel/intelRange.params.test.tsx
   14	src/features/intel/parseBrief.test.ts
   13	src/features/intel/placementPath.test.ts
   18	src/features/intel/specialists/CycleTimeline.test.tsx
   10	src/features/intel/specialists/FusionStrip.test.tsx
   4	src/features/intel/specialists/PanelNow.test.tsx
   5	src/features/intel/specialists/SpecialistsPage.test.tsx
   28	src/features/intel/specialists/specialistCycle.test.ts
   13	src/features/intel/specialists/useSpecialistCycles.test.tsx
   7	src/features/intel/useGatedAttempts.test.tsx
   9	src/features/intel/useSignalRange.test.tsx
   MISSING-BY-FILE files=23 missing=219
   ```
   That is the 22 deleted test files and the two router titles R replaced, and nothing else.
10. `node node_modules/vitest/vitest.mjs run --project tower` prints `Test Files  24 passed (24)`
    and `Tests  230 passed (230)`, U05's counts (19,672 ms).
11. **Lint is back to the 8-error set** (CONTRACT check 4). `node node_modules/eslint/bin/eslint.js
    .` exits 1 with `8 problems (8 errors, 0 warnings)` at exactly
    `packages/kit/src/components/RangePicker.tsx:20`, `src/features/chart/MarkerInfoCard.test.tsx:103`,
    `src/features/chart/MarkerInfoCard.tsx:60`, `src/features/heatmap/chart/useChartHeatmap.ts:121`,
    `apps/tower/src/case/SignalBoard.bias.test.tsx:125`, `:136`, `:137` and
    `apps/tower/src/case/useSignalRange.ts:117` (18,308 ms).
12. `node scripts/run-knip.mjs` exits 1 with W20's sets: 1 unused file
    (`scripts/headless-uiscale.mjs`), 23 unused exports, 7 unused exported types and the
    `react-markdown` hint (14,417 ms). A deleted script left in `package.json` or a new unused
    file shows here.
13. `node scripts/headless-tower.mjs`: last line `TOWER HEADLESS passed=85 failed=0
    console-errors=0`, exit 0 (21,449 ms): U05's 43 and the 42 checks H moved in. Read the two
    `tower-case-*.png` in `.artifacts/`: each shows CASE from the top, the briefs list and reader
    on the left and the signal board's three columns on the right, because the screenshots are
    taken before the moved checks click (W129).
14. `node scripts/headless-p3.mjs`: it prints `ok  rail has 5 sections and the TOWER link
    CHART/FLOW/EVENTS/STRUCT/OPTIONS/TOWER` and ends `P3 HEADLESS OK`, exit 0 (7,555 ms). `node
    scripts/headless-u3.mjs`: `measured 4/4 routes` and `U3 HEADLESS OK`, exit 0 (8,687 ms).
15. **The Intel grep** (CONTRACT check 4, departure 15), from `<path>`: `git grep -i -n intel --
    frontend/src frontend/packages` prints exactly `frontend/src/app/router.test.tsx:15`,
    `frontend/src/app/router.test.tsx:48`, `frontend/src/features/heatmap/uploadRange.test.ts:304`
    and `frontend/src/features/heatmap/uploadRange.ts:17`.

**At batch 2's landing** (after G4's review, before TD14's landing):

16. **The freeze check again**, from the main tree, with `<base>` the sha U08 was cut from. This
    prints `0`:
    ```powershell
    @(git diff --name-only <base> main -- frontend/src/features/intel).Count
    ```
    A nonzero count stops the landing: U08's patch would delete that edit, or leave a new file
    behind in a folder the terminal no longer has.
17. **TD4's removal trigger is met**: the operator's confirmation of Tower live (CONTRACT check 3)
    is on record in `tasks/operator-rulings.md`. Without it the landing waits.

**At batch 2's deploy:**

18. U07's deploy gate covers `/gc/intel` and `/nq/intel/specialists`. Then the operator confirms in
    a browser that the terminal's rail shows TOWER where INTEL was and that it opens Tower's CASE
    page on the product in view (CONTRACT check 4).
19. Batch 2's `Dnnn` row for P3 (protocol, batch end) names TD4's stopgap row as closed: the Intel
    code no longer exists twice.

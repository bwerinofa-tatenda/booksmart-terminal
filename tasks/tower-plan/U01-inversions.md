# U01: three dependency inversions (P0, three prefactor commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U01-inversions.md`.

**What and why.** P0 moves the files Tower shares with the terminal into a kit under
`frontend/packages/kit/src`. Three kit files import terminal concerns today. These three commits cut
those edges while every file still sits in `frontend/src`, so the move that follows (U03) is a pure
move. No behaviour changes, and no assertion changes: every step is a **prefactor**.

- Step A moves the section-to-topic table out of `services/ws/topics.ts` into a new terminal file
  `app/sectionTopics.ts`. `topics.ts` keeps `dedupeTopics`, which the connection manager uses.
- Step B stops `products/productContext.ts` importing the terminal's `SectionId`.
- Step C defines `UiScalePct` in `store/ui.ts`, so the ui store stops importing `types/settings.ts`.

Baseline before you start: `git log --oneline -1` shows the commit the orchestrator named.

---

## Step A (prefactor): the section topic table moves to `app/`

#### A.1 MOVE `frontend/src/services/ws/topics.ts` -> `frontend/src/app/sectionTopics.ts`

#### A.2 EDIT `frontend/src/app/sectionTopics.ts`

```find
import type { SectionId } from '../../app/sections';
import type { ContractEventType } from '../../types/events';
```

```replace
import { dedupeTopics } from '../services/ws/topics';
import type { ContractEventType } from '../types/events';
import type { SectionId } from './sections';
```

#### A.3 EDIT `frontend/src/app/sectionTopics.ts`

```find
export const PEEK_TOPICS: readonly ContractEventType[] = ['PRICE_TICK', 'DELTA', 'SVI'];

export function dedupeTopics(
  topics: readonly ContractEventType[],
): readonly ContractEventType[] {
  return [...new Set(topics)];
}
```

```replace
export const PEEK_TOPICS: readonly ContractEventType[] = ['PRICE_TICK', 'DELTA', 'SVI'];
```

#### A.4 CREATE `frontend/src/services/ws/topics.ts`

```file
/** Topic-list helpers every app's connections share. The terminal's section table is `app/sectionTopics.ts`. */

import type { ContractEventType } from '../../types/events';

export function dedupeTopics(
  topics: readonly ContractEventType[],
): readonly ContractEventType[] {
  return [...new Set(topics)];
}
```

#### A.5 MOVE `frontend/src/services/ws/topics.test.ts` -> `frontend/src/app/sectionTopics.test.ts`

#### A.6 EDIT `frontend/src/app/sectionTopics.test.ts`

```find
} from './topics';
```

```replace
} from './sectionTopics';
```

#### A.7 EDIT `frontend/src/app/providers.tsx`

```find
import { activeProductTopics, liveHeatRequested } from '../services/ws/topics';
```

```replace
import { activeProductTopics, liveHeatRequested } from './sectionTopics';
```

#### A.8 EDIT `frontend/src/products/ProductProvider.tsx`

```find
} from '../services/ws/topics';
```

```replace
} from '../app/sectionTopics';
```

#### A.9 EDIT `frontend/src/features/heatmap/HeatmapDevPage.tsx`

```find
import { liveHeatRequested } from '../../services/ws/topics';
```

```replace
import { liveHeatRequested } from '../../app/sectionTopics';
```

### Run step A

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U01-inversions.md A`
   - Expect: nine `OP A.` lines, then `APPLY A ok ops=9 files-written=6 moved=2 deleted=0`.
2. `node tasks/tower-plan/check.mjs vitest src/app/sectionTopics.test.ts src/services/ws/ConnectionManager.test.ts src/app/providers.test.tsx src/features/heatmap/heatmapDevRoute.test.tsx src/features/heatmap/liveHeatWiring.test.tsx`
   - Expect: `Test Files  5 passed (5)`, `Tests  42 passed (42)`, then `CHECK vitest exit=0`.
3. `node tasks/tower-plan/check.mjs eslint src/app/sectionTopics.ts src/app/sectionTopics.test.ts src/services/ws/topics.ts src/app/providers.tsx src/products/ProductProvider.tsx src/features/heatmap/HeatmapDevPage.tsx`
   - Expect: no problem lines, then `CHECK eslint exit=0`.
4. `node tasks/tower-plan/check.mjs grep "services/ws/topics'" frontend/src`
   - Expect: exactly one match, `frontend/src/app/sectionTopics.ts`, then `CHECK grep exit=0 matches=1`.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U01-inversions.md A`
   - Expect: six `STAGED` lines (one `R` for the test rename, one `A` for `sectionTopics.ts`, four
     `M`), then `COMMIT A ok sha=<sha> files=6`.

#### A COMMIT

```message
refactor(frontend): move the section topic table to app

The shared kit can't know the terminal's sections, so the table that
maps a section to its topics moves to app/sectionTopics.ts, with its
test. services/ws/topics.ts keeps dedupeTopics, the one helper the
connection manager uses.

Inversion A of tasks/tower-plan.md, P0. No behaviour change.
```

---

## Step B (prefactor): the product context stops importing `SectionId`

#### B.1 EDIT `frontend/src/products/productContext.ts`

```find
import { createContext, useContext } from 'react';
import type { SectionId } from '../app/sections';
```

```replace
import { createContext, useContext } from 'react';
```

#### B.2 EDIT `frontend/src/products/productContext.ts`

```find
  /** The routed section, or `undefined` on the settings route. */
  section: SectionId | undefined;
```

```replace
  /** The routed section id, or `undefined` on the settings route. The kit doesn't know an app's sections. */
  section: string | undefined;
```

### Run step B

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U01-inversions.md B`
   - Expect: `APPLY B ok ops=2 files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs vitest src/shell/PeekDock.test.tsx src/shell/ProductSwitcher.test.tsx src/app/router.test.tsx`
   - Expect: `Test Files  3 passed (3)`, `Tests  17 passed (17)`, then `CHECK vitest exit=0`.
3. `node tasks/tower-plan/check.mjs eslint src/products/productContext.ts`
   - Expect: `CHECK eslint exit=0`.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U01-inversions.md B`
   - Expect: one `STAGED M` line, then `COMMIT B ok sha=<sha> files=1`.

#### B COMMIT

```message
refactor(frontend): type the context section as a string

The product context moves to the shared kit, which can't import the
terminal's SectionId. Every reader of the field already treats it as a
string, and ProductProvider keeps its own narrow SectionId local.

Inversion B of tasks/tower-plan.md, P0. No behaviour change.
```

---

## Step C (prefactor): `UiScalePct` moves into the ui store

#### C.1 EDIT `frontend/src/store/ui.ts`

```find
import { persist } from 'zustand/middleware';
import type { UiScalePct } from '../types/settings';
```

```replace
import { persist } from 'zustand/middleware';

/** The three UI text scale steps (D11). */
export type UiScalePct = 90 | 100 | 110;
```

#### C.2 EDIT `frontend/src/theme/uiScale.ts`

```find
import { useUiStore } from '../store/ui';
import type { UiScalePct } from '../types/settings';
```

```replace
import { useUiStore, type UiScalePct } from '../store/ui';
```

#### C.3 EDIT `frontend/src/types/settings.ts`

```find
import type { Accent, ChText, Scheme, ThemePref, UpDown } from '../store/theme';
```

```replace
import type { Accent, ChText, Scheme, ThemePref, UpDown } from '../store/theme';
import type { UiScalePct } from '../store/ui';
```

#### C.4 EDIT `frontend/src/types/settings.ts`

```find
export type UiScalePct = 90 | 100 | 110;
```

```replace
export type { UiScalePct };
```

### Run step C

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U01-inversions.md C`
   - Expect: `APPLY C ok ops=4 files-written=3 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs vitest src/theme/uiScale.test.ts src/theme/uiScale.cssContract.test.ts src/services/settingsSync.test.ts src/shell/SettingsPage.test.tsx`
   - Expect: `Test Files  4 passed (4)`, `Tests  44 passed (44)`, then `CHECK vitest exit=0`.
3. `node tasks/tower-plan/check.mjs eslint src/store/ui.ts src/theme/uiScale.ts src/types/settings.ts`
   - Expect: `CHECK eslint exit=0`.
4. `node tasks/tower-plan/check.mjs grep "from '../types/settings'" frontend/src/store/ui.ts frontend/src/theme/uiScale.ts`
   - Expect: `CHECK grep exit=1 matches=0`.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U01-inversions.md C`
   - Expect: three `STAGED M` lines, then `COMMIT C ok sha=<sha> files=3`.

#### C COMMIT

```message
refactor(frontend): define UiScalePct in the ui store

The ui store moves to the shared kit, and types/settings.ts pulls in
the chart, drawing and event-filter stores. The type now lives beside
the store that holds it; types/settings.ts re-exports it, so its other
importers don't change.

Inversion C of tasks/tower-plan.md, P0. No behaviour change.
```

---

Then write the report U00-rules.md asks for. The orchestrating session runs `npx tsc -b` and the
full suite after each of your commits; that isn't yours to run.

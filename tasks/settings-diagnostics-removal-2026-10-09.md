# The diagnostics card comes off the settings page (2026-10-09)

STATUS: in progress. Records committed; red test next.
LAST UPDATED: 2026-10-09T00:3x local
DONE: the orphan map (below) is measured; the operator ruling + lessons row
committed with this spec.
NEXT: commit the red test alone, then green (markup + orphans + tests),
frontend gates, deploy through the verified driver, edge check.
DECIDED: see ## Decisions.
OPEN: none.

## CONTRACT

**FROZEN:** 2026-10-09

Deliverables:

1. The DIAGNOSTICS card (WS states, active topics, LAST HELLO, APP VERSION)
   removed from `SettingsPage.tsx`, along with the code it uniquely fed
   (see the orphan map), the CSS rules it uniquely used, and the
   `__APP_VERSION__` define/declare whose only reader it was.
2. The tests rewritten to the new behavior: the census without DIAGNOSTICS,
   the app-version asserts dropped, and the `get_hello` test inverted.
3. Red committed alone first, then green. Frontend gates green. Deployed
   through `scripts/deploy_scheduled.ps1`, edge verified.

Anti-goals: no change to the connection store (it feeds the live app),
no touch on NOTIFICATIONS/SOUND/SESSION/APPEARANCE, no backend work,
no caddy/cache work (still the operator's parked item).

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | Only the diagnostics card uses `connections`, `hello`, `PRODUCTS`, `__APP_VERSION__` inside `SettingsPage.tsx` | measured | the Grep sweep over the file: 11 matches, all in the card or its feeders | 2026-10-09 |
| 2 | `__APP_VERSION__`'s only reader is that card | measured | the sweep over `frontend/`: `vite.config.ts:15`, `vitest.config.ts:7-10`, `vite-env.d.ts:19`, the card, the test asserts | 2026-10-09 |
| 3 | `.set-diag` and `.set-topics` are the only CSS rules the card uniquely uses | measured | the sweep over `src/`: `set-diag` at `settings.css:15` + the card's body; `set-topics` at `:16` + the card; `set-field` and `set-lab` are shared with the two cards | 2026-10-09 |
| 4 | Three tests pin the card today | measured | `SettingsPage.test.tsx:13,17-18,41-45` | 2026-10-09 |
| 5 | The connection store itself stays untouched; the page just stops reading it | decision | the reading at `SettingsPage.tsx:61` is page-local | 2026-10-09 |

## Decisions

- The whole card goes, per the operator's wording ("remove the diagnostics").
- Two red pins in their own describe: no DIAGNOSTICS in the DOM, no
  `get_hello` request. The census edit and the inverted request test belong to
  green, so red is a clean fail and the assert edits trace to the change.
- `vite.config.ts`, `vitest.config.ts` and `vite-env.d.ts` entries are removed
  with the card, since its only reader dies: dead config is the orphan of this
  change, not a pre-existing leftover.

## Steps

- P1. This spec + the two registers, committed path-scoped.
- P2. Red: the two pins in `SettingsPage.test.tsx`, failing for the stated
  reason (the card is still rendered and still requests).
- P3. Green: the card block out; orphans out (`useEffect/useState` imports,
  `PRODUCTS`, `useConnectionStore` read, `hello` state + effect,
  `__APP_VERSION__` spine); the census and the get_hello tests rewritten.
- P4. Gates: `npx tsc -b`, `npx vitest run`, `npm run lint`, `npm run knip`.
- P5. Deploy via `scripts/deploy_scheduled.ps1`; verify the new bundle hash at
  the edge and confirm the settings page no longer renders DIAGNOSTICS
  (bundle text carries no `LAST HELLO` / `APP VERSION` markers).

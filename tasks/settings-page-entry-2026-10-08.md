# The settings entry the app never had (2026-10-08)

STATUS: implemented and deploying. Red `bd09d92d`, green `128b3487`;
gates: tsc 0, vitest 2991 passed, lint 0, knip 0. The deploy via
scripts/deploy_scheduled.ps1 runs this turn; its new bundle hash and the
ALL SETTINGS string on the edge are the close-out check.
LAST UPDATED: 2026-10-09T00:2x local
DONE: the diagnosis (conversational; root cause = no affordance reaches
/{product}/settings anywhere in the app; the shell has no address bar).
Registered: `ed2c885f` (lessons row), the deploy task file is closed.
NEXT: commit the red test (this turn), then the green row, then the frontend
gates, then the deploy through scripts/deploy_scheduled.ps1.
DECIDED: see ## Decisions.
OPEN: the caddy Cache-Control rule stays with the operator (upstream finding,
out of scope here).

## CONTRACT

**FROZEN:** 2026-10-08

Deliverables:

1. **A bottom row in SettingsPopover** labelled `ALL SETTINGS`: click = close
   the popover + navigate to `/{routed product}/settings`, using
   `useProduct().active` and `useNavigate`. No new CSS (the global button reset
   plus `.row` hover already style it), no new tokens, no new component.
2. **Red then green commits**, the red committed alone first.
3. **Frontend gates**: `npx tsc -b`, `npx vitest run`, `npm run lint`,
   `npm run knip` all exit 0.
4. **Deploy** through the verified driver, then the served-bundle check.

Done is decided by:

- The red test committed and failing for the stated reason (no such row).
- The green test passing: the click routes to the settings page (real Routes,
  emitted marker) and closes the popover.
- Gates exit 0, the deploy log exits 0, and the edge serves a bundle whose
  hash differs from index-CFD9AuuU.js and whose text carries ALL SETTINGS.

Anti-goals:

- No seventh Rail section (D7 pins six sections), no Popover restructure,
  no shell rebuild, no cache-header work here.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | `useProduct().active` is the routed product (defaults to `gc` off-route) | mechanism | `products/productContext.ts:13-14`, harness default | 2026-10-08 |
| 2 | A `<button>` in `.row` is already styled by the global reset | observed | `theme/base.css:28` (font/color/bg/border/padding reset) and `components/Popover.css:3-4` (hover) | 2026-10-08 |
| 3 | The gear popover renders for every product from one TopBar | observed | `TopBar.tsx:35-81`; the product tint seg is app-global | 2026-10-08 |
| 4 | `getByText` is the portal-safe query in tests (the portal stays a11y-hidden in jsdom) | pattern | `SettingsPopover.test.tsx:98-101` | 2026-10-08 |
| 5 | Nothing today navigates to the settings route | measured | the exhaustive sweep in the diagnosis reply (3 hits, all chart/product) | 2026-10-08 |

## Decisions

- Label `ALL SETTINGS`; a bottom action row under the PEEK group; title
  "Open the full settings page". A rail section would have moved D7's pinned
  six-section design; a popover row is the minimal blast radius.
- Scope bound to the popover. The popover row keeps the entry reachable
  wherever the gear is, which is where the operator already looks.

## Steps

- P1. This spec, then the red test in `SettingsPopover.test.tsx`: assert the
  ALL SETTINGS row routes to `/{product}/settings` (real Routes + marker) and
  closes the popover. Verify: the run fails naming the missing row.
- P2. Green: the row in `SettingsPopover.tsx`. Verify: the file's tests pass.
- P3. `npx tsc -b`, `npx vitest run`, `npm run lint`, `npm run knip`.
- P4. Deploy via `scripts/deploy_scheduled.ps1`; verify the new hash and the
  ALL SETTINGS string on the edge.

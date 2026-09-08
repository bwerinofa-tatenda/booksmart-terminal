# Orderflow tape: split the event row into columns

**STATUS:** implementation COMPLETE and gated; phase review RETURNED and all five findings fixed.
Only the push is left.
**LAST UPDATED:** 2026-09-08

<!-- The headings below are the progress-log FIELD NAMES that AGENTS.md prescribes verbatim, and
     four other task files answer to the same `^## DONE` grep. Sentence case would break that. -->
<!-- vale Google.Headings = NO -->

## DONE

| sha | what |
| --- | --- |
| `7154594e` | red. `TapeList.test.tsx` header and cell describes, the four-figure LARGE_TRADE case, the `rowIds()` helper in `TapePage.test.tsx`. Committed alone so the red state is in history. 6 files, +136/-40. |
| `84adba18` | green. Six columns plus Locate, the shared grid, `fields` renamed `detail`, the normalizer made decimals-free. 11 files, +189/-162. |
| `1de2a346` | the ruling record and the P6 superseding block. |
| `23162789` | this log, with the review dispatch. |
| `769e684a` | F1, F4, and F5. The row-order guard, the badge title assertion, the header-placement line. |
| `a8e18279` | F2. The headless gate revived and extended with the grid-template and left-edge checks. |
| `8aa177fc` | F3 red. The table-semantics test, committed alone and failing on `[role="table"]`. |
| `fd4620e7` | F3 green. The `role="table"` wrapper, the row and cell roles, the `.tp-table` flex rule. |

Gates on `84adba18`: `npx tsc -b` clean, `npx eslint src/features/orderflow` exit 0,
`npm run check:no-legacy-client` clean, orderflow 82/82, full frontend suite 196 files and 2,646
tests passed. `python scripts/vale_changed.py` 0 on changed lines for `1de2a346`.

Mutation pass, seven applied and all seven killed, each reverted with `git checkout --`:

| # | mutant | killed by |
| --- | --- | --- |
| M1 | delete the SIDE cell | 8 tests |
| M2 | `toLocaleString('en-US')` to bare `toLocaleString()` | the en-US separator test, 1 failure |
| M3 | drop `title={ev.detail}` | 1 failure |
| M4 | swap the SIDE and PRICE header spans | "names all six columns in the order the rows render them" |
| M5 | render the header only when `events.length > 0` | "survives an empty tape, so the columns stay named" |
| M6 | give `.tp-head` the `tp-row` class | 13 failures, including "is not itself counted as an event row" |
| M7 | `fmtDeltaFull(vd)` to `fmtDeltaFull(Math.abs(vd))` | the LIQUIDITY_MARKER detail assertion |

M3's first run returned empty because a `grep -E "^ *Tests "` anchor could not match past the ANSI
codes that precede the line start. That is the shape where an empty return and a pass look the same,
so the result was declared unknown and the mutant re-applied and re-run rather than counted.

## Phase review

`opus-phase-reviewer` returned `docs/tape-columns-phase-review-2026-09-08.md`, verdict **fix-first**,
15 raw findings culled to 5 verified and 10 refuted, all five reproduced by the reviewer with a
mutant or a browser measurement. Every one is now fixed and each fix carries its own mutant.

| # | finding | fix | mutant that proves the fix |
| --- | --- | --- | --- |
| F1 | major. The header pinned a column ORDER the rows did not. Swapping `.tp-side` and `.tp-px` in the row alone rendered every price under SIDE with 82/82 green. | `769e684a`. A guard that reads both sequences off the DOM. | the reviewer's M1, re-applied here and killed. |
| F2 | major. `headless-p6.mjs` had been dead at Part C since 2026-07-27, and vitest runs `css: false`, so the repo had no instrument that could see the grid rule at all. | `a8e18279`. `localStorage.clear()` before the Part C reload, plus a header/row template comparison and a per-column left-edge check. | a CSS mutant on `grid-template-columns`, caught by the new check. |
| F3 | minor. A visual table with no table semantics, so the columns took the labels away from a screen reader and gave nothing back. | `8aa177fc` red, `fd4620e7` green. | six, below. |
| F4 | minor. The new badge `title` was unpinned; deleting it survived 82/82. | `769e684a`. | the reviewer's M6. |
| F5 | minor. "The header sits OUTSIDE the scroll region" was a comment, not an assertion. | `769e684a`. | the reviewer's M2. |

F3's mutation pass, six applied, all six killed, each reverted:

| # | mutant | killed by |
| --- | --- | --- |
| M9 | drop `role="table"` from the wrapper | `expected null not to be null` |
| M10 | drop `role="cell"` from `SizeCell` | `expected 5 to have a length of 6` |
| M11 | `Badge` stops forwarding the `role` prop | `expected 5 to have a length of 6` |
| M12 | drop `role="rowgroup"` from `.tp-rows` | `expected null to be 'rowgroup'` |
| M13 | drop `role="row"` from `.tp-head` | `expected null to be 'row'` |
| M14 | drop `role="columnheader"` from one header span | the columnheader label list |

Gates after F3: `npx tsc -b` clean, `npx eslint` exit 0, `npm run check:no-legacy-client` clean,
full frontend suite 196 files and 2,649 tests passed, and `node scripts/headless-p6.mjs` green on
all 20 assertions with zero console errors. That last one is what proves the new wrapper changed no
layout: it still reports one grid template for the header and the rows, with every label at its
column left edge.

## NEXT

`git push origin main`. Nothing else is outstanding.

## DECIDED

- **The column set and the header**, ruled by the operator from options I wrote:
  `TIME | EVENT | SIDE | PRICE | SIZE | DETAIL` plus the existing Locate button. Full record and the
  reasons `type` and `change` were dropped: `tasks/operator-rulings.md`, 2026-09-08.
- **Severity stays dropped**, which confirms the standing P6 pin rather than changing it.
- **The normalizer is decimals-free rather than partially so.** Once no detail string formats a
  price, the parameter had no reader left, and `tsc` gates every call site by arity. Leaving it
  would have been an accumulated path with no consumer.
- **The delta keeps its sign in DETAIL** even though SIZE now has a column, because SIZE shows
  `Math.abs(volume_delta)` so the MIN SIZE filter can rank it. Without the sign nothing on the row
  separates liquidity added from pulled.
- **The two decimals-independence tests were deleted, not repaired.** With the parameter gone they
  asserted that a function returns the same value when called twice.
- **Implementation stayed in-session.** It was assigned to opencode and pulled back before any
  handoff was written.

## OPEN

- Nothing. The jsdom question is answered: the gap was real, it was wider than this package (six
  weeks of the browser gate being unreachable), and `a8e18279` closes it with a standing check
  rather than a one-off probe.

## Collateral, and it affects the other session on this tree

The review ran its mutants in a detached `git worktree` with a junctioned `node_modules`, and its
cleanup deleted **through** the junction. `node_modules/.bin` was gone entirely while 285 package
directories survived, so `npx tsc` failed with a message about TypeScript not being installed while
`typescript/bin/tsc` was sitting on disk. `npm install` restored the 93 bin shims with the lockfile
untouched, but `npx eslint` then died on a missing `@eslint-community/eslint-utils` module, so the
damage was deeper than the shims. `npm ci` fixed it, exit 0, and every gate has been green since.

The lesson for the next dispatch: a Windows junction is not a copy, and a reviewer told to isolate
itself from the shared tree can still reach back through one. Junction to a read-only copy, or let
the leg install its own.

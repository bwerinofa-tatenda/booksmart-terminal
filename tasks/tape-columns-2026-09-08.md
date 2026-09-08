# Orderflow tape: split the event row into columns

**STATUS:** implementation COMPLETE and gated; phase review DISPATCHED and running.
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

## NEXT

**A phase review is running and it is the only state here a resume cannot rebuild.**

- **Agent:** `opus-phase-reviewer`, dispatched 2026-09-08.
- **Report path:** `docs/tape-columns-phase-review-2026-09-08.md`, un-ignored in `.gitignore`.
- **Commit it reads:** `84adba18` for the frontend, which is byte-identical to the `frontend/` tree
  at HEAD. Its citations resolve with `git show 84adba18:<path>`, not against a later working copy.
- **Scope given:** the decimals cascade across both hooks and both pages, the per-kind DETAIL
  strings, test strength on both axes including whether the two deleted decimals-independence tests
  were really tautologies, the header/row grid contract that jsdom cannot see, `trace-to-request`,
  and the accessibility of a div-grid header.
- **Did it leave anything behind:** `ls docs/tape-columns-phase-review-2026-09-08.md`.

After the report lands: act on it, then push. The push gate is REVIEWED and COMPLETED, and only the
second half is satisfied.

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

- Nothing blocking. The grid-template contract is invisible to jsdom, so no test can see `.tp-head`
  and `.tp-row` diverge; whether that gap is worth closing is a question put to the reviewer.

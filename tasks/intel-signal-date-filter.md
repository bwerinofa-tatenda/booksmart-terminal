# Intel: date filter for signals

## STATUS

- **STATUS:** complete
- **LAST UPDATED:** 2026-08-27
- **DONE:**
  - `b40298c3` C1 red: 9 cases in `useSignalRange.test.tsx` plus a non-implementing stub, so the
    red landed on assertions (8 failed, 1 passed) rather than on a missing module.
  - `25bb55ec` C2 green: `useSignalRange` implemented, `belongsToProduct` exported from
    `useSignalFeed.ts`. 9/9 pass, `npx tsc -b` clean.
  - `a473906d` C3 red: `SignalBoard.range.test.tsx`, 9 cases, 7 failing on assertions.
    `SignalBoardProps` now requires `ctx` / `onCtxChange` / `range`; the body still ignores them,
    so the red is behavioural. All five call sites pass LIVE defaults, `IntelPage.tsx` temporarily.
  - `28db459a` C4 green: `SignalBoard` body (picker row, card-source switch, four distinct
    states, depth note), `IntelPage` wired for real, `intel.css`. Frontend suite 1736/1736,
    `tsc -b` clean.
  - `a1984278` C5 red: `intelRange.params.test.tsx`, 7 cases, 4 failing on assertions. The hooks
    and the component take `ctx` but ignore it, so the red is behavioural.
  - `c885bbca` C6 green: `rangeBounds` in `RangePicker.tsx` is the one place a context becomes
    `since`/`before`; both `get_history` hooks use it and depend on the bounds. `GatedAttempts`
    gained the `.gat-range` header label, `dayLabel` moved into `format.ts`, and `useSignalRange`
    was moved onto the same helper rather than keeping its own copy. Frontend 1752/1752, tsc clean.
  - C7: the mutation pass below, seven mutants, all killed.
- **NEXT:** nothing. The work is delivered and gated. A follow-on, if the operator wants one, is
  the backend `signals` history domain named under "Out of scope" in the plan, which would remove
  the per-card `get_signal` round trip and let the cap rise.
- **DECIDED:** see the seven decisions below; do not re-litigate them on resume.
- **OPEN:** nothing.
- **FOREIGN:** `frontend/src/features/chart/overlays/hitIndex.test.ts` was the other session's
  untracked red test and briefly the only `npx tsc -b` error on the tree. Not mine, not touched;
  it typechecks now.

## Mutation pass (pin-the-defect)

Every mutant applied to the working tree, run, confirmed to fail the case it targets, reverted with
`git checkout --`. The three named in the plan, then one per case that had passed against code
which still ignored its new props, since such a case is a positive control and proves nothing until
something makes it fail.

| # | Site | Mutant | Case it killed |
|---|---|---|---|
| M1 | `useSignalRange` session filter | select by parsing `DDMMYY` out of the session key | selects a session by its `latest`, not by the key |
| M2 | `useSignalRange` cap | `refs.length > CAP` becomes `>=` | exactly 120 in range is NOT truncated |
| M3 | `SignalBoard` card source | `live ? stored : range.cards` swapped | both card-source cases |
| M4 | `SignalBoard` truncation note | drop the `range.truncated` guard | an untruncated range shows no note |
| M5 | `useGatedAttempts` params | send `since`/`before` unconditionally | LIVE sends NEITHER bound |
| M6 | `useSignalEvents` params | same | LIVE sends NEITHER bound |
| M7 | `GatedAttempts` header | render `.gat-range` always, reading LIVE | LIVE shows no range label |

M3 killed three cases rather than one, which is the point of swapping a branch rather than
disabling it: the LIVE arm and the RANGE arm each fail for their own reason.

The mutation runner had to be newline-agnostic. This tree is mixed, `useSignalRange.ts` being LF
while the four files around it are CRLF, and an anchor written with the wrong ending matches
nothing and reads as a surviving mutant. `scratchpad/mutate.py` normalizes, asserts exactly one
match, and restores the file's own ending.

## What this is

The SignalBoard can only show one killzone of one day: `useSignalFeed.ts:55-78` reads
`sessionsReply[0]` and stops. This adds a `LIVE / 1D / 3D / 1W / 1M / 3M / custom` picker to the
SIGNALS module that moves both the signal board and the blocked-attempts list. It closes the logged
deviation at `useGatedAttempts.ts:19-22`.

Full plan: `~/.claude/plans/bright-enchanting-lobster.md`.

## Decisions

1 to 3 were recommendations of mine that the operator took on 2026-08-27 (D298 attribution:
ratified, not authored by the operator). 4 to 7 are coding calls I took, approved with the plan.

1. Scope is SIGNALS + BLOCKED ATTEMPTS. Briefs keep their own newest-50 load.
2. Reuse `components/RangePicker.tsx`, as a filter row at the top of the SIGNALS `ModuleCard` body.
   `ModuleCard` gets no header `right` slot.
3. Frontend fan-out cap plus a truncated note. No backend change, no rebuild, no deploy.
4. RANGE keeps its own local state and never writes `useSignalStore`. That store feeds the chart's
   P4b pin overlay (`useOverlayData.ts:357,373`) from the shell (`App.tsx:43`), so writing history
   into it would put weeks of pins on the chart. `useSignalFeed.ts` is untouched but for one export.
5. The SummaryStrip `ACTIVE` / `LAST OUTCOME` chips stay LIVE. They sit beside the killzone chip and
   describe now; a three-week-old `ACTIVE 12` would be false about the current book.
6. `useSignalEvents` follows the range, or every historical card renders an empty timeline that
   reads as "nothing happened" rather than "not loaded".
7. The range is not persisted; `ctx` resets to LIVE on mount, matching `TapePage.tsx:88`.

## Traps

**A session key is not reliably a date.** `_SESSION_PREFIX_RE` (`signals/repository.py:238`) wants
`DDMMYY` + `ASIA|LON|NY|OFF`, but the mock's current session is `GC0001NY`
(`services/mock/signalIds.ts:11-13`) and does not parse. Select sessions on the `latest` ISO field
(`repository.py:283`), then filter exactly on each card's own `timestamp`.

**Never run `npm run build` here.** `frontend/dist` is bind-mounted live into the public caddy
container. Use `npx tsc -b` and `npx vitest run`.

## Commits

| # | Contents | Gate |
|---|---|---|
| C1 | red: `useSignalRange.test.tsx` + non-implementing stub | vitest red on assertions |
| C2 | `useSignalRange` + export `belongsToProduct` | vitest green |
| C3 | red: SignalBoard LIVE/RANGE source test | vitest red |
| C4 | `SignalBoard` picker + `IntelPage` wiring + `intel.css` | vitest green |
| C5 | red: gated/events range-param tests | vitest red |
| C6 | `useGatedAttempts` + `useSignalEvents` + `GatedAttempts` header | vitest green |
| C7 | mutation report, this file closed | tsc + vitest + vale |

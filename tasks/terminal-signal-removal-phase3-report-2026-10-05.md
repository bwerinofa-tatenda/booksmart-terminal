STATUS: done
LAST UPDATED: 2026-10-05T01:49:16Z (pasted from Get-Date, taken just before the green commit)
DONE: 3R f1340d96b0c8609742d88f3349e3d9a9265c2359 (2 files, +19); 3G b0f5134a300090d983735c89f40bb9a84189ff03 (20 files, +39 -1091)
NEXT: the dispatching session runs `npx tsc -b`, the whole suite, eslint and knip on b0f5134a, and commits this report
OPEN:
1. Orphaned export, file not named by the phase, NOT edited: `mulberry32` in `frontend/src/services/mock/prng.ts:9`. Its only outside reader was the deleted `placement.coherence.test.ts`. After the deletes, `git grep -n -w mulberry32 -- src scripts` shows the declaration (prng.ts:9), its internal use (prng.ts:32, `seededStream`), and two private copies in `scripts/gen-golden-fixture.mjs` and `components/KitchenSink.tsx` that declare their own function. knip will report the export; the dispatching session removes the `export` keyword.
2. Orphan removed by me, not named in the plan: the local helper `strOrDefault` in `services/datasource/MockDataSource.ts` (its only readers were `listSignals`/`getSignal` arms). `git grep strOrDefault -- src` prints nothing now. The import `roundTo` of the same file also left the import list (its only reader was `listSignals`).
3. Comment rewords (comment lines only):
   - `services/datasource/MockDataSource.ts` get_history case, comment above `domainFilters`: the plan deletes "the comment at 182-183", but those two lines open a four-line sentence whose last two lines describe the `domainFilters` spread that stays. I removed only the clause naming `signal_attempts` `outcome` and rejoined the lines.
   - `services/mock/history.ts` doc comment of `ISO_CURSOR_DOMAINS`, the P9 paragraph: removed the `signal_events`/SignalBoard clause, now "feeds the BriefsReader list AGE. The consumer coerces the ISO cursor back via `lib/historyRow`; ...". The P13-0 paragraph was removed whole.
   - `services/ws/protocol.test.ts`: the first comment sentence became "A serializer that strips `+00:00` sends a tz-LESS ISO UTC string." The leading "Fix 1:" was dropped because the plan's replacement sentence does not carry it; the comment was re-wrapped.
   - `frontend/scripts/headless-p9.mjs` header comment (1-4) now names the BriefsReader and the INTEL strip only; line 62 comment became `// briefs list + live events`.
4. Other deletions that the plan names without a line range and that I did by anchor: the P13-0 `CURSOR_FIELD` entry with its two comment lines, the `STEP` entry for `signal_attempts` with its comment line, in `services/mock/history.ts`.
5. Not run (belong to the dispatching session): `npx tsc -b`, whole `npx vitest run`, eslint, knip, any headless script (C9 for headless-p9.mjs is not run). `tests/websocket/test_frontend_contract.py` (Python) was not run; it indexes `CONTRACT["events"]` and `CONTRACT["history"]` by key (lines 57-64, 204-221, 391-400), so the new top-level key `terminal_unused` does not reach it.
6. `protocol.test.ts:251` still uses the string `'signal.new'` (an unrelated routing frame test); the plan does not name it, so it is untouched.

## First command

`git -C D:/bs-worktrees/bs-signal-removal rev-parse HEAD` printed `374430dbea4718950d9974adcd4f10f7164dd4dd`, the Phase 3 base. `git status --short` was empty.

## Red run (3R)

`npx vitest run src/services/ws/topics.test.ts src/services/mock/fixtures/contract.test.ts`:

```
 Test Files  2 failed (2)
      Tests  3 failed | 81 passed (84)
```

Failing assertions (the three the step names, and no others):

- topics.test.ts > the active product topic set > subscribes to no signal topic, on the base set or on any section: `AssertionError: expected [ 'TRADE', 'PRICE_TICK', ...(81) ] to not include 'SIGNAL_CREATED'` (topics.test.ts:100)
- contract.test.ts > contract enumerations match ws_contract.json > the terminal declares no signal event: `expected [ 'HELLO', 'TRADE', ...(29) ] to not include 'SIGNAL_CREATED'` (contract.test.ts:54)
- contract.test.ts > ... > the terminal declares no signal history domain: `expected [ 'delta', 'session_cvd', ...(28) ] to not include 'signal_events'` (contract.test.ts:59)

Commit f1340d96b0c8609742d88f3349e3d9a9265c2359, 2 files changed, 19 insertions. Status before commit listed only the two test files, plus the report and message file untracked.

## Green items (3G)

| Item | Result |
| --- | --- |
| 1 `ws_contract.json` `terminal_unused` after `_comment` | added 4 lines; `git diff HEAD` showed added lines only |
| 2 `contract.test.ts` interface and two equality tests | done |
| 3 `types/events.ts` (list entries, two interfaces, two `WireEventMap` lines), `types/history.ts` (two entries and one comment line) | done; UOA `signal_type`, `supported_signals` untouched |
| 4 `topics.ts` two entries and doc comment | done |
| 5 `orchestrator.ts` two `SLOW_EVENTS` entries; `fixtures/events.ts` import, `signal_events: 730`, two builders, two map lines | done; remaining imports in events.ts all still read |
| 6 `mock/history.ts` imports (2), cursor entry, ISO entries (2), step entry, two builders, outcome filter, two doc comments | done; `signal_horizon` stays; remaining imports all still read |
| 7 `MockDataSource.ts` three imports, three action names, comment, three case arms, three methods | done (see OPEN 2, 3) |
| 8 `git rm` of signalIds.ts, placement.ts, placement.coherence.test.ts, emissionDecision.ts | done; only readers were inside the four files and the MockDataSource/history/events imports removed above |
| 9 `protocol.ts` doc comment; `protocol.test.ts` two `'DELTA'`, title, comment, describe title; `latestFrameCache.ts` ` / SIGNAL_*` | done |
| 10 `git rm` headless-p13.mjs and headless-p15.mjs; two `package.json` script lines; `headless-p9.mjs` edits | done; no other reference to the two scripts outside `tasks` and `docs` |

## Closing checks

- `npx vitest run src/services/ws/topics.test.ts src/services/mock/fixtures/contract.test.ts`: 2 files passed, 80 tests (10 + 70, as the step gives).
- `npx vitest run src/services/ws/protocol.test.ts src/services/datasource/MockDataSource.test.ts`: 2 files passed, 49 tests (35 + 14, as the step gives).
- C1 from the worktree root (the exact command of plan line 44, four exclusions): prints `0`.
- `git diff HEAD -- frontend/contract/ws_contract.json` before the commit: 4 added lines, no removed line.
- `git grep -n -i -E "signal|sig-|ACTIVE|OUTCOME" -- frontend/scripts/headless-p9.mjs`: no output (exit 1).
- `git grep -n -w SignalCreatedEvent|SignalUpdatedEvent|MockPlacementState|MockDecision -- src scripts`: no output.
- Status before the green commit listed only files the step names; untracked were the report and the two message files.

## Commits

- 3R: `f1340d96b0c8609742d88f3349e3d9a9265c2359` test(ws): pin a terminal with no signal topics, 2 files
- 3G: `b0f5134a300090d983735c89f40bb9a84189ff03` feat(ws): drop signal topics, types and mocks, 20 files (6 deleted)

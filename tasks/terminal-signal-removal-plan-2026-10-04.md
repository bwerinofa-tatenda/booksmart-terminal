# Terminal signal removal plan (part 1 of the Intel redesign)

```
STATUS: complete, revision 1. The orchestrating session froze the CONTRACT on 2026-10-05 and settled OPEN items 1, 2, 3, 7 and 8 below; progress from here on is logged in tasks/intel-redesign-2026-10-04.md, and this file is not edited while a phase runs (the brief cites it by line). CARRIED OUT 2026-10-05: the three phases and the three review fixes are merged into `main` at `c3786f9a` (D627) and not deployed. The CONTRACT carries one AMENDED line, for C6 and C10, and the test count table one more row.
REVISION 1 STATE: every section below this block is the revision 1 text, written against `15ce7af2`. The working notes keep the revision 0 sections measured at `c54a948f`, each marked superseded where a revision 1 section replaces it.
LAST UPDATED: 2026-10-05T00:57:43Z (pasted). On disk at revision 1: CONTRACT with its "Revision 1" subsection, Premises (P1 to P28), Decisions (D-1 to D-16), Steps (0 done, 1P, 1R, 1G, 2R, 2G, 3R, 3G, gates, test count table), Borderline items, Wording for the operator, Files shared with the two peer plans, Risks and escalation, Working notes (with the revision 1 baselines, test blocks and stay-list).
TOOLS: Bash answered 2026-10-05T00:57:43Z (`git -C D:/bs-worktrees/bs-signal-removal rev-parse HEAD` = 5f2533ac37e01143ec65156ecec54c1e06a73698). `git diff --stat 15ce7af2 HEAD -- frontend` in the worktree printed nothing, so `frontend/` there is the base. PowerShell was not needed. Not run, by instruction (host short of memory): `npx tsc -b`, a whole `npx vitest run`, `npx eslint .`, `npm run -s knip`, any headless script.
DECIDED: D-1 to D-16 under Decisions. In short: three phases (chart, Intel, wire layer), each red then green; the contract JSON gains `terminal_unused` and no Python file moves; no settings version bump (D-5 kept, its reason corrected in P21); Intel in between is the briefs reader at full width; step 0 (the card reference) is done at `5f2533ac`; the news merge `0ee80444` is in the base; the news master is `dc.ov.news` and `drawNewsPins` is replaced whole; the `'triangle'` glyph stays and only `'capsule'` goes (D-16); the implementer is `sonnet-implementer-high` (D-15); C1 gains two exclusions and C2 names seven edited files (both listed under "Revision 1" in the CONTRACT as revision 0 defects, not forced by the base).
OPEN:
1. For the operator, marked NEW and not settled by this plan: B9 (remove `capsule` only, keep `triangle`), W6 (the pins menu after the removal reads Absorption, Sweeps, Reactions, size mode; News is its own row today), and the note on B5 (a Medium release that a High one covers now draws its lesser mark, because the bias row that hid it is gone). W1 still fits the code; W2 to W5 are unchanged. SETTLED 2026-10-05 by the orchestrating session: B9 is taken as a coding decision (D-16; `engine/levelsOverlay.ts:247` re-read), W6 and the B5 note go to the operator in the report, and the steps run as written.
2. SETTLED 2026-10-05: the orchestrating session accepts both CONTRACT fixes that the base did not force (C1's two exclusions, P24, re-run and four lines found; C2's seven edited files, P18). C1 re-run at `5f2533ac` prints 757.
3. SETTLED: the orchestrating session measured the whole-tree baselines at `15ce7af2` before this revision (P16c: tsc exit 0; vitest 201 files and 2758 tests; eslint 9 errors; knip 37 lines), in `tasks/intel-redesign-2026-10-04.md`, "Baselines at `15ce7af2`". The test count table starts from them.
4. Not run: the `moves` expectation in the kept `draw.test.ts` gating test changes from 1 to 0 by mechanism (P27). Step 1G's file-scoped run is the check, and a different number is a STOP.
5. Not measured: the headless p9 live-update check is deleted with the signal rows (P28), and no vitest file pins the briefs live path (D-10). This is a gap for the Intel redesign to close, not for this plan.
6. Not measured: whether the heatmap plan has landed on `main`. Step 1P's `git diff --stat 15ce7af2 HEAD -- frontend` shows it before each phase, and any output sends the affected step back to the planner.
7. SETTLED: C11 was checked by eye by the orchestrating session at step 0; the `README.md` at `5f2533ac` names a picture for each of the six card states and for the whole page.
8. SETTLED: the operator gave the go in words on 2026-10-05 (`tasks/operator-rulings.md`, "the signal removal has its go"). It covers the plan through the code review and the merge, and not the deploy.
```

Brief: `tasks/intel-redesign-2026-10-04.md`, sections "Planner brief" and "Planner brief, revision
1". Revision 0 read the tree at `c54a948f`. Revision 1 (2026-10-05) reads it at `15ce7af2`, the
worktree's base; the worktree's HEAD is `5f2533ac`, which adds step 0 and no `frontend/` change.

## CONTRACT

**FROZEN:** 2026-10-05

**AMENDED:** D627 C6 and C10 are reworded at the merge, 2026-10-05, because the work showed the
wording of each to be wrong. C6 asked for no lint error in any file the plan touched, and two of
the base's nine errors are in such files, on lines the plan doesn't change. C10 named two tests
that don't run for a profile at the current store version; the test that the code review's F1
added does. C5's table gains a row for the three review fixes: 185 files, 2517 tests.

**Deliverables**

1. A tracked reference for the signal card design, `tasks/signal-card-reference-2026-10-04/`,
   committed before any delete: a `README.md` and the pictures it indexes.
2. The chart draws no signal arrow and no bias capsule, the overlay menu offers neither toggle, and
   no chart module reads the signal store.
3. Intel is the summary strip (tabs, LATEST BRIEF, killzone) over the briefs reader at full width.
   The signal board, the gated attempts table, the decision and placement panels, and the two
   signal chips are gone. The specialists page is untouched.
4. The terminal subscribes to no signal topic, declares no signal event type or history domain,
   and carries no signal mock. `frontend/contract/ws_contract.json` keeps its `events` and
   `history` blocks byte for byte and gains one top-level key, `terminal_unused`.

**Checks that decide done** (run by the orchestrating session in `frontend/` of the worktree,
unless a path says otherwise; C1 to C3 from the worktree root)

- C1. `git grep -n -E "SIGNAL_CREATED|SIGNAL_UPDATED|signal_events|signal_attempts|useSignal|SignalBoard|SignalCard|signalCard|SignalPin|BiasPin|BiasGroup|BIAS_|GatedAttempt|gatedAttempt|DecisionPanel|PlacementSection|placementPath|emissionDecision|episodeEmission|drawBiasPins|drawSignalPins|store/signals|[lL]istSignal|[gG]etSignal|list_signal|get_signal|signalIds|capsule" -- frontend/src frontend/scripts ':!frontend/src/services/ws/topics.test.ts' ':!frontend/src/services/mock/fixtures/contract.test.ts' ':!frontend/src/features/intel/specialists/specialistCycle.ts' ':!frontend/src/features/options/UoaBiasSplit.tsx' | wc -l`
  prints `0`. At `15ce7af2` it prints `757` (62 files), so a zero is not an empty instrument. The
  first two excluded files hold the absence pins of step 3R, which have to name what is absent. The
  other two are untouched surfaces whose own names match `BIAS_` (`BIAS_LINE_RE` on the specialists
  page, `BIAS_WINDOW` in the UOA split).
- C2. `git grep -l -i "signal" -- frontend/src frontend/scripts` lists only files named in
  "The stay-list" under Working notes (at `15ce7af2`: 31 files this plan does not touch and seven
  it edits that keep a use of the word for something else), and
  the five test files that pin the absence: `features/chart/OverlayPopover.test.tsx`,
  `store/overlaySettings.test.ts`, `features/intel/IntelPage.test.tsx`, `services/ws/topics.test.ts`,
  `services/mock/fixtures/contract.test.ts`.
- C3. `git diff <base>..HEAD --stat -- src tests config skills alembic services deploy` prints
  nothing, and `git diff <base>..HEAD -- frontend/contract/ws_contract.json` shows added lines only.
- C4. `npx tsc -b` exits 0.
- C5. `npx vitest run` exits 0 with the file and test counts in "Test count before and after".
- C6. `npx eslint .` reports no error that the base run did not report, and at most the 9 it
  reports at the base.
- C7. `npm run -s knip` reports no item that the base run did not.
- C8. From the repo root, `PYTHONPATH=src python -m pytest tests/websocket -q` passes with the same
  count as at the base (`tests/websocket/test_frontend_contract.py` alone: 66 passed).
- C9. `npm run headless:p9` exits 0 and its two pictures show Intel with the briefs reader only.
- C10. A browser profile holding overlay settings written by the base build loads the chart with
  no console error; pinned in code by the two `withOverlayDefaults` tests of steps 1R and 2R for a
  profile below the current store version, and for a profile at it by the test `installs a
  current-version blob that still carries the signal and bias keys` in
  `store/overlaySettings.test.ts`.
- C11. `tasks/signal-card-reference-2026-10-04/README.md` names a picture for every card state it
  lists and the commit that last carried the source.

**Anti-goals**

- No new Intel content, no redesign, no new empty state, chip, or section.
- No edit under `src/`, `tests/`, `config/`, `skills/`, `alembic/`, `services/` or `deploy/`.
- No change to what the server publishes or to Telegram delivery.
- No edit to a Tower worktree or branch.
- Nothing leaves the chart that isn't a signal arrow or a bias capsule: large trades, news marks,
  the heatmap, key levels, the profile, and the absorption, sweep and reaction pins stay, and a news
  tablet draws the same pixels it draws today wherever no capsule covered it.
- No bump of the overlay settings store version, and no change to `OVERLAY_DEFAULTS_REV`.
- No bare `npm run build` in `frontend/`. No deploy.
- No `Dnnn` number is allocated by the plan or the implementer.

### Revision 1 (2026-10-05): what changed in the CONTRACT block, and why

The block was not frozen when these were made. The first two are forced by the new base. The next
two correct a defect of revision 0 that holds at either base, so the orchestrating session should
read them before it dates the freeze.

1. C1: the count that shows the instrument is not empty is now `757` in 62 files at `15ce7af2`
   (it was `752` in 64 files at `c54a948f`, measured without the two new exclusions; with the old
   command the new base prints 761 in 64).
2. C2: the stay-list is counted at `15ce7af2`.
3. C1 (defect, not base-forced): two exclusions added,
   `features/intel/specialists/specialistCycle.ts` and `features/options/UoaBiasSplit.tsx`. Each
   holds two lines that match `BIAS_` on a surface the plan must not touch (P24), so revision 0's
   check could not reach zero.
4. C2 (defect, not base-forced): the stay-list gains the seven files the plan edits that keep the
   word "signal" for something that is not a trading signal (P18). Revision 0 allowed only
   untouched files plus `services/mock/history.ts`, so the check would have failed on six files
   that are correct.

Not changed, with a note on how to read it:

- The tablet anti-goal ("draws the same pixels it draws today wherever no capsule covered it") now
  also covers the lesser mark of a Medium release, which the news merge added. One visible effect
  is new with that mark: a Medium release under a capsule drew nothing at all, and it now draws
  its lesser mark (B5).
- C5 points at the test count table, which is re-measured: the final row is 185 files, 2516 tests.
- C10 keeps its words. It is read with P21 as corrected: a version-5 blob loads with its stale
  keys still in it, inert, and that is a clean load.
- Deliverable 1 and C11 are met at `5f2533ac`; the orchestrating session checks C11 itself.

## Premises

Rows P1, P8, P9, P12, P16, P18, P19 and P21, and the new rows P23 to P28, are dated 2026-10-05 and
measured in `D:\bs-worktrees\bs-signal-removal`; their paths are relative to `frontend/src/` and
their lines are those of `15ce7af2`. The other rows are dated 2026-10-04: their evidence is in a
file the news merge did not touch (`git diff --stat c54a948f 15ce7af2 -- frontend` names 15 files,
none of them cited by those rows), so `c54a948f:` paths in them still resolve at the new base.

| # | claim | label | evidence |
|---|---|---|---|
| P1 | `frontend/` in the worktree is identical to `15ce7af2`, and differs from `c54a948f` in 15 files | measured | in the worktree, 2026-10-05: `git rev-parse HEAD` = `5f2533ac37e0...`; `git diff --stat 15ce7af2 HEAD -- frontend` = no output; `git diff --stat c54a948f 15ce7af2 -- frontend` = `15 files changed, 317 insertions(+), 85 deletions(-)` (the healthy case for the first command, so its empty output is not a dead shell). Supersedes revision 0's row, which compared `main` with `c54a948f` |
| P2 | The Python contract test pins the JSON's `events` and `history` key sets by equality | mechanism | `tests/websocket/test_frontend_contract.py:221`, `:391` |
| P3 | No Python reader iterates the JSON's top level, so a new top-level key is invisible to them | measured | `git grep -n "CONTRACT\.\(keys\|items\|values\)\|for .* in CONTRACT\b\|set(CONTRACT)\|len(CONTRACT)" c54a948f -- tests` = 0 lines; the healthy case for a named-key reader is the hits listed under "WebSocket contract" in Working notes; `_comment` is already an extra top-level key (`ws_contract.json:3`) |
| P4 | `src/` does not read `ws_contract.json` at runtime | measured | `git grep -n ws_contract c54a948f -- src`: a HELLO field name and comments only |
| P5 | The frontend contract test pins its two lists to the same key sets by equality, then builds a mock for each | mechanism | `frontend/src/services/mock/fixtures/contract.test.ts:35-36,49-50,55-61,73-83` |
| P6 | Under `frontend/`, the JSON is read by `contract.test.ts` and `gatedAttempt.test.ts` only; the other hits are comments | measured | `git grep -ln "ws_contract.json" c54a948f -- frontend` = 6 files, read |
| P7 | The server sends a client only the topics it subscribed to | mechanism | `src/booksmart/websocket/server.py:877-885` (`_topics_allow`) |
| P8 | `withOverlayDefaults` still rebuilds `pinsGear` field by field, so a stored key it no longer names is dropped **wherever that function runs** (P21 says where) | mechanism | `store/overlaySettings.ts:312-321` at `15ce7af2`: five named `bool(...)` lines and `sizeMode`, no spread of the stored gear |
| P9 | The signal board reads and writes `pinsGear.bias`, so that key can't leave before the board does | measured | `git grep -n "pinsGear" 15ce7af2 -- frontend/src/features/intel/SignalBoard.tsx` = lines 353 and 393 |
| P10 | `store/signals.ts` has readers in both the chart and Intel, so it leaves with the second of them | measured | import list under "Import graph of what goes" in Working notes |
| P11 | Nothing in `features/chart` imports from `features/intel`, and nothing that stays in `features/intel` imports anything that goes | measured | same import list; `BriefsReader.tsx` imports only `./format` |
| P12 | The news tablet's draw code reads capsule state in these places and no other: the `covered` parameter, `hidden` (declared at 529; read at 533, 537, 546, 568, 582, 585), the lip clip (568-573), and six capsule constants: `BIAS_ROW` (536, 537), `BIAS_H` (536, new with the lesser mark), `BIAS_DASH` (548), `INVALID_ALPHA` (551, 563), `BIAS_TETHER` (554), `BIAS_GROUND_ALPHA` (577). The five constants D-8 renames all still exist under their old names | mechanism | `features/chart/overlays/pins.ts:507-617` (`drawNewsPins`), read whole at `15ce7af2`; declarations at `:57,69,71,72,84` |
| P13 | `isoToEpochSeconds` applies to every frame, not to signal frames only | mechanism | `frontend/src/services/ws/protocol.ts:105-112` (no event type in the function) |
| P14 | The headless scripts start the Vite dev server and write only under `frontend/.artifacts/`, which is ignored | mechanism | `frontend/scripts/headless-p13.mjs:18,21-22,118`; `git check-ignore -v frontend/.artifacts/x.png` = `frontend/.gitignore:27` |
| P15 | `headless-p13.mjs` and `headless-p15.mjs` test only signal surfaces; `headless-p9.mjs` tests briefs and the board | mechanism | `headless-p13.mjs:61`, `headless-p15.mjs:61`, `headless-p9.mjs:71-92,94-113` |
| P16 | The 14 test files this plan edits hold, at `15ce7af2`, the per-file counts listed in "Baselines at `15ce7af2`" under Working notes (`draw.test` 156, `ChartEngine.test` 153, and so on) | measured | `npx vitest run <file>` for each, from `frontend/` in the worktree, 2026-10-05; all passed |
| P16b | The Python contract file passes 66 tests at the worktree's HEAD | measured | in the worktree, 2026-10-05: `PYTHONPATH=src python -m pytest tests/websocket/test_frontend_contract.py -q -p no:cacheprovider` = `66 passed, 2 warnings in 6.38s` |
| P16c | Whole-tree baselines at `15ce7af2`: tsc exit 0; vitest 201 files, 2758 tests; eslint exit 1 with 9 errors; knip exit 1 with 37 lines | **not measured by this run**: the brief forbids the whole-tree gates on this host. The numbers are the orchestrating session's, in `tasks/intel-redesign-2026-10-04.md`, "Baselines at `15ce7af2`", and the test count table starts from them | the orchestrating session re-runs all four at each gate, so a wrong base number shows at the first gate as a constant offset in every row of the table |
| P17 | `fd70f529` carries a copy of the board, the two panels and the gated table under `frontend/apps/tower/src/case/` | measured | `git show fd70f529:frontend/apps/tower/src/case/SignalBoard.tsx \| wc -l` = 435, and the three siblings |
| P18 | At `15ce7af2`, 65 lines in 31 files that this plan does not edit use the word "signal" for something that is not a trading signal; seven files it does edit keep such a use after the edits | measured | 2026-10-05, in the worktree: the stay-list grep printed `31 files 65 lines`; the seven files and their lines are under "The stay-list" in Working notes, each line read |
| P19 | The news marks fix is merged, and the worktree's base holds it. (Revision 0's row, "in flight, unmerged", expired as it said it would.) | measured | 2026-10-05, in the worktree: `git log --oneline --merges -1 15ce7af2` = `0ee80444 merge(news): bring the news marks fix onto main`; `git merge-base --is-ancestor 0ee80444 15ce7af2` exits 0 |
| P20 | `sections.ts`'s Intel description and chips are rendered only by `PlaceholderSection`, which Intel does not use | mechanism | `c54a948f:frontend/src/app/SectionRoute.tsx:38-58` |
| P21 | **Corrected.** Revision 0 said "the merge path already runs `withOverlayDefaults`". It does not, at either base. The persist config is `{ name, version, migrate }` with no `merge`, so a same-version rehydrate installs the stored blob whole. `withOverlayDefaults` runs in `migrate` on a version mismatch, in the store's initial state, and on the settings-sync server blob | mechanism | `store/overlaySettings.ts:388-392` (config), `:347-359` (`migrateOverlaySettings`), `:329` (initial state); `services/settingsSync.ts:134`. The suite says the same at `store/overlaySettings.test.ts:302-303` |
| P21b | Not bumping the store version is safe: a blob at version 5 keeps `pinsGear.signals` and `pinsGear.bias` as keys nothing reads, and a blob at version 4 or lower is migrated and loses them. Nothing iterates `pinsGear` | mechanism | readers of the gear by named key only: `features/chart/OverlayPopover.tsx:365-402`, `features/chart/useOverlayData.ts:428` into `overlays/pins.ts:148-171`; the refuting query, run 2026-10-05: `git grep -n -E "Object\.(keys\|entries\|values)\([^)]*[pP]insGear\|in [a-zA-Z.]*pinsGear\|\.\.\.[a-zA-Z.()]*pinsGear" 15ce7af2 -- frontend/src` = one line, `store/overlaySettings.ts:240` (`const pn = { ...d.pinsGear, ...partial.pinsGear };`), which is the input of the named rebuild at 312-321 and not an output. `git grep -l pinsGear` names seven files: the three readers above, the store and its test, `draw.test.ts`, and two board files that are deleted |
| P23 | The `'triangle'` hit shape has a caller that stays, so it can't be deleted; `'capsule'` has none outside `pins.ts` code that goes | measured | 2026-10-05: `git grep -n -E "'triangle'\|'capsule'" 15ce7af2 -- frontend/src ':!frontend/src/features/chart/overlays/draw.test.ts'` = `engine/levelsOverlay.ts:247` (`circumradius('triangle', 5)`, hit kind `lqm`), `overlays/hitIndex.test.ts:40`, `overlays/hitIndex.ts:21,23`, `overlays/pins.ts:293` (signal arrow, goes), `overlays/pins.ts:391` (capsule, goes) |
| P24 | Four lines on untouched surfaces match C1's `BIAS_`, so C1 needs two exclusions to reach zero | measured | 2026-10-05: `git grep -n -E "BIAS_" 15ce7af2 -- frontend/src/features/intel/specialists/specialistCycle.ts frontend/src/features/options/UoaBiasSplit.tsx` = `specialistCycle.ts:218,232` (`BIAS_LINE_RE`), `UoaBiasSplit.tsx:18,21` (`BIAS_WINDOW`) |
| P25 | Step 0 is committed in the worktree and touches nothing but the reference folder | measured | 2026-10-05: worktree HEAD `5f2533ac`, "docs(intel): keep the signal card design reference", 16 files, all under `tasks/signal-card-reference-2026-10-04/`. Whether its pictures cover every card state (C11) is the orchestrating session's check and is **not** measured here |
| P26 | `format.ts`'s `dayLabel` has one importer, `GatedAttempts.tsx`, which is deleted | measured | 2026-10-05: `git grep -n "dayLabel" 15ce7af2 -- frontend/src` = `features/intel/format.ts:6`, `features/intel/GatedAttempts.tsx:22,77`, and `features/flow/modules/SessionCvdModule.tsx:27,68`, which declares its own local function of that name |
| P27 | With one absorption pin, sweeps and reactions gated off and no signal, the pins overlay records one `rect`, no `arc` and no `moveTo` | mechanism | `features/chart/overlays/pins.ts:177-210` (`drawEventPins`: the square is `x.rect` at 203, the diamond `x.moveTo` at 206); `:223-240` (`drawReactionPins`, gated off). Read, not run: the edited test of 1G item 14 is the first run of it, and a different count there is a STOP |
| P28 | **Reason for not keeping a check.** Whether `headless-p9.mjs`'s live-update check (`:115-119`, the dashboard text differs after its wait) still passes once the board is gone | **not measured, and it matters only if the block is kept** | the headless scripts are forbidden on this host for this run. D-10 deletes the block, so the plan does not rest on the answer. What is lost is named there |
| P22 | A copy of the card source under a tracked folder is not needed to keep the design: every commit on `main` before the removal keeps it | mechanism | git history is append-only on `main`; `git log -1 --format=%h -- frontend/src/features/intel/SignalBoard.tsx` = `770644f6` |

Not measured by the planner, and it matters: whether the pictures committed at `5f2533ac` show every
card state. It is C11, and it is the orchestrating session's check on its own step 0.

## Decisions

- **D-1. Three phases, in the operator's order, each a red commit then a green commit.** Chart,
  Intel, wire layer. Rejected: one commit per file (leaves importers without imports); Intel first
  (it would let `PinsGear.bias` leave in one step, but the operator said chart first).
- **D-2. `store/signals.ts`, `useSignalFeed` and its mount in `App.tsx` leave in Phase 2.** The
  chart stops reading the store in Phase 1; Intel is its last reader (P10). Rejected: a fourth
  "shared" phase for them, which has no reason once Phase 2 removes the last reader.
- **D-3. `PinsGear.signals` leaves in Phase 1 and `PinsGear.bias` in Phase 2** (P9). Between the two
  commits the board keeps its own bias switch; nothing ships between them. Rejected: editing
  `SignalBoard.tsx` in Phase 1 to stop reading the key, which is work on a file about to be deleted.
- **D-4. The contract JSON gains `terminal_unused`; `events` and `history` are untouched.** The
  frontend test asserts that the terminal's lists and `terminal_unused` together equal the
  contract's key sets, with the length arm kept. Both sides stay pinned and no Python file moves
  (P2, P3, P5). Rejected: deleting the four keys from the JSON (fails `test_frontend_contract.py:221,391`);
  keeping the four names in the frontend lists and mocks (leaves signal code in the terminal); an
  exclusion list written inside `contract.test.ts` (the contract file would no longer say what the
  terminal consumes, and the test would be pinned to its own literal).
- **D-5. No settings version bump** (P8, P21, P21b). **Kept in revision 1, with its reason
  corrected.** Revision 0 said a stale `signals` or `bias` key "is dropped by the rebuild". That is
  true only where the rebuild runs: a blob at version 4 or lower is migrated and loses the keys; a
  blob at version 5, which is what the base build writes, is installed as stored and keeps them as
  keys nothing reads, in memory and in storage, until some later bump migrates it. The load is
  clean either way, because every reader of the gear names its key (P21b). Rejected: a bump of
  `OVERLAY_SCHEMA_REV` 2 to 3, which would make every browser run `migrate` once to delete two
  inert booleans. It buys nothing a user can see, it is a behaviour change on the one stored thing
  this plan touches, and the operator's anti-goal names it. Revision 0's second reason, "collides
  with the news plan's own version bump", has expired: that bump is on the base (1 to 2).
- **D-6. Intel in between is the briefs reader at `span={12}`.** The strip keeps the tabs, LATEST
  BRIEF and the killzone chip. Rejected: leaving `span={7}` (five empty columns read as a missing
  module); a placeholder card where the board was (new content, and wording nobody ruled).
- **D-7. The card design is kept as pictures plus commit pointers, in
  `tasks/signal-card-reference-2026-10-04/`.** `README.md` lists each card state with its picture,
  the last commit on `main` carrying the source (the worktree base), and the Tower copy at
  `fd70f529` as a second pointer. Rejected: a source copy in a tracked folder (a second copy that
  drifts from nothing and that eslint, knip or tsc would have to be taught to ignore; P22); the
  Tower copy as the only reference (its branch is paused, its fate is the operator's open question,
  and it differs from `main` in 16 lines of `SignalBoard.tsx`); a git tag (the sha on `main` is
  already permanent). `tasks/` and not `docs/`, because `docs/` is ignored here.
- **D-8. The constants the news tablet borrowed from the capsule are renamed in the Phase 1 green
  commit**: `BIAS_ROW` to `BAND_ROW`, `BIAS_DASH` to `NEWS_DASH`, `BIAS_TETHER` to `NEWS_STUB`,
  `BIAS_GROUND_ALPHA` to `NEWS_GROUND_ALPHA`, `INVALID_ALPHA` to `NEWS_NOPRINT_ALPHA`. Values don't
  change. Rejected: keeping the names (bias vocabulary on news code with no bias mark left, and C1
  could not be a clean zero); a separate prefactor commit (the rename only makes sense once the
  capsule is gone, and `BIAS_ROW` is imported by a test, so it could not avoid a test file).
  **Revision 1 adds, for the lesser mark the news merge brought** (P12): `drawNewsPins` reads
  `BIAS_H` to bottom-align the lesser mark with the capsule. `BIAS_ROW.height` and `BIAS_H` are
  both 13, so the read becomes `BAND_ROW.height` and the pixel is the same. `NEWS_LIP` and
  `NEWS_COVERED_PX` have no reader once the capsule is gone and are deleted. `NEWS_H_LESSER` stays.
- **D-9. Tests that used a bias hit only to ARRANGE generic behaviour are moved onto a news hit;
  tests whose subject is the signal or bias mark are deleted.** The list is in "Test count".
  Rejected: deleting the generic ones too, which would unpin `sameMark` and the hover seam.
  **Revision 1 applies it to five tests in `overlays/draw.test.ts` that revision 0 deleted against
  this rule**: the pins-master gate, the per-type gating test, the glyph-centring test, the
  hit-kind test and the circumradius test. Each is kept and loses only its signal arm. In the
  gating test that means one `expect` changes its number (`moves` 1 to 0), because the one
  `moveTo` it counted was the signal arrow's (P27).
- **D-10. `headless-p13.mjs` and `headless-p15.mjs` are deleted, `headless-p9.mjs` is trimmed to its
  briefs half** (P15). Rejected: keeping p13 and p15 skipped, which is dead code.
  **Revision 1 makes the trim literal and adds one deletion**: the live-update block of
  `headless-p9.mjs` (`:115-119`) goes with the board block. It asserted that the dashboard text
  changes while live frames arrive, and the board was what changed. Whether the briefs half alone
  changes inside the wait is not measured (P28), and a gate that can fail on timing is worse than
  no gate. What is lost: p9 no longer shows that Intel reacts to a live frame. It never showed
  that for briefs in particular, since any change on the page satisfied it. Measured 2026-10-05:
  no vitest file pins the briefs reader's live path either (`git grep -l -E "MARKET_BRIEF|useBriefs" -- src`
  names no test under `features/intel` except `intelHistory.test.tsx`, which covers history). That
  gap is older than this plan and a new test for it is outside a removal; it is listed under OPEN
  for the redesign. Rejected: keeping the block and finding out at C9.
- **D-11. `isoToEpochSeconds` keeps its behaviour; its comments and its test example lose the
  signal wording** (P13). Rejected: removing the tz-less rule, an unmeasured behaviour change on
  every frame.
- **D-12. Phase 1 is cut from a `main` that holds the news merge** (P19). Its find texts for the
  shared files are checked by the orchestrating session before dispatch (step 1P). Rejected:
  landing the removal first, which breaks the script-applied find texts of a task that already has
  its go. **Met**: the worktree's base, `15ce7af2`, holds the merge (`0ee80444`), step 1P printed
  15 files, and revision 1 is the re-derivation it called for.
- **D-15 (revision 1). The implementer is `sonnet-implementer-high`, Sonnet 5.5 at high, through
  the Agent tool** (operator ruling 2026-10-05, in the brief). Cline's 30,000 ms limit no longer
  applies to it. The steps stay as literal as they were, and the whole-tree gates (`npx tsc -b`, a
  whole `npx vitest run`, `npx eslint .`, `npm run -s knip`, the headless scripts) stay with the
  orchestrating session, because the host is short of memory and two runs at once would starve it.
- **D-16 (revision 1). `'triangle'` stays in `MarkShape`; only `'capsule'` goes** (P23). The
  liquidity-migration marker in `engine/levelsOverlay.ts` uses it. This supersedes revision 0's
  B9 and its 1G item 8, which would have stopped on that caller. `overlays/hitIndex.test.ts` is
  not edited.
- **D-13. Review need check** (2026-09-23 rule): a review is needed once, on the whole branch before
  the merge, because the change reaches the running terminal and deletes about 240 tests. Scope: the
  files in "Steps" and their direct importers.
- **D-14. Worktree `D:\bs-worktrees\bs-signal-removal`, branch `terminal-signal-removal`.** On D:
  because C: is short of space. `frontend\node_modules` is a junction to the main tree's, made by
  the orchestrating session (`cmd /c mklink /J`) and removed with `cmd /c rmdir` before the worktree
  is removed.

## Steps

Line numbers are those of `15ce7af2` (the same in the worktree at `5f2533ac`) and are hints; the
anchor is the named symbol or the quoted text. Within one file, work from the bottom of the file
upward, so the hints above the edit stay true. Paths are relative to `frontend/src/` unless they
start with `frontend/` or `tasks/`. The implementer is `sonnet-implementer-high` (D-15) and runs
every command from `frontend/` in the worktree `D:\bs-worktrees\bs-signal-removal`. It runs the
file-scoped `npx vitest run <files>` and `git grep` commands each step names, and nothing wider:
`npx tsc -b`, the whole suite, eslint, knip and the headless scripts are the orchestrating
session's, run after each green commit. Rules for every green step:

- Delete a symbol with its doc comment. Remove an import only when your delete made it unused.
- Change no line of code that this plan doesn't name. If the orchestrating session's `npx tsc -b`
  names an error in a file this plan doesn't list, that is a STOP back to the planner, not a fix.
- A find text that does not match the file is a STOP: report the file and the text. Don't adapt it.
- A comment that still names a signal, a bias mark, a capsule, the board, or D482 after the delete is
  reworded by removing the clause that names it. Comment lines only; never a code line.
- In a test file, a deleted block is deleted whole, from the comment above it to its closing `});`.
- Commit messages: conventional prefix, lowercase summary of at most 50 characters after the prefix,
  body wrapped at 72, no em dash, no attribution footer.

### Step 0 (orchestrating session, before any delete): the card design reference

**DONE at `5f2533ac`** (P25). The text below is kept as the record of what was asked; C11 is still
the orchestrating session's to confirm against the pictures.

[change] In the worktree at its base, run `npm run headless:p9`, `npm run headless:p13` and
`npm run headless:p15`. Copy `frontend/.artifacts/p9-intel-{dark,light}.png`,
`p13-intel-{dark,light}.png` and `p15-intel-{dark,light}.png` into
`tasks/signal-card-reference-2026-10-04/`. Look at them and check these states are each visible in
at least one: a collapsed card; an expanded card with the Decision section; an expanded card with
the Placement section; a card in each status column of the board; a bias (episode emission) row;
the gated attempts table with one row expanded. For a state no picture shows, take one more
picture from the same dev server and add it. Write `README.md` there with: one line per state
naming its picture; the base sha as "the last commit on `main` that carries the source", with the
paths `frontend/src/features/intel/{SignalBoard,DecisionPanel,PlacementSection,GatedAttempts}.tsx`,
`signalCard.ts`, `decision.ts`, `placementPath.ts`, `intel.css` and `frontend/src/store/signals.ts`;
the command `git show <sha>:<path>`; and the Tower copy, `fd70f529:frontend/apps/tower/src/case/`.
Commit the folder alone: `docs(intel): keep the signal card design reference`.
-> verify: `git show --stat HEAD` lists only files under `tasks/signal-card-reference-2026-10-04/`;
C11 holds.

### Step 1P (orchestrating session): is the base the one this plan read?

**Run once against `c54a948f`; it printed 15 files, and revision 1 is the result.** It runs again,
against the new base, immediately before each phase is dispatched:

[change] none. Run, in the worktree: `git diff --stat 15ce7af2 HEAD -- frontend`.
-> verify: before Phase 1, empty output (measured 2026-10-05 at `5f2533ac`: empty). Before Phase 2
and Phase 3, the output names only files that the earlier phases of this plan list. Any other file
means something else landed on the branch: the phase goes back to the planner. The phases run in
order, 1 then 2 then 3; revision 0's "Phases 2 and 3 may be dispatched first" is withdrawn, because
step 2G now edits `overlays/draw.test.ts` as Phase 1 leaves it.

### Phase 1: the chart

**1R (red).** Tests only.

[change] `features/chart/OverlayPopover.test.tsx`: add inside `describe('OverlayPopover', ...)`,
after the test `'the News row starts on, has no gear, and writes its own field'` (199-210) and
before the `});` that closes the describe (211):

```tsx
  it('the pins gear offers no signal toggle and no bias toggle', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: /PINS settings$/ }));
    expect(screen.queryByLabelText('Signals')).toBeNull();
    expect(screen.queryByLabelText('Bias')).toBeNull();
    // The control: the gear did open, on the toggles that stay.
    for (const label of ['Absorption', 'Sweeps', 'Reactions']) {
      expect(screen.getByLabelText(label)).toBeInTheDocument();
    }
  });

  it('no overlay row or gear button names signals', () => {
    render(<OverlayPopover product="gc" />);
    expect(screen.queryAllByLabelText(/signal/i)).toEqual([]);
    expect(screen.getByLabelText('Event pins')).toBeInTheDocument();
  });
```

[change] `store/overlaySettings.test.ts`: add after the test
`'lets a stored top-level news win over the old gear key'` (231-240), inside the same describe:

```ts
  it('drops a stored signals key from the pins gear and keeps the rest of it', () => {
    const stored = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      pinsGear: { absorption: false, sweeps: true, reactions: true, signals: true, bias: true, sizeMode: 'static' },
    } as never);
    expect(Object.keys(stored.pinsGear)).not.toContain('signals');
    expect(stored.pinsGear.absorption).toBe(false);
    expect(stored.pinsGear.sizeMode).toBe('static');
  });
```

(Revision 0's literal carried `news: false` in the gear. On the new base a stored `pinsGear.news`
is the fallback for the top-level `news` field, which is not this test's subject, so it is left
out.)

-> verify: `npx vitest run src/features/chart/OverlayPopover.test.tsx src/store/overlaySettings.test.ts`
reports 3 failed, 65 passed (68; the base is 24 + 41). The failing assertions:
`queryByLabelText('Signals')` is not null; `queryAllByLabelText(/signal/i)` is not empty;
`Object.keys(...)` contains `'signals'`. Any other failure is a STOP. Commit:
`test(chart): pin the absence of signal and bias pins`.

**1G (green).** One commit: `feat(chart): remove signal and bias pins`.

1. `store/overlaySettings.ts`. In `interface PinsGear` delete the line `signals: boolean;` (102).
   In the defaults (188), delete `signals: true, ` from the `pinsGear: { ... }` literal and nothing
   else on the line. In `withOverlayDefaults` delete the line
   `signals: bool(pn.signals, d.pinsGear.signals),` (316). `bias` stays until 2G: its field with
   the two-line doc (103-105), `bias: false, ` in the defaults, and the rebuild line with its two
   comment lines (317-319) are not touched here.
2. `store/overlaySettings.test.ts`. In
   `'fills bias with false on a gear that predates it, without touching the stored cob'` (195-206)
   replace line 205,
   `expect(legacy.pinsGear.signals).toBe(false); // the rest of the stored gear is untouched`,
   with `expect(legacy.pinsGear.sizeMode).toBe('static'); // the rest of the stored gear is untouched`.
   If the stored literal of that test has no `sizeMode: 'static'`, STOP and report the literal. The
   stored-blob literals under `as never` at 201, 214, 226 and 237 keep their `signals`, `bias` and
   `news` keys: they are what an old browser holds.
3. `features/chart/OverlayPopover.tsx`. In `ROWS` (53), replace
   `label: 'Event + signal pins', title: 'EVENT + SIGNAL PINS'` with
   `label: 'Event pins', title: 'EVENT PINS'` (wording W1). In `case 'pinsGear'` delete the
   `<Check id="ping-sig" ... />` element (383-388), the two-line comment under it (389-390) and
   the `<Check id="ping-bias" ... />` element (391-396). The three checks above them and the size
   mode control below stay.
4. `features/chart/OverlayPopover.test.tsx`. Replace `'Event + signal pins'` with `'Event pins'`
   (two places, lines 26 and 46) and `'EVENT + SIGNAL PINS settings'` with `'EVENT PINS settings'`
   (one place, line 187). In `'the pins gear carries only toggles that draw on the chart'`
   (182-197): the comment above the test loses its last sentence, so its third line ends at
   "outlives the fix." (delete ": L3 step 10 turns four into five (plan section 8.2 item 8)" and
   close with a full stop); `toHaveLength(5)` becomes `toHaveLength(3)`; the three-line comment
   that starts `// Bias is back` becomes the one line
   `// News is not here: it draws at a time rather than at a price and has its own master row.`;
   the label list becomes `['Absorption', 'Sweeps', 'Reactions']`. The line
   `expect(screen.queryByLabelText('News')).toBeNull();` stays. The test
   `'the News row starts on, has no gear, and writes its own field'` is not edited.
5. `features/chart/overlays/data.ts`. Delete `interface SignalPinLive` (118-127),
   `interface BiasPinLive` (129-150) and `type BiasGroup` (152-162), each with its doc comment; the
   `signals` and `bias` members of `OverlayLiveData` (236-237); and their two lines in the create
   function (262-263) and in the reset function (286-287). In the `NewsPinLive` doc (166-167),
   "Like a bias mark it is drawn at a time and never at a price, because a release is context and
   not a tradeable call." becomes "Drawn at a time and never at a price, because a release is
   context and not a tradeable call." `cobSignalFloor` and `signal_block_min_size` stay.
6. `features/chart/engine/types.ts`. Delete `BiasGroup,` (13) and `SignalPinLive,` (18) from the
   import. In the `MarkHit` union (259-276) delete the `signal` member (264), the comment lines
   265-270, and the `bias` member with its `under?: NewsGroup` (271). The two-line comment at
   272-273 above the `news` member becomes
   `// A group because releases cluster on the half hour and the axis is bar-quantised, so one`
   `// bar can hold a print and the headline about it.`
7. `features/chart/overlays/pins.ts`:
   - Replace the header comment (lines 1-16) with:
     ```ts
     /**
      * Event pins overlay (§5 P4b "Pins"). A registered draw fn in the engine's SINGLE
      * post-price pass (D22 seam: a second synced canvas is FORBIDDEN). Glyph map LOCKED:
      * absorption = square, sweep = diamond, level reaction = flag-triangle (`var(--warn)`).
      * Absorption and sweep are side-colored and D10-sizable by volume; reactions have no
      * wire volume, so their size is static. Every drawn pin pushes one entry into the
      * frame's hit index, which is what the hover card reads (MH1b, D453).
      *
      * D10 is computed IN-PASS from the visible slice (`dc.vb`); zero React/pixel state.
      */
     ```
   - Imports from `./data`: delete `BiasGroup,`, `BiasPinLive,`, `SignalPinLive,`.
   - `interface PinsState` (33-43): delete `signals` (37), the comment above `bias` (38), and
     `bias` (39). The comment above `news` (40) becomes
     `/** A time and never a price: a release is context, not a level. */`.
   - Keep line 45, `const STATIC_PX = 8;`. Replace everything after it, from the comment that
     starts `/** The bias capsule, 18 x 13` (46) through the line
     `const NEWS_HOVER_RULE_ALPHA = 0.35;` (111), with the block below. It keeps every news value,
     drops `BIAS_W`, `BIAS_H`, `BIAS_CLUSTER_PX`, `BIAS_TERMINUS`, `NEWS_LIP` and
     `NEWS_COVERED_PX`, and renames the five borrowed constants (D-8). `BAND_ROW.height` is the
     literal 13 that `BIAS_H` was. `NEWS_NOPRINT_GRACE_MIN` (115) and everything below it down to
     `makePinsOverlay` stay as they are.
     ```ts
     /**
      * The news tablet's row within the bottom axis band: under the axis line, over the 3px
      * ticks (F17). Exported for the collision arm in `ChartEngine.test.ts`, the only place
      * this row and the crosshair chip's `TIME_CHIP_ROW` are visible at the same time.
      */
     export const BAND_ROW = { offset: 1, height: 13 } as const;
     /** The hit centre every mark in the band pushes, whatever its own drawn centre. */
     function bandHitY(H: number, padB: number): number {
       return H - padB + BAND_ROW.offset + BAND_ROW.height / 2;
     }
     /** The ground of a tablet that has not printed, behind its outline. */
     const NEWS_GROUND_ALPHA = 0.25;
     /** The root stub at rest: 1px dotted, 18px, rising out of the band. */
     const NEWS_STUB = 18;
     const NEWS_DASH = [1, 2];
     /** Alpha for a tablet whose release never printed. */
     const NEWS_NOPRINT_ALPHA = 0.35;

     /** The news tablet, 11 x 15 in the axis band, taller than wide. */
     export const NEWS_W = 11;
     export const NEWS_H = 15;
     /** The lesser mark's height, for a Medium release: about half a tablet and bottom-aligned
      *  with it, so it stays inside the band's row and never rises into the plot. */
     const NEWS_H_LESSER = 8;
     /** How far the tablet rises above the band's top edge. The 2px that protrude into the
      *  plot are the pinned-to-the-axis cue. */
     const NEWS_RISE = 2;
     /** How near two tablets may sit before they are one mark: the tablet's own width, so
      *  the test is exactly whether they overlap. */
     const NEWS_CLUSTER_PX = NEWS_W;
     const NEWS_RADIUS = 2;
     const NEWS_GLYPH_PX = 9;
     /** The extended hover rule's alpha, which keeps a rule over live candles from reading
      *  as a level. The engine has one post-price pass (D22), so it cannot draw under them. */
     const NEWS_HOVER_RULE_ALPHA = 0.35;
     ```
   - In `makePinsOverlay` (145-174), replace the body of `draw(dc)`, from
     `const { absorption, sweeps, reactions, signals, bias, news, gear } = getState();` (148)
     through `if (capsules !== null) drawBiasPins(dc, capsules, covered);` (171), with:
     ```ts
           const { absorption, sweeps, reactions, news, gear } = getState();
           // The pins master gates the price pins. News has its own master, so the tablets
           // draw with this one off.
           if (dc.ov.pins) {
             if (gear.absorption) drawEventPins(dc, absorption, gear.sizeMode, 'absorption');
             if (gear.sweeps) drawEventPins(dc, sweeps, gear.sizeMode, 'sweep');
             if (gear.reactions) drawReactionPins(dc, reactions);
           }
           // News is the one mark drawn outside the price field, in the axis band.
           if (dc.ov.news) drawNewsPins(dc, newsGroups(dc.vb, dc.i2x, news, dc.lastTs));
     ```
     (Revision 0's block gated news on `gear.news`. That key is gone; the master is `dc.ov.news`.)
   - Delete, each with its doc comment, one contiguous run from the doc comment that starts
     `/** signal — direction arrow` (252) through the closing brace of `drawBiasChevron` (484):
     `drawSignalPins`, `capsulePath`, `drawBiasPins`, `biasGroups`, `trailingSeq`,
     `compareCodesNewestFirst`, `drawBiasChevron`. The next thing in the file is then the doc
     comment of `tabletPath`. Delete `coveredGroups` with its doc comment (619-643).
   - `tabletPath` (486-505): replace its three-line doc comment with
     ```ts
     /** The rounded rect, built from lines and arcs rather than `roundRect`: one path serves
      *  fill and stroke, and the corners are the ones the `tablet` circumradius is derived from. */
     ```
     The function body is not edited.
   - `drawNewsPins` (507-617): replace the whole function, doc comment included, with the text
     below. Against the base it removes the `covered` parameter, `hidden` and its six reads, the
     lip clip and the early `continue` for a covered lesser mark, applies the five renames, and
     reads `BAND_ROW.height` where it read `BIAS_H`. Every other line is the base's line; the
     glyph, badge and hit blocks are the base's, dedented two spaces because the `if (!hidden) {`
     around them is gone.
     ```ts
     /**
      * The news mark: a tablet in the time-axis band carrying the lead release's currency.
      *
      * Drawn at a time and never at a price: a release is context for what the book then
      * does, not a level to trade off. It is never given the accent colour either, which is
      * this palette's actionable.
      */
     function drawNewsPins(dc: DrawContext, tablets: Map<number, NewsGroup>): void {
       const { ctx: x, colors: C, H, padB, padT, i2x, mix, pushHit } = dc;
       // One clock read per frame, so every mark in the pass agrees about the grace boundary.
       const nowS = Date.now() / 1000;
       const hovered = getHoveredMark();
       for (const [idx, group] of tablets) {
         const p = group[0];
         const X = i2x(idx);
         // Medium sorts last (`newsKindRank`), so a Medium lead means a bar of Medium only.
         const lesser = p.medium === true;
         const h = lesser ? NEWS_H_LESSER : NEWS_H;
         const top = lesser
           ? H - padB + BAND_ROW.offset + BAND_ROW.height - h
           : H - padB + BAND_ROW.offset - NEWS_RISE;
         const cy = top + NEWS_H / 2;
         const state = newsStateAt(p, nowS);
         // The LEAD's key, which is the row the card prints. Matching a member would raise a
         // rule for a release the card says nothing about.
         const isHovered = p.key === hovered;
         // First, so the tablet sits over its own root. The dash is saved and restored around
         // or it would dot every overlay drawing after this pass.
         // The lesser mark has no root at rest. The hover rule is an affordance and stays.
         if (!lesser || isHovered) {
           x.save();
           x.setLineDash(NEWS_DASH);
           // The rule is an interaction affordance rather than part of the mark, so DECIDED 6's
           // alpha stands whatever the state. The stub IS the root, so it dims with the tablet.
           if (state === 'noprint' && !isHovered) x.globalAlpha = NEWS_NOPRINT_ALPHA;
           x.beginPath();
           x.moveTo(X, top - 1);
           x.lineTo(X, isHovered ? padT : top - 1 - NEWS_STUB);
           x.strokeStyle = isHovered ? mix(C.mid, NEWS_HOVER_RULE_ALPHA) : C.mid;
           x.lineWidth = 1;
           x.stroke();
           x.restore();
         }
         // Saved and restored around the rest of the mark, so the shared pass gets alpha 1 back.
         if (state === 'noprint') {
           x.save();
           x.globalAlpha = NEWS_NOPRINT_ALPHA;
         }
         // One path for both, because a second `tabletPath` would draw the corners twice and
         // the outline is the same shape as the ground.
         tabletPath(x, X, top, h);
         x.fillStyle = state === 'released' ? C.mid : mix(C.mid, NEWS_GROUND_ALPHA);
         x.fill();
         x.strokeStyle = C.mid;
         x.lineWidth = 1;
         x.stroke();
         const glyph = lesser ? null : newsGlyph(p);
         if (glyph !== null) {
           // Knocked out of a solid tablet, drawn in the ink of a hollow one.
           x.fillStyle = state === 'released' ? C.bg : C.mid;
           x.font = `${NEWS_GLYPH_PX}px ui-monospace, monospace`;
           x.textAlign = 'center';
           // A third of the size below the centre, which is where an alphabetic baseline puts
           // a cap-height glyph's middle. `textBaseline` is left alone: nothing else in this
           // pass sets it, so changing it here would leak into every text drawn after.
           x.fillText(glyph, X, cy + NEWS_GLYPH_PX / 3);
         }
         if (group.length > 1) {
           // Outside the tablet, so it covers no glyph.
           x.fillStyle = C.mid;
           x.font = '8px ui-monospace, monospace';
           x.textAlign = 'left';
           x.fillText(`×${group.length}`, X + NEWS_W / 2 + 1, top + 4);
         }
         // Half-height and circumradius stated separately (D468): `placeCard` gaps the card
         // off the drawn `r`, and the tablet's corners escape that by 1.8px.
         pushHit?.({
           x: X,
           y: bandHitY(H, padB),
           r: NEWS_H / 2,
           hitR: circumradius('tablet', NEWS_H / 2),
           kind: 'news',
           mark: group,
         });
         if (state === 'noprint') x.restore();
       }
     }
     ```
     The block above is indented five spaces for this list; in the file the function starts at
     column 0, as it does today.
   - `newsGroups` (645-683 and below): replace the second paragraph of its doc comment (648-652,
     from "Two things happen here that `biasGroups` has no equivalent of." to "a trader wants
     most.") with
     ```ts
      * The order is econ first, then EARLIEST: the tablet renders the lead, and on a bar
      * holding a print and the headline about it the print is the news. And an event still in
      * the future is clamped onto the live bar rather than culled, because the payload carries
      * 24 hours ahead and the cull would drop exactly the mark a trader wants most.
     ```
     and, in the body comment at 679, "Then merged in screen space on `biasGroups`' rule,
     measured from the anchor" becomes "Then merged in screen space, measured from the anchor".
     No code line of `newsGroups` changes.
   - Then `git grep -n -i -E "bias|capsule|signal|covered|D482" -- src/features/chart/overlays/pins.ts`
     must print nothing. If it prints a comment line, reword that line by removing the clause; if
     it prints a code line, STOP.
8. `features/chart/overlays/hitIndex.ts` (D-16; this item supersedes revision 0's, which deleted
   `'triangle'` too). In `MarkShape` (17-24) delete the line `| 'capsule'` (23); `'triangle'` (21)
   stays. In `CIRCUMRADIUS` delete the `capsule` entry with the five comment lines above it
   (37-42); the `triangle` entry stays. The comment above the `tablet` entry (43-45) starts "The
   second aspect-dependent entry" and leans on the capsule's; replace those comment lines with
   ```ts
     // The one aspect-dependent entry: 11 x 15 over its half-height. The numbers are written
     // here and in `pins.ts`, which imports this file, so the contract arm in `draw.test.ts`
     // is what holds the two together.
   ```
   and leave the entry's own code line as it is. `overlays/hitIndex.test.ts` is not edited. Check:
   `git grep -n -E "'capsule'" -- src` prints only lines inside `overlays/draw.test.ts` blocks that
   item 14 deletes, and after item 14 it prints nothing.
9. `features/chart/markerCardContent.ts`. Delete the `BiasPinLive` import (10), the `earlier`
   helper with its doc comment (38-47), `case 'signal'` (157-169) and `case 'bias'` (170-217). In
   the comment at 246-247, "One line each, on the bias card's pattern." becomes "One line each."
   `parseRelease` and every other `case` stay. If `earlier` has a caller left after the two cases
   are gone, STOP.
10. `features/chart/MarkerInfoCard.tsx`. In `interface MarkerCardContent` delete the `note?` field
    with its two-line doc (33-35) and the `meter?` field with its three-line doc (36-39). Delete
    the `pct` helper with its doc (47-49). In `writeMarkerCard` delete the block
    `if (content.meter !== undefined) { ... }` (81-95) and the line
    `if (content.note !== undefined) body.append(el('div', 'note', content.note));` (107).
    `features/chart/chart.css`: delete the comment that starts `/* L3 step 11. The conviction
    against its gate` and the five rules under it whose selectors start `.mkcard .mk-meter`
    (447-477); the next rule, `.mkcard .body`, stays. Replace the two-line selector
    `.mkcard .t,` / `.mkcard .note {` (501-502) with the one line `.mkcard .t {`, leaving the
    rule body. Replace the comment at 419-420 with
    `/* A bound for the longest row; every other card shrinks to fit well inside this. */` and
    leave `max-width: 320px;` as it is. Check:
    `git grep -n -E "mk-meter|content\.(note|meter)|pct\(|\.mkcard \.note" -- src/features/chart/MarkerInfoCard.tsx src/features/chart/chart.css`
    prints nothing.
11. `features/chart/useMarkerInfo.ts`. Replace the two-line comment and the `hover(...)` line with:
    ```ts
          // The news tablet draws a full-height rule, keyed on the group LEAD, which is the
          // member the card prints.
          hover(hit.kind === 'news' ? hit.mark[0].key : null);
    ```
    `features/chart/hoveredMark.ts`: in the doc comment, "The bias mark the pointer is over, by its
    group lead's `code`" becomes "The news mark the pointer is over, by its group lead's `key`".
12. `features/chart/engine/ChartEngine.ts` (unchanged between the two bases). Delete `hitUnder`
    with its doc comment (126-131). In `samePublished` replace the two-line `return` (821-822),
    ```ts
        return p.x === h.x && p.y === h.y && p.kind === h.kind && sameMark(p.mark, h.mark)
          && sameMark(hitUnder(p), hitUnder(h));
    ```
    with the one line
    `return p.x === h.x && p.y === h.y && p.kind === h.kind && sameMark(p.mark, h.mark);`.
    Comments: line 57 "stacking the capsule and the chip (O3)" becomes "stacking the news tablet
    and the chip (O3)"; in the `TIME_CHIP_ROW` comment (64) "the bias capsule (`BIAS_ROW` in"
    becomes "the news tablet (`BAND_ROW` in"; in the `sameMark` doc (112-119) "The two band marks
    are the exception: their payload" becomes "The band mark is the exception: its payload". Lines
    160 and 619 use "signal" as the plain English word and stay.
13. `features/chart/useOverlayData.ts`. Delete: the `store/signals` import (22); the two signal
    type imports (55-56); the `bias` member of the probe type with its doc (105-108) and its value
    line (908); `pinSide` with its doc (208-220); `deriveSignalPins` with its doc (222-262); the
    `signals` and `bias` lines of the state handed to `makePinsOverlay` (425-426); the whole
    `syncSignals` block (496-535, from the comment that starts `// ── signal pins from the SHARED
    signal store` through the statement `const unsubSignals = useSignalStore.subscribe(syncSignals);`);
    and `unsubSignals();` in the cleanup (921). In the comment at 278-279, "Exported for the reason
    `deriveSignalPins` above is: the rule is then testable at itself rather than through the hook."
    becomes "Exported so the rule is testable at itself rather than through the hook." `sideBS`
    (204) has four callers that stay (674, 704, 716, 728), and `cobSignalFloor` (600) stays. Check:
    `git grep -n -E "bias|[sS]ignalPin|SignalCard|useSignalStore|getSignalsFor|syncSignals|unsubSignals|pinSide" -- src/features/chart/useOverlayData.ts`
    prints nothing.
14. Tests. Work each file from the bottom upward.
    - `overlays/draw.test.ts` (156 tests at the base, 99 after). **Delete these nine blocks whole
      (57 tests)**. Each range below already starts at the comment that belongs to its block,
      where it has one, and ends at the block's closing `});`. Delete the range and nothing
      above it: the two-line comment at 29-30 is shared with the tablet test under it and stays.
      If a helper declared inside a `describe` that stays has no reader left after these deletes,
      delete the helper too and name it in the report.
      `it('reaches the capsule corner from the half-height it is pushed at'` (31-33);
      `it('signal glyph: BUY → up-arrow (apex above), SELL → down-arrow (apex below)'` (403-428);
      `describe('INVALIDATED signal pins (D75)'` (430-472, 2 tests);
      `describe('bias marks (L3 section 4.2)'` (474-734, 19 tests);
      `it('draws under the bias capsule when both land on one bar'` (1084-1109);
      `describe('a tablet the capsule covers whole (D482)'` (1197-1368, 14 tests);
      `it('keeps an INVALIDATED signal hittable — D75 draws it, so it must be readable'` (2139-2152);
      `describe('bias capsules'` (2154-2301, 10 tests);
      `describe('a tablet and a capsule close enough to cover each other'` (2388-2541, 8 tests).
      **Keep and edit these five** (revision 0 deleted them; D-9):
      - `'ov.pins=false → nothing drawn'` (372-385): delete the two lines `signals: [],` and
        `bias: [],` (378-379). Nothing else.
      - `'absorption → square (rect), signal → arrow (triangle, no arc); per-type gating'`
        (387-401): replace the whole test with
        ```ts
          it('absorption → square (rect); per-type gating', () => {
            const s = spyCtx();
            makePinsOverlay(() => ({
              absorption: [{ ts: 150, price: 2650, side: 'B', volume: 100 }],
              sweeps: [{ ts: 250, price: 2651, side: 'S', volume: 20 }],
              reactions: [],
              news: [],
              gear: pinsGear({ sweeps: false, reactions: false }),
            })).draw(dc(s.ctx, { pins: true }));
            expect(s.rects).toBe(1); // one absorption square
            expect(s.arcs).toHaveLength(0); // no pin here is a circle
            expect(s.moves).toHaveLength(0); // the gated-off sweep draws no diamond
          });
        ```
        The sweep is there so the gate has something to hold back. `moves` was 1 for the signal
        arrow and is 0 now (P27). If this test fails, STOP and report the three recorded numbers;
        don't change an expectation.
      - `'centres the glyph in the tablet, not in the bias band below it'` (1111-1120): the title
        becomes `'centres the glyph in the tablet, not in the band row below it'`, and the
        three-line comment under it becomes
        `// The tablet rises above the band row, so the glyph is centred on the tablet's own box`
        `// and not on the row.` The four `expect` lines stay.
      - `'names each pin kind, so the card can tell an absorption from a sweep'` (2093-2105):
        delete the lines `signals: [...]` and `bias: [],` (2099-2100); in the `gear` literal (2102)
        delete `signals: true, ` and leave `bias: false`; the expected list (2104) becomes
        `['absorption', 'sweep', 'reaction']`.
      - `'declares a hit circumradius for every pin shape, not only the escaping ones'`
        (2113-2137): the same two deletes (2119-2120) and the same `gear` edit (2122); delete the
        line `expect(by.signal).toBeCloseTo(11.3137, 4);` (2127); the comment at 2125 becomes
        `// STATIC_PX is 8, so the square's corner is 8√2.`
      **Then, in what remains:**
      - Imports: line 15 becomes `import { NEWS_H, NEWS_W, makePinsOverlay } from './pins';` and
        line 18 becomes `import type { NewsPinLive } from './data';`. Line 19 (`PinsGear`) stays.
      - The `pinsGear` helper (361-369): delete `signals: true,` (365). `bias: false,` (366) stays
        until 2G.
      - Delete the pair `signals: [],` / `bias: [],` from every pins state literal that is left:
        in the `drawNews` helper (798-799) and near 2328-2329 and 2369-2370. After this,
        `git grep -n -E "signals:|bias:" -- src/features/chart/overlays/draw.test.ts` prints
        exactly three lines, each `bias: false` (the helper and the two `gear` literals).
      - Comments: the doc above the first describe (21-27) becomes
        ```ts
        /**
         * Council minor 9. `hitIndex.ts` states the tablet's circumradius as a ratio built from
         * its pixel dimensions, and it cannot import those: `pins.ts` imports IT, and the file is
         * deliberately generic over the wire types. So the same two numbers are written down
         * twice, and re-proportioning the mark leaves the picker covering the shape it used to
         * be, which is a hit area that no longer matches any drawn pixel.
         */
        ```
        In `spyCtx`, the three-line comment at 66-68 becomes
        `// The clip rect's own numbers. \`rects\` stays a count for the arms that only ask whether`
        `// one was drawn.` and, at 85-87, "separates the tether from the capsule outline drawn at
        the same x" becomes "separates the root stub from the tablet outline drawn at the same x"
        and "the tether does not dot" becomes "the stub does not dot". In the doc above
        `describe('news marks (news-mark plan A.0)'` (737-739), "so the bias band's top is 375"
        becomes "so the band row's top is 375" and "its bottom edge is 388, level with the
        capsule's." becomes "its bottom edge is 388, the row's own bottom." At 864-865 the comment
        becomes `// Gold is this palette's actionable and news is context.` At 901-903 delete the
        first sentence, so the comment starts "Neighbouring bars are 10px apart here".
      - Check: `git grep -n -i -E "capsule|signal|emission" -- src/features/chart/overlays/draw.test.ts`
        prints nothing, and the `bias` grep of the verify block prints the three lines above. A
        comment line either grep still prints is reworded by removing the clause; a code line is a
        STOP. No `expect` line of a news test is edited by this step.
    - `engine/ChartEngine.test.ts` (153 tests at the base, 149 after): delete the comment at
      2795-2798 and `describe('a release the capsule covers (F1, band-collision phase review)'`
      under it (2799-2872, 4 tests). Line 3: `BIAS_ROW` becomes `BAND_ROW`. In
      `describe('ChartEngine - the bottom band holds both rows (O3)'` (3334-3347),
      `rows(BIAS_ROW)` becomes `rows(BAND_ROW)`, the variable `capsule` becomes `tablet` wherever
      that test reads it, the title `'gives the capsule and the time chip disjoint rows inside the
      band'` becomes `'gives the news tablet and the time chip disjoint rows inside the band'`,
      and "bias capsule" in the doc above (3330) becomes "news tablet". `NewsGroup` and
      `NewsPinLive` are already imported (18). The two group tests are moved
      onto a news hit (arrange only; every `expect` line stays):
      in `'holds the card still while a producer rebuilds the group around it'` (2726-2744)
      replace the `member` literal and `group` with
      ```ts
          const member: NewsPinLive = { ts: 100, key: 'k-cpi', kind: 'econ', name: 'Core CPI m/m',
            country: 'USD', actual: '0.2%', forecast: '0.1%', previous: '0.1%' };
          const group = (): MarkHit => ({ x: 200, y: 150, r: 8, kind: 'news', mark: [member] });
      ```
      and in `'still republishes when the group changes, at the same length or a longer one'`
      replace `a`, `restated`, `later`, `at` and `older` with
      ```ts
          const a: NewsPinLive = { ts: 100, key: 'k-cpi', kind: 'econ', name: 'Core CPI m/m',
            country: 'USD', actual: null, forecast: '0.1%', previous: '0.1%' };
          const restated: NewsPinLive = { ...a, actual: '0.2%' };
          const later: NewsPinLive = { ...a, ts: 160, key: 'k-claims' };
          const at = (mark: readonly NewsPinLive[]): MarkHit =>
            ({ x: 200, y: 150, r: 8, kind: 'news', mark: mark as unknown as NewsGroup });
      ```
      and `const older: NewsPinLive = { ...a, ts: 40, key: 'k-older' };` (this test is at
      2746-2777; every `typeof a` in it stays as written). Reword the comments of
      those two tests and of `'republishes a single-row mark ...'` (2779): "capsule" to "tablet",
      "emission" to "release", "The two band groups are" to "The band group is". In the comment at
      537, "drew over the capsule again" becomes "drew over the tablet again". Check:
      `git grep -n -i -E "bias|capsule|emission|BIAS_ROW" -- src/features/chart/engine/ChartEngine.test.ts`
      prints nothing; a code line it prints is a STOP.
    - `useOverlayData.test.ts` (24 tests at the base, 16 after): line 2 becomes
      `import { applyNewsState, resolveVp } from './useOverlayData';`; delete line 4 (the
      `SignalCard` type import); delete one contiguous run, from the `/**` that opens the doc
      comment "L3 step 8. The routing that decides which chart surface a stored card reaches."
      (near 145), through the `EMISSION_NARRATIVE` constant with its own doc (153-160), to the
      closing `});` of
      `describe('deriveSignalPins — an emission is a separate surface, not a signal'` (162-276, 8
      tests). Check:
      `git grep -n -i -E "deriveSignalPins|SignalCard|emission" -- src/features/chart/useOverlayData.test.ts`
      prints nothing.
    - `markerCardContent.test.ts` (92 tests at the base, 66 after): delete the imports of
      `BiasPinLive` (14) and `SignalPinLive` (19); the `signal()` helper (80-83); `signal(), `
      from the list at line 124, which becomes
      `for (const hit of [largeTrade(), eventPin('absorption'), reaction()])`; the signal pins
      describe (189-221, 5 tests); the bias marks describe with the doc comment above it (223-448,
      21 tests); and the line `expect(c.meter).toBeUndefined();` (776) in
      `'labels an economic release by its own name and never by a direction'`, because the field
      it reads leaves the type in item 10. Check:
      `git grep -n -i -E "bias|signal|meter" -- src/features/chart/markerCardContent.test.ts`
      prints nothing, or comment lines only, which are reworded by removing the clause.
    - `useMarkerInfo.test.tsx` (23 tests at the base, 21 after; the file is unchanged between the
      bases): delete `biasHit` with its doc (48-63) and `BiasPinLive` from the import at line 19;
      in the doc of `newsHit` (65-66) remove the comparison with the bias helper, leaving what the
      helper builds; delete
      `'publishes the mark under the pointer and asks for one redraw'` (320-327) and
      `'carries the group LEAD, which is the reading the card prints'` (341-347) (their news twins stay). In
      the six other tests of `'the hover tether seam'`, `biasHit()` becomes `newsHit()`,
      `biasHit({ code: 'BIAS-2' })` becomes `newsHit({ key: 'NEWS-2' })`, and the expected
      `'BIAS-2'` becomes `'NEWS-2'`. Retitle `'publishes a news tablet too, since it draws the same full-height rule'`
      to `'publishes the news tablet under the pointer and asks for one redraw'` and
      `'... a mark that is not an emission'` to `'... a mark that is not a news tablet'`.
    - `MarkerInfoCard.test.tsx` (14 tests at the base, 12 after; unchanged between the bases):
      delete the three-line comment at 111-113 with `'adds the meter only when there is one'`
      (114-126), and `'adds the note line only when there is a note'` (128-135).
15. `components/KitchenSink.tsx:228`: `Event + signal pins` becomes `Event pins` (W1).
    `frontend/DESIGN.md:230`: delete the clause "and a signal pin takes its direction colour (plan
    P4b, Pins)" and close the sentence where it stood (W2).

-> verify, by the implementer, from `frontend/`:
`npx vitest run src/features/chart/OverlayPopover.test.tsx src/store/overlaySettings.test.ts` = 26 + 42 = 68 passed.
`npx vitest run src/features/chart/overlays/draw.test.ts` = 99 passed.
`npx vitest run src/features/chart/engine/ChartEngine.test.ts` = 149 passed.
`npx vitest run src/features/chart/useOverlayData.test.ts src/features/chart/markerCardContent.test.ts` = 16 + 66 = 82 passed.
`npx vitest run src/features/chart/useMarkerInfo.test.tsx src/features/chart/MarkerInfoCard.test.tsx src/features/chart/overlays/hitIndex.test.ts` = 21 + 12 + 14 = 47 passed.
`git grep -n -i -E "bias|capsule" -- src/features/chart ':!src/features/chart/OverlayPopover.test.tsx'`
prints exactly three lines, all in `overlays/draw.test.ts`, each holding `bias: false` in a
`PinsGear` literal. They leave in 2G with the type's field. The excluded test keeps the words in
its 1R absence pin.
`git grep -n -i signal -- src/features/chart ':!src/features/chart/OverlayPopover.test.tsx' | wc -l`
= 15: `engine/ChartEngine.ts` 2, `overlays/data.ts` 4, `useOverlayData.ts` 1,
`overlays/compose.test.ts` 2, `overlays/compose.ts` 1, `overlays/keyLevels.test.ts` 3,
`overlays/keyLevels.ts` 1, `ChartPage.tsx` 1. A sixteenth line is a miss; fewer is a deleted line
that should have stayed.
A news test in `draw.test.ts` that fails after these edits is a STOP, not an edit: the tablet must
draw what it drew.
-> verify, by the orchestrating session after the commit: `npx tsc -b` exits 0 with no output; the
whole suite gives the "after 1G" row of the test count table.

**What a trader sees change in Phase 1, and nothing else**: no signal arrow; no bias capsule; the
pins row reads "Event pins" and its gear has three checkboxes; a news tablet that a capsule used to
cover draws whole with its glyph, badge, root and hover; a Medium release that a capsule used to
hide draws its lesser mark.

### Phase 2: Intel

**2R (red).** Tests only.

[change] New file `features/intel/IntelPage.test.tsx`:

```tsx
import { describe, expect, it } from 'vitest';
import { createFakeDataSource, renderShell } from '../../test/shellHarness';
import { IntelPage } from './IntelPage';

function renderIntel() {
  return renderShell(<IntelPage />, {
    ds: createFakeDataSource(),
    product: { active: 'gc', section: 'intel' },
  });
}

describe('IntelPage carries briefs and nothing signal-related', () => {
  it('renders the briefs reader and no signal module', () => {
    const { container } = renderIntel();
    expect(container.querySelector('#m-briefs')).not.toBeNull();
    expect(container.querySelector('#m-signals')).toBeNull();
    expect(container.querySelector('#m-gated')).toBeNull();
  });

  it('keeps the brief chip on the strip and drops the two signal chips', () => {
    const { container } = renderIntel();
    const keys = [...container.querySelectorAll('.chip .k')].map((e) => e.textContent);
    expect(keys).toContain('LATEST BRIEF');
    expect(keys).not.toContain('ACTIVE');
    expect(keys).not.toContain('LAST OUTCOME');
  });
});
```

If `renderShell` rejects that options object, copy the call from `IntelPage.summary.test.tsx:50-53`.

[change] `store/overlaySettings.test.ts`: add after the test added in 1R:

```ts
  it('drops a stored bias key from the pins gear', () => {
    const stored = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      pinsGear: { absorption: true, sweeps: false, reactions: true, bias: true, sizeMode: 'relative' },
    } as never);
    expect(Object.keys(stored.pinsGear)).not.toContain('bias');
    expect(stored.pinsGear.sweeps).toBe(false);
  });
```

(Revision 0's test asserted `stored.pinsGear.news`, a field the news merge removed. The control
is now a stored `sweeps: false` that must survive the rebuild.)

-> verify: `npx vitest run src/features/intel/IntelPage.test.tsx src/store/overlaySettings.test.ts`
reports 3 failed, 42 passed (45: 2 new and 43). Failing assertions: `#m-signals` is not null;
`keys` contains `'ACTIVE'`; `Object.keys(...)` contains `'bias'`. Any other failure is a STOP.
Commit: `test(intel): pin an intel page with no signals`.

**2G (green).** One commit: `feat(intel): remove the signal board and its feed`.

1. `features/intel/IntelPage.tsx`: replace the whole file with:
   ```tsx
   /**
    * IntelPage (§5 P9): a sticky SummaryStrip (INTEL; the LATEST BRIEF chip and the
    * killzone) over BriefsReader (#m-briefs, span 12). No detail routes: the section IS
    * the detail. Remounted per product via `key`. A 1s clock advances the brief-age labels.
    */

   import { useEffect, useState } from 'react';
   import { Chip } from '../../components/Chip';
   import { SummaryStrip } from '../../components/SummaryStrip';
   import { marketStripProps, useMarketState } from '../../shell/useMarketState';
   import { KillzoneChip } from '../../shell/KillzoneChip';
   import { useProduct } from '../../products/productContext';
   import type { ProductId } from '../../products/registry';
   import { BriefsReader } from './BriefsReader';
   import { IntelTabs } from './specialists/IntelTabs';
   import { ageLabel } from './format';
   import { useBriefs } from './useBriefs';
   import './intel.css';
   import './specialists/specialists.css';

   function IntelDashboard({ product }: { product: ProductId }) {
     const briefs = useBriefs(product);

     const [nowMs, setNowMs] = useState(() => Date.now());
     useEffect(() => {
       const id = setInterval(() => setNowMs(Date.now()), 1000);
       return () => clearInterval(id);
     }, []);

     const latestBrief = briefs.list[0] ?? null;
     const latestBriefChip = latestBrief
       ? `${ageLabel(latestBrief.createdAt, nowMs)} · ${latestBrief.briefType}`
       : '—';

     const market = useMarketState();

     return (
       <section className="page">
         <div className="dash">
           <SummaryStrip title="INTEL" {...marketStripProps(market)}>
             <IntelTabs product={product} active="intel" />
             <Chip k="LATEST BRIEF" goto="m-briefs">
               {latestBriefChip}
             </Chip>
             <KillzoneChip key={product} />
           </SummaryStrip>
           <div className="grid">
             <BriefsReader briefs={briefs} nowMs={nowMs} />
           </div>
         </div>
       </section>
     );
   }

   export function IntelPage() {
     const { active } = useProduct();
     return <IntelDashboard key={active} product={active} />;
   }
   ```
2. `features/intel/BriefsReader.tsx`: `span={7}` becomes `span={12}`; in the doc comment "span 7"
   becomes "span 12".
3. Delete whole, under `features/intel/`: `SignalBoard.tsx`, `SignalBoard.test.tsx`,
   `SignalBoard.placement.test.tsx`, `SignalBoard.bias.test.tsx`, `SignalBoard.range.test.tsx`,
   `SignalBoard.decisionSource.test.tsx`, `SignalBoard.columnStatus.test.tsx`, `signalCard.ts`,
   `signalReducer.test.ts`, `useSignalFeed.ts`, `useSignalFeed.test.tsx`, `useSignalEvents.ts`,
   `useSignalRange.ts`, `useSignalRange.test.tsx`, `GatedAttempts.tsx`, `GatedAttempts.test.tsx`,
   `gatedAttempt.ts`, `gatedAttempt.test.ts`, `useGatedAttempts.ts`, `useGatedAttempts.test.tsx`,
   `DecisionPanel.tsx`, `decision.ts`, `decision.test.ts`, `PlacementSection.tsx`,
   `placementPath.ts`, `placementPath.test.ts`, `IntelPage.summary.test.tsx`,
   `intelRange.params.test.tsx`. Use `git rm`. That is 28 files, 16 of them tests; the names are
   those of `ls src/features/intel` at `15ce7af2`. Then `git rm src/store/signals.ts`. What is
   left in `features/intel/`: `BriefsReader.tsx`, `IntelPage.tsx`, `IntelPage.test.tsx`,
   `format.ts`, `intel.css`, `intelHistory.test.tsx`, `parseBrief.ts`, `parseBrief.test.ts`,
   `useBriefs.ts` and the `specialists/` folder. Any other file left, or a listed file missing,
   is a STOP.
4. `features/intel/intel.css`: delete lines 3-8 (`.badge.neut.muted`, `.sig-ok`, `.sig-bad` and the
   comment above them) and lines 39-185 (every rule after the `.md` rules: the `sig-`, `dec-`,
   `gated-` and `pl-` families). Lines 10-37 (`br-*`, `.md`) stay. Check with
   `git grep -n -E "\.(sig|dec|gated|pl)-" -- src/features/intel/intel.css` = 0 lines.
5. `features/intel/format.ts`: delete lines 1-11, which are the two-line comment, `DAY_FMT`, the
   blank line, `dayLabel` with its doc, and the blank line after it (P26). The file then starts at
   the doc comment of `ageLabel`, which stays whole.
6. `features/intel/intelHistory.test.tsx`: delete the `useSignalEvents` import and the three tests
   that name `signal_events` or `useSignalEvents` (lines 37-42, 54-57, 75-90). In the header comment
   replace "the two domains flipped to ISO cursors (`market_briefs` cursor `created_at`;
   `signal_events` cursor `timestamp`)" with "the `market_briefs` domain, whose cursor is
   `created_at` and is serialized as an ISO string", and drop `/normalize_signal_event_history`
   and "/ timeline". The three briefs tests stay.
7. `app/App.tsx`: delete the `useSignalFeed` import (line 10), the five-line comment and the
   `useSignalFeed(active, facts[active]?.root_symbol ?? null);` line, and the blank line after it.
   `const { active, facts } = useProduct();` becomes `const { active } = useProduct();`.
8. `app/sections.ts`, the `intel` entry: description becomes `'Briefs reader and the specialists cycle.'`
   and the chips become `['Market briefs (killzone / daily / weekly)', 'Specialist cycle']` (W3).
   `products/format.test.ts:80`: `// Same arm as SignalBoard.test.tsx:216. 1_789_000_000 is`
   becomes `// 1_789_000_000 is`.
9. `store/overlaySettings.ts` (line numbers of `15ce7af2`; 1G has moved each up by one or two):
   in `interface PinsGear` delete `bias: boolean;` with the two-line doc above it (103-105); in
   the defaults delete `bias: false, ` from the `pinsGear: { ... }` literal (188); in
   `withOverlayDefaults` delete the two comment lines and
   `bias: bool(pn.bias, d.pinsGear.bias),` under them (317-319). Revision 0 also reworded "Default
   ON, unlike bias" in a `news` doc; that text left with the news merge, so there is nothing to
   reword. Check: `git grep -n -i "bias" -- src/store/overlaySettings.ts` prints nothing.
   `store/overlaySettings.test.ts`: delete the test
   `'fills bias with false on a gear that predates it, without touching the stored cob'` whole. In
   `'fills news with TRUE on a blob that predates the row, without re-basing'` replace
   `expect(legacy.pinsGear.bias).toBe(true); // the rest of the stored gear is untouched` with
   `expect(legacy.pinsGear.sizeMode).toBe('static'); // the rest of the stored gear is untouched`.
   The stored-blob literals under `as never` keep their `bias` keys, and so do the 1R and 2R
   tests, which name the key they pin as absent.
10. `features/chart/overlays/draw.test.ts` (new in revision 1; revision 0 missed these): delete
    `bias: false,` from the `pinsGear` helper, and `, bias: false` from the two `gear` literals in
    `'names each pin kind, so the card can tell an absorption from a sweep'` and
    `'declares a hit circumradius for every pin shape, not only the escaping ones'`, so each reads
    `gear: { absorption: true, sweeps: true, reactions: true, sizeMode: 'static' },`. They are the
    three lines the 1G verify left. Check: `git grep -n -i "bias" -- src/features/chart ':!src/features/chart/OverlayPopover.test.tsx'`
    prints nothing.

-> verify, by the implementer:
`npx vitest run src/features/intel` passes, and its file list holds `IntelPage.test.tsx` (2 tests),
`intelHistory.test.tsx` (3 tests), `parseBrief.test.ts` and the `specialists/` tests only.
`npx vitest run src/store/overlaySettings.test.ts src/features/chart/OverlayPopover.test.tsx src/features/chart/overlays/draw.test.ts` = 42 + 26 + 99 = 167 passed.
`git grep -n -E "store/signals|useSignal|SignalBoard|GatedAttempts" -- src ':!src/services' | wc -l`
= 0. (Revision 0 ran this over all of `src` and expected 0. Measured at `15ce7af2`: four comment
lines under `src/services` match, at `mock/fixtures/events.ts:427`, `mock/history.ts:100,114` and
`ws/topics.ts:14`. They are Phase 3's, and C1 is the check that they left.)
-> verify, by the orchestrating session after the commit: `npx tsc -b` exits 0; the whole suite
gives the "after 2G" row.

### Phase 3: the wire layer

**3R (red).** Tests only.

[change] `services/ws/topics.test.ts`: add inside `describe('the active product topic set', ...)`:

```ts
  it('subscribes to no signal topic, on the base set or on any section', () => {
    const sections = ['chart', 'flow', 'orderflow', 'structure', 'options', 'intel'] as const;
    const all = [BASE_TOPICS, ...sections.map((s) => topicsForSection(s))].flat() as readonly string[];
    expect(all).not.toContain('SIGNAL_CREATED');
    expect(all).not.toContain('SIGNAL_UPDATED');
    // The control: the same sweep does see a topic that is subscribed.
    expect(all).toContain('MARKET_BRIEF');
  });
```

[change] `services/mock/fixtures/contract.test.ts`: add inside
`describe('contract enumerations match ws_contract.json', ...)`:

```ts
  it('the terminal declares no signal event', () => {
    expect(CONTRACT_EVENT_TYPES as readonly string[]).not.toContain('SIGNAL_CREATED');
    expect(CONTRACT_EVENT_TYPES as readonly string[]).not.toContain('SIGNAL_UPDATED');
  });

  it('the terminal declares no signal history domain', () => {
    expect(CONTRACT_HISTORY_DOMAINS as readonly string[]).not.toContain('signal_events');
    expect(CONTRACT_HISTORY_DOMAINS as readonly string[]).not.toContain('signal_attempts');
  });
```

-> verify: `npx vitest run src/services/ws/topics.test.ts src/services/mock/fixtures/contract.test.ts`
reports 3 failed, 81 passed (84). Commit: `test(ws): pin a terminal with no signal topics`.

**3G (green).** One commit: `feat(ws): drop signal topics, types and mocks`.

1. `frontend/contract/ws_contract.json`: add one top-level key after `"_comment"`, leaving every
   existing line as it is:
   ```json
   "terminal_unused": {
     "events": ["SIGNAL_CREATED", "SIGNAL_UPDATED"],
     "history": ["signal_events", "signal_attempts"]
   },
   ```
2. `services/mock/fixtures/contract.test.ts`. `interface Contract` gains
   `terminal_unused: { events: string[]; history: string[] };`. Replace the bodies of the two
   equality tests:
   ```ts
     it('event types plus the declared-unused ones equal the contract event keys', () => {
       const declared = [...CONTRACT_EVENT_TYPES, ...contract.terminal_unused.events];
       expect(new Set(declared)).toEqual(new Set(Object.keys(contract.events)));
       expect(declared).toHaveLength(Object.keys(contract.events).length);
     });
   ```
   ```ts
     it('history domains plus the declared-unused ones equal the contract history keys', () => {
       const declared = [...CONTRACT_HISTORY_DOMAINS, ...contract.terminal_unused.history];
       expect(new Set(declared)).toEqual(new Set(Object.keys(contract.history)));
       expect(declared).toHaveLength(Object.keys(contract.history).length);
     });
   ```
   The two fixture loops are not edited; they run over the terminal's own lists.
3. `types/events.ts` (the news merge changed one comment in it, at 544, and no line this item
   names): delete `'SIGNAL_CREATED',` and `'SIGNAL_UPDATED',` from the list (37-38), the
   interfaces `SignalCreatedEvent` and `SignalUpdatedEvent` with their doc comments (the two
   interfaces that start near 254), and their two `WireEventMap` lines (568-569). `signal_type`
   (300), `supported_signals` (339) and the lines at 401 and 403 are UOA vocabulary and stay.
   `types/history.ts`: delete `'signal_events',`, and the comment line plus `'signal_attempts',`.
4. `services/ws/topics.ts`: delete the two entries from `BASE_TOPICS` and replace its doc comment
   with `/** Base topics for the active product on every route. */`.
5. `services/mock/orchestrator.ts`: delete the two `SIGNAL_` entries of `SLOW_EVENTS`.
   `services/mock/fixtures/events.ts`: delete the import at line 14, `signal_events: 730` from
   `RETENTION_DAYS`, `buildSignalCreated`, `buildSignalUpdated` and their two lines in the builder
   map.
6. `services/mock/history.ts`: delete the imports at lines 12 and 22, the `signal_attempts` cursor
   entry, the two entries in the ISO list, the step entries at 176-177, the `signal_events` builder,
   the `signal_attempts` builder, and the outcome filter at 854-860; reword the doc comments at
   96-101 and 112-115. `signal_horizon` (line 357) belongs to another domain and stays.
7. `services/datasource/MockDataSource.ts`: delete the imports at lines 16, 17 and 21, the three
   signal action names (43-45), the comment at 182-183, the three `case` arms (210-216), and the
   methods `listSignalSessions`, `listSignals`, `getSignal`.
8. Delete whole: `services/mock/signalIds.ts`, `services/mock/placement.ts`,
   `services/mock/placement.coherence.test.ts`, `services/mock/emissionDecision.ts`.
9. `services/ws/protocol.ts`: in the doc comment of `isoToEpochSeconds`, replace the ten lines from
   "The signal serializers deliberately STRIP" through "(signal) ones. A non-date-time /
   unparseable string returns null." with:
   ```ts
    * A serializer that strips the `+00:00` suffix sends a tz-LESS ISO date-time that MEANS
    * UTC. `Date.parse` reads a no-offset date-TIME as LOCAL, skewing the epoch by the
    * machine's UTC offset. We append `Z` when the date-time carries NO tz designator, so
    * the epoch is tz-INDEPENDENT. A string that already carries `Z`/`±HH:MM` is parsed
    * untouched, so the rule is a no-op on zoned strings and a correction only on the
    * tz-less ones. A non-date-time / unparseable string returns null.
   ```
   `services/ws/protocol.test.ts`: `'SIGNAL_CREATED'` becomes `'DELTA'` (two places); the test title
   loses ", fixing signal frames"; the comment's first sentence becomes "A serializer that strips
   `+00:00` sends a tz-LESS ISO UTC string."; `'isoToEpochSeconds (shared signal + frame UTC rule)'`
   becomes `'isoToEpochSeconds (the frame UTC rule)'`. `services/ws/latestFrameCache.ts:19`: delete
   ` / SIGNAL_*` from the list in the comment.
10. `frontend/scripts/headless-p13.mjs` and `headless-p15.mjs`: delete. `frontend/package.json`:
    delete the `headless:p13` and `headless:p15` script lines. `frontend/scripts/headless-p9.mjs`
    (146 lines, unchanged between the bases; D-10), from the bottom upward: in the final log line
    (146) the message becomes
    `'\nP9 HEADLESS OK — briefs list+parse+lazy-load+fallback, INTEL strip; zero console errors; screenshots in .artifacts/'`
    (the em dash is the one already in the string); delete the live-update block (115-119, the
    comment, the two reads `t0` and `t1`, the wait between them and
    `check('dashboard updates live', t0 !== t1)`) with the blank line after it; delete the board
    block (94-113) with the blank line after it; in the chip list (67) replace
    `['LATEST BRIEF', 'ACTIVE', 'LAST OUTCOME', 'KZ']` with `['LATEST BRIEF', 'KZ']`; the comment
    on line 62 becomes `// briefs list + live events`; in the header comment (1-5) remove the
    words that name the signal board, so it names the briefs reader and the summary strip only. The briefs block (71-92) and the
    screenshots (121-126) stay as they are. Check:
    `git grep -n -i -E "signal|sig-|ACTIVE|OUTCOME" -- frontend/scripts/headless-p9.mjs` (from the
    worktree root) prints nothing. If a variable the deleted blocks declared is read by a line that
    stays, STOP. The implementer does not run the script; C9 is the orchestrating session's.

-> verify, by the implementer:
`npx vitest run src/services/ws/topics.test.ts src/services/mock/fixtures/contract.test.ts` = 10 + 70 passed.
`npx vitest run src/services/ws/protocol.test.ts src/services/datasource/MockDataSource.test.ts` = 35 + 14 passed.
C1 (from the worktree root) prints `0`. `git diff HEAD~1 -- frontend/contract/ws_contract.json`
shows added lines only.
-> verify, by the orchestrating session after the commit: `npx tsc -b` exits 0; the whole suite
gives the "after 3G" row; then the gates below.

### Gates for the orchestrating session, after each phase's green commit

`npx tsc -b`; `npx vitest run`; `npx eslint .`; `npm run -s knip`; after Phase 3 also C1, C2, C3,
C8 and C9, and `npm run headless:p12` (it reaches `#m-briefs` through the INTEL tab). Then
`python scripts/vale_changed.py` for the `README.md` of step 0.

### Test count before and after

| point | files | tests | change |
|---|---|---|---|
| base (`15ce7af2`; P16c) | 201 | 2758 | |
| after 1R | 201 | 2761 (3 failing) | +3 |
| after 1G | 201 | 2662 | -99: `draw.test` 57, `markerCardContent.test` 26, `useOverlayData.test` 8, `ChartEngine.test` 4, `useMarkerInfo.test` 2, `MarkerInfoCard.test` 2 |
| after 2R | 202 | 2665 (3 failing) | +3, one new file |
| after 2G | 186 | 2521 | -144: 16 files deleted whole (140), `intelHistory.test` 3, `overlaySettings.test` 1 |
| after 3R | 186 | 2524 (3 failing) | +3 |
| after 3G | 185 | 2516 | -8: `placement.coherence.test` 4 (file deleted), `contract.test` 4 generated cases |
| after the review fixes (`e5975cd9`; measured, D627) | 185 | 2517 | +1: `overlaySettings.test`, the current-version blob |

Net: 16 fewer files, 242 fewer tests. Revision 0's table ended at 185 files and 2497 tests on a
base of 2742; the base grew by 16 with the news merge, and 1G now deletes 57 tests of `draw.test`
where revision 0 deleted 60 of a smaller file (five tests it deleted are kept, D-9). The base row
is the orchestrating session's number (P16c); the deltas are this plan's, each from a per-file
count measured at `15ce7af2`. If the base run differs, every row moves by the same amount.

## Borderline items, for the operator

The operator went with my recommendations on B1 to B14 (recorded in the brief of revision 1). The
rows are left as they were, except the two marked **NEW**, where the code no longer fits what was
recommended. Those two are not settled by this plan; the steps follow the recommendation in the
NEW text, and the operator can overrule it before the go.

| # | item | recommendation |
|---|---|---|
| B1 | The killzone chip on the Intel strip | Stays. It reads `KILLZONE_UPDATE`, a session clock, and appears on other strips too. |
| B2 | The brief's own fields in the briefs reader (killzone, conviction, any directive the brief text carries) | Stay. They are the brief's content, not a signal the terminal tracks. |
| B3 | The specialists page (directive row, bias words in the cycle timeline) | Stays untouched. It shows what the specialists said, and the brief names it as what Intel keeps. Whether part 2 keeps it is part 2's question. |
| B4 | Card-level bias on the board, and the board's own bias switch | Go with the board. The `bias` key leaves the stored settings in Phase 2. |
| B5 | The chart's bias capsule covering a news tablet (the lip, the release printed on the bias card) | Goes with the capsule. Every tablet then draws whole and takes its own hover, which is what it does today wherever no capsule sits over it. **NEW, one added effect**: the news merge added a smaller mark for a Medium release, and under a capsule that mark drew nothing at all (`pins.ts:533`). With the capsule gone it draws, as it does everywhere else. The recommendation is the same one applied to a mark that did not exist when it was made; say so if a Medium release should stay hidden in some case. |
| B6 | The tz-less timestamp rule in `protocol.ts`, written for signal frames | Keep the behaviour, drop the signal wording (D-11). Removing it is a separate, unmeasured change. |
| B7 | `retention_days.signal_events` in the mock HELLO | Remove from the mock; nothing reads it. The real server still sends it and the terminal ignores it. |
| B8 | The marker card's `note` and `meter` slots and the `.mk-meter` styles | Remove. Only the signal and bias cards used them. If part 2 wants a meter, the design reference and git have it. |
| B9 | The `triangle` and `capsule` hit shapes | **NEW; the recommendation taken does not fit the code.** It was "Remove; only the signal arrow and the capsule used them." That is wrong for `triangle`: the stack and pull marker on the chart (`engine/levelsOverlay.ts:247`) uses it for its hover area, and it stays. Revised: remove `capsule` only, keep `triangle` (D-16, P23). Nothing a trader sees depends on the choice; removing `triangle` would break the hover on a mark that is not a signal. |
| B10 | `headless-p13` and `headless-p15` | Delete. `headless-p9` keeps its briefs half. |
| B11 | Comments in flow, structure and options code that mention the backend's signal trigger or a `signals/` module path | Stay. They describe the backend, which is unchanged. |
| B12 | The UOA "signal type" vocabulary on the options page | Stays. It is an options-flow classification, not a trading signal. Say so if you read it otherwise. |
| B13 | `terminal_unused` in the contract file | New, and it is a statement about the product ("the terminal does not consume signals"). Recommended as the only shape that keeps both contract tests honest without a backend edit. |
| B14 | The Intel entry in `sections.ts` (description and chips) | Reworded (W3). It renders nowhere today, so it is wording for a placeholder nobody sees. |

## Wording for the operator

| # | where | today | proposed |
|---|---|---|---|
| W1 | Overlay menu row, its gear title, and the dev-only kitchen sink | `Event + signal pins` / `EVENT + SIGNAL PINS` | `Event pins` / `EVENT PINS` |
| W2 | `frontend/DESIGN.md:230` | the sentence's last clause, "and a signal pin takes its direction colour (plan P4b, Pins)." | the clause is deleted |
| W3 | `sections.ts`, Intel (not rendered today) | "Briefs reader + signal lifecycle dashboard; signal pins overlay onto the chart." and four chips | "Briefs reader and the specialists cycle." with chips "Market briefs (killzone / daily / weekly)" and "Specialist cycle" |
| W4 | Intel strip | chips LATEST BRIEF, ACTIVE, LAST OUTCOME, killzone | LATEST BRIEF and killzone; nothing added |
| W5 | Intel grid | briefs, board, gated attempts | briefs at full width; no empty state, no placeholder |
| W6 | Pins gear | **NEW; both columns of revision 0 are stale.** Today, on the base: Absorption, Sweeps, Reactions, Signals, Bias, size mode. News is no longer in the gear; it is its own row, "News", in the overlay menu | Absorption, Sweeps, Reactions, size mode; no label changes. The News row is not touched |

The operator went with W1 to W6 as revision 0 had them. Compared with the menu as it is at
`15ce7af2` (`features/chart/OverlayPopover.tsx:53,55,365-396`):

- W1 still fits. The row still reads `Event + signal pins` / `EVENT + SIGNAL PINS`; the news merge
  added a separate `News` row and did not rename this one. `Event pins` / `EVENT PINS` is still the
  only new string a trader reads. Revision 0's sentence "If the news fix's P4 ships, it also
  touches this row" is superseded: it shipped, and it left this label alone.
- W6 is **NEW** because what the operator approved listed News inside the gear. The strings a
  trader reads in the gear after the removal are the same three labels and the size mode, so no
  new string appears; what differs from the approved row is only that News is not in the list.
- W2 to W5 name files the news merge did not touch, and are unchanged.

## Files shared with the two peer plans, and the order

| file | this plan | news marks fix | heatmap look |
|---|---|---|---|
| `features/chart/overlays/pins.ts` | 1G | P4, P5 | |
| `features/chart/overlays/data.ts` | 1G | P5 | |
| `features/chart/overlays/draw.test.ts` | 1G | P4, P5 | |
| `features/chart/engine/types.ts` | 1G | P5 | |
| `features/chart/engine/ChartEngine.ts` | 1G | | yes |
| `features/chart/engine/ChartEngine.test.ts` | 1G | P4 | yes |
| `features/chart/markerCardContent.ts` and its test | 1G | P5 | |
| `features/chart/useOverlayData.ts`, `useOverlayData.test.ts` | 1G | P4, P5 | |
| `features/chart/useOverlayData.hydrate.test.tsx` | not edited | P4 | |
| `features/chart/OverlayPopover.tsx` and its test | 1R, 1G | P4 | |
| `store/overlaySettings.ts` and its test | 1R, 1G, 2R, 2G | P4 | |
| `types/events.ts` | 3G | P5 (a comment) | |

**Revision 1**: the news fix is merged (`0ee80444`, P19) and is on this plan's base, so its column
above is history: nothing of it is still to land. Besides the files in the table it also changed
`features/chart/useOverlayData.hydrate.test.tsx`, which this plan does not edit. The heatmap row
stands as written; whether that plan has landed since is not measured here, and step 1P's diff is
what shows it before each phase.

Order: the news fix merges first (it has its go and is applied by script against the current text);
then step 1P; then this plan. The heatmap plan and this one touch different regions of
`ChartEngine.ts` (this plan: `hitUnder`, `samePublished`, three comments) and of its test, so either
order works, and the second to land rebases. `ChartPage.tsx`, `ChartController.ts` and
`features/heatmap/**` are not touched here.

## Risks and escalation

- **No high-risk surface.** Nothing here is on the live trading or emission path, a migration,
  concurrency, or stored production data. The server keeps publishing signals and Telegram keeps
  delivering them. The one stored thing is browser settings, covered by the two red tests and C10.
- **The base moved once and can move again** (P19, D-12). The news merge is on the base and this
  revision is written against it. Step 1P runs before each phase. A find text that doesn't match
  is a hard stop back to the planner, never the implementer's call.
- **A news tablet changes appearance.** The intended changes are two: a tablet a capsule used to
  cover draws whole, and a Medium release a capsule used to hide draws its lesser mark. A failing
  news test in `draw.test.ts` after 1G is a stop.
- **One expectation in a kept test changes its number** (`moves` 1 to 0 in the gating test, 1G
  item 14). It is read off the code (P27) and has not been run. If it fails, the implementer
  reports the recorded numbers and stops.
- **`drawNewsPins` is replaced whole** rather than edited line by line, because the edit removes a
  wrapper and dedents a block. The replacement was written from the function as read at
  `15ce7af2`; the news tests that remain in `draw.test.ts` are what show it draws the same
  pixels. This is the step the review of D-13 should read first.
- **`frontend/dist` is served live.** No step builds. The deploy is `scripts/deploy.ps1`, it is the
  orchestrating session's, and it waits for its own go.
- **Hard stops for the implementer**: a find text that does not match; a check grep that prints a
  code line; a caller of the `capsule` shape outside the deleted code; a red step that fails on an
  assertion other than the ones named; a green step whose file-scoped count differs from the one
  given; any test that was failing before its step.
- **The implementer and the gates** (D-15; this replaces revision 0's bullet on Cline's 30 s
  limit, which no longer applies). The implementer is `sonnet-implementer-high`, Sonnet 5.5 at
  high, through the Agent tool. It runs the file-scoped vitest and grep commands of its step.
  `npx tsc -b`, the whole `npx vitest run` (191 s at the base), eslint, knip, and the headless
  scripts are the orchestrating session's, one at a time, because the host is short of memory. So
  a type error the implementer's file-scoped tests can't see surfaces at the orchestrating
  session's tsc after the commit, and comes back as a fix on top, never as an amended commit.
- **Record.** No `Dnnn` is allocated here. Removing signals from the terminal changes what the
  trader sees; the decision is the operator's, already given, and its row in
  `docs/work-inventory.md` is the orchestrating session's to allocate at the merge.

## Working notes

### Revision 1 notes (measured 2026-10-05 in `D:\bs-worktrees\bs-signal-removal` at `15ce7af2`)

Appended as each lands. Where a note here disagrees with a note below it, this one replaces it.

- Base: `git -C D:/bs-worktrees/bs-signal-removal rev-parse HEAD` = `15ce7af2c2d1103047ac1a415108d493c5a14f1c`.
  `git diff --stat c54a948f 15ce7af2 -- frontend` = 15 files, +317 -85; four commits (`56cd22b5`,
  `67571c40`, `87dcbc3b`, `a0c75e79`).
- What the news merge did to the surfaces this plan edits:
  - `news` left `PinsGear` and became a top-level master, `ProductOverlaySettings.news`
    (`store/overlaySettings.ts:98-107,119-120,180`). `OVERLAY_SCHEMA_REV` went 1 to 2 (`:156`), so
    `OVERLAY_STORE_VERSION` is 5 (`:163`). `withOverlayDefaults` reads a stored `pinsGear.news` as
    the fallback for the new field (`:259`) and still rebuilds `pinsGear` field by field (`:312-321`).
  - The overlay menu has a ninth row, `{ key: 'news', label: 'News', title: 'NEWS' }`, with no
    gear (`OverlayPopover.tsx:55`). The pins gear has five checkboxes: Absorption, Sweeps,
    Reactions, Signals, Bias (`:365-396`). The pins row still reads `Event + signal pins` (`:53`).
  - `makePinsOverlay` no longer returns early on `!dc.ov.pins`. The pins master gates the price
    pins and the capsule; the tablets are gated by `dc.ov.news` alone (`pins.ts:148-171`).
  - A Medium release draws a lesser mark: `NEWS_H_LESSER = 8` (`pins.ts:92`), `NewsPinLive.medium`
    (`overlays/data.ts:185-187`), a fourth `NewsState`, `'unwatched'` (`pins.ts:117,128`),
    `tabletPath` takes a height (`:489`), and `drawNewsPins` reads `BIAS_H` directly at `:536`,
    which it did not before.
- **The stored settings, corrected (P8, P21, D-5).** The persist config is
  `{ name, version, migrate }` with no `merge` (`store/overlaySettings.ts:388-392`), so on a
  same-version rehydrate zustand's shallow merge installs the stored `byProduct` whole and
  `withOverlayDefaults` does not run. `overlaySettings.test.ts:302-303` says the same in the
  suite's own words ("seeding at the current version would skip it and assert nothing (the shallow
  merge would install the blob)"), and `OverlayPopover.test.tsx:128-131` pins the consequence for
  another field. So revision 0's P21 clause "the merge path already runs `withOverlayDefaults`" was
  wrong at both bases. `withOverlayDefaults` runs in three places: `migrate` on a version mismatch
  (`:347-359`), the store's initial state (`:329`), and the settings-sync server blob
  (`services/settingsSync.ts:134`). What that means for a browser:
  - a blob at version 4 or lower (a browser that never loaded the news build) is migrated, and the
    rebuild drops `signals` and `bias`;
  - a blob at version 5 (written by the base build) is installed as stored, and its
    `pinsGear.signals` and `pinsGear.bias` stay in memory and in storage as keys nothing reads.
  The readers of `pinsGear` outside the board are `OverlayPopover.tsx:365-402` by named key and
  `useOverlayData.ts:428`, which hands the gear to `pins.ts`, which reads named keys. Nothing
  iterates the gear. So the load is clean with no bump, and the stale keys are inert, not dropped.
- Per-file test counts at `15ce7af2`, by file-scoped `npx vitest run`: `draw.test` 156,
  `overlaySettings.test` 41, `OverlayPopover.test` 24, `hitIndex.test` 14.
- C1's grep at `15ce7af2` prints 761 lines in 64 files. C2's grep lists 100 files at both bases,
  the same 100 (`diff` of the two lists is empty).
- **Revision 0 deleted five tests in `overlays/draw.test.ts` that are not about a signal or a
  capsule**, against its own D-9 and the anti-goal on the tablet. Read at `15ce7af2`:
  `'ov.pins=false → nothing drawn'` (`:372`, an absorption pin under the pins master),
  `'absorption → square (rect), signal → arrow ...; per-type gating'` (`:387`),
  `'centres the glyph in the tablet, not in the bias band below it'` (`:1111`, news only),
  `'names each pin kind ...'` (`:2093`) and `'declares a hit circumradius for every pin shape ...'`
  (`:2113`). Revision 1 keeps all five and edits them (step 1G item 14).
- `PinsGear.bias` stays through Phase 1, so a `PinsGear`-typed literal in a test keeps
  `bias: false` until 2G. Revision 0's 2G did not list those literals.
- **The `'triangle'` hit shape has a caller that stays**: `engine/levelsOverlay.ts:247`
  (`circumradius('triangle', 5)`, hit kind `lqm`, the stack and pull marker), tested at
  `overlays/draw.test.ts:2564` and `overlays/hitIndex.test.ts:40`. Revision 0's B9 and 1G item 8
  would have stopped on it. Revision 1 deletes `'capsule'` only; `hitIndex.test.ts` is not edited.
  `hitIndex.ts` is unchanged between the bases, so this was true at `c54a948f` too.
- `overlays/draw.test.ts` at `15ce7af2`, blocks that GO (57 tests): it 31-33 (1); it 403-428 (1);
  describe `'INVALIDATED signal pins (D75)'` 430-472 (2); describe `'bias marks (L3 section 4.2)'`
  474-734 (19); it 1084-1109 (1); describe `'a tablet the capsule covers whole (D482)'` 1197-1368
  (14); it 2139-2152 (1); describe `'bias capsules'` 2154-2301 (10); describe
  `'a tablet and a capsule close enough to cover each other'` 2388-2541 (8). 156 - 57 = 99.
- All five constants D-8 renames still exist under their names (`pins.ts:57,69,71,72,84`). `BIAS_H`
  is a sixth read inside `drawNewsPins` (`:536`), and `hidden` is read at `:529,533,537,546,565,582,583`.
- `OverlayPopover.test.tsx`: the row test is now `'renders the nine master rows ...'`; the gear
  test opens `'EVENT + SIGNAL PINS settings'` once (`:187`) and expects 5 checkboxes; the News test
  is `'the News row starts on, has no gear, and writes its own field'` and no longer reads `bias`.
  `overlaySettings.test.ts`: revision 0's two anchors are gone; the tests there now are
  `'fills news with TRUE on a blob that predates the row, without re-basing'` (`:208`),
  `'carries a stored pinsGear.news of false over as the opt-out'` (`:221`) and
  `'lets a stored top-level news win over the old gear key'` (`:231`).
- W6's "today" column is stale (News left the gear) and B9 no longer fits the code: both are
  marked NEW in their tables.
- **The worktree's HEAD is `5f2533ac`, not `15ce7af2`.** The orchestrating session committed step 0
  there ("docs(intel): keep the signal card design reference", 16 files, all under
  `tasks/signal-card-reference-2026-10-04/`). `git diff --stat 15ce7af2 HEAD -- frontend` prints
  nothing, so every `frontend/` citation at `15ce7af2` holds at `5f2533ac`. `<base>` in C3 is
  `15ce7af2`.
- **C1 could never print 0 as revision 0 wrote it**, at either base. Four lines on surfaces this
  plan does not touch match `BIAS_`: `features/intel/specialists/specialistCycle.ts:218,232`
  (`BIAS_LINE_RE`, the specialists page) and `features/options/UoaBiasSplit.tsx:18,21`
  (`BIAS_WINDOW`, the UOA split). Revision 1 excludes the two files. With the two exclusions the
  grep prints **757 lines in 62 files** at `15ce7af2`.
- **C2's stay-list was short.** Revision 0 subtracted every file the plan edits, but seven edited
  files keep a legitimate "signal" after the edits: `features/chart/engine/ChartEngine.ts` (160,
  619, the plain English word), `features/chart/overlays/data.ts` (`cobSignalFloor`,
  `signal_block_min_size`: 220, 221, 254, 278), `features/chart/useOverlayData.ts` (600,
  `cobSignalFloor`), `types/events.ts` (300 `signal_type`, 339 `supported_signals`, 401, 403),
  `services/mock/fixtures/events.ts` (482, 500, 539, 540, 546, 667, 727, 921, 1146: UOA and COB
  vocabulary), `services/ws/protocol.test.ts` (251, a codec arm that names `'signal.new'`), and
  `services/mock/history.ts` (357 `signal_horizon`, 533, 534, 549 UOA `signal_type`). The 31
  untouched files still total 65 lines at `15ce7af2`.
- After 1G, `git grep -n -i signal -- src/features/chart ':!src/features/chart/OverlayPopover.test.tsx'`
  should print 15 lines: `ChartEngine.ts` 2, `overlays/data.ts` 4, `useOverlayData.ts` 1,
  `overlays/compose.test.ts` 2, `overlays/compose.ts` 1, `overlays/keyLevels.test.ts` 3,
  `overlays/keyLevels.ts` 1, `ChartPage.tsx` 1. The same grep for `bias|capsule` prints 3 lines
  after 1G, all `bias: false` in `PinsGear` literals of `overlays/draw.test.ts` (the helper near
  366 and the two literals near 2102 and 2122), and 0 after 2G.
- Per-file test counts at `15ce7af2` (file-scoped runs, all passing): `MarkerInfoCard.test` 14,
  `markerCardContent.test` 92, `contract.test` 72, `useMarkerInfo.test` 23, `MockDataSource.test`
  14, `ChartEngine.test` 153, `protocol.test` 35, `topics.test` 9, `useOverlayData.test` 24,
  `intelHistory.test` 6.
- `drawEventPins` draws the absorption square with `x.rect` (`pins.ts:203`) and the sweep diamond
  with `x.moveTo` (`:206`); the reaction flag uses `moveTo` (`:235,239`). So a draw with one
  absorption, sweeps and reactions gated off, and no signal records 1 rect, 0 arcs, and 0 moves.
  That is the expectation of the edited gating test in 1G; it is read off the code, not run.
- `markerCardContent.test.ts:776`, `expect(c.meter).toBeUndefined();`, sits in a news test that
  stays. It reads the `meter` field that 1G item 10 removes from the type, so the line goes.
- Revision 0's 2R settings test asserted `stored.pinsGear.news`, a field that no longer exists.
  Rewritten in step 2R.
- `frontend/scripts/headless-p9.mjs:115-119` checks that the dashboard text changes within its
  wait once live frames arrive. Not measured: whether the text still changes in that window when
  the board is gone (the brief-age label ticks each second, but its text changes only when a unit
  rolls over). Revision 1 deletes the block instead of gambling a gate on timing (D-10).

### Baselines at `15ce7af2` (revision 1)

Whole-tree gates, run by the orchestrating session and recorded in
`tasks/intel-redesign-2026-10-04.md` (not re-run here, P16c): `npx tsc -b` exit 0; `npx vitest run`
201 files, 2758 tests, 191 s; `npx eslint .` exit 1, 9 errors; `npm run -s knip` exit 1, 37 lines.

Per-file counts of the test files this plan EDITS, each from `npx vitest run <file>` in the
worktree on 2026-10-05, all passing (P16): `overlays/draw.test` 156, `engine/ChartEngine.test`
153, `markerCardContent.test` 92, `contract.test` 72, `overlaySettings.test` 41, `protocol.test`
35, `OverlayPopover.test` 24, `useOverlayData.test` 24, `useMarkerInfo.test` 23,
`MarkerInfoCard.test` 14, `hitIndex.test` 14 (not edited, run as a control),
`MockDataSource.test` 14, `topics.test` 9, `intelHistory.test` 6.
`useOverlayData.hydrate.test` is not edited by this plan and was not run.

Files DELETED whole are the 17 listed under "Baselines at `c54a948f`" below (144 tests). None of
them is among the 15 files the news merge changed, so their counts stand; they were not re-run.

### Test blocks that go or change, by file (line ranges at `15ce7af2`; revision 1)

This replaces the `c54a948f` list at the end of this file for every file named here.

- `overlays/draw.test.ts`. GO (57): it 31-33; it 403-428; describe 430-472 (2); describe 474-734
  (19); it 1084-1109; describe 1197-1368 (14); it 2139-2152; describe 2154-2301 (10); describe
  2388-2541 (8). KEPT AND EDITED: it 372-385, it 387-401, it 1111-1120, it 2093-2105, it
  2113-2137. Other lines edited: imports 15 and 18; helper 365 (and 366 in 2G); state literals
  798-799, 2328-2329, 2369-2370; comments 21-27, 66-68, 85-87, 737-739, 864-865, 901-903.
- `engine/ChartEngine.test.ts`. GO (4): comment 2795-2798 and describe 2799-2872. ARRANGE moved
  to a news hit: it 2726-2744, it 2746-2777. Renames and comments: import 3; 537; 2779; doc
  3325-3333; describe 3334-3347.
- `useOverlayData.test.ts`. GO (8): the run from the doc near 145 through describe 162-276.
  Imports 2 and 4.
- `markerCardContent.test.ts`. GO (26): describe 189-221 (5); doc and describe 223-448 (21). Also
  imports 14 and 19, helper 80-83, the list at 124, and the `meter` line at 776.
- `useMarkerInfo.test.tsx`. GO (2): it 320-327, it 341-347. `biasHit` 48-63; import 19; six tests
  of the hover seam moved to `newsHit`.
- `MarkerInfoCard.test.tsx`. GO (2): comment 111-113 with it 114-126; it 128-135.
- `OverlayPopover.test.tsx`. EDITED: 26, 46, the gear test 182-197. ADDED in 1R: two tests after
  199-210.
- `store/overlaySettings.test.ts`. EDITED in 1G: line 205. In 2G: it 195-206 GOES (1) and line
  218 is edited. ADDED: one test in 1R and one in 2R, after 231-240.
- `intelHistory.test.tsx` (unchanged between the bases): import 20, it 37-42, 54-57, 75-90 go (3).
- `services/mock/fixtures/contract.test.ts`: two tests added in 3R; the two equality tests
  rewritten in 3G; 4 generated cases leave with the four contract names.

### The stay-list at `15ce7af2` (revision 1)

The 31 untouched files are the ones listed under "The stay-list (measured 2026-10-04)" below;
re-measured 2026-10-05 in the worktree, the same grep less the files this plan deletes or edits
printed `31 files 65 lines`. To them C2 adds the seven edited files that keep a use of the word
for something else, named with their lines in the notes above: `features/chart/engine/ChartEngine.ts`,
`features/chart/overlays/data.ts`, `features/chart/useOverlayData.ts`, `types/events.ts`,
`services/mock/fixtures/events.ts`, `services/ws/protocol.test.ts`, `services/mock/history.ts`.
That is 38 files, plus the five absence-pin test files C2 names: 43 at most. A 44th is a miss.

All citations below this line are against `c54a948f`, except where a section says `15ce7af2`.

### The stay-list (measured 2026-10-04)

`git grep -n -i "signal" c54a948f -- frontend/src frontend/scripts`, less every file this plan
deletes or edits: 65 lines in 31 files. Read line by line; each is the UOA signal vocabulary
(`signal_type`, `supported_signals`), the COB signal floor, a comment citing a backend path
(`signals/regime_transitions.py`, `signals/bias_tracker`) or the backend signal trigger, or the
plain English word. The files, all under `frontend/`:
`src/features/options/` `optionsHistory.test.tsx`, `useOptionsLive.ts`, `OptionsModules.test.tsx`,
`optionsLogic.ts`, `optionsLogic.test.ts`, `modules/UoaFeedModule.tsx`, `UoaFeed.tsx`;
`src/features/flow/` `regimeTransition.ts`, `regimeTransition.test.ts`, `SviBody.tsx`, `axisR.ts`,
`axisR.test.ts`; `src/features/chart/` `overlays/keyLevels.ts`, `overlays/keyLevels.test.ts`,
`overlays/compose.ts`, `overlays/compose.test.ts`, `ChartPage.tsx`; `src/features/structure/`
`useStructureLive.ts`, `structureLogic.test.ts`, `modules/VolumeProfileModule.tsx`, `keyLevels.ts`;
`src/features/intel/specialists/` `CycleTimeline.tsx`, `specialistCycle.ts`;
`src/features/orderflow/tapeEvent.test.ts`; `src/services/ws/codec.test.ts`;
`src/services/mock/` `fixtures/degraded.ts`, `fixtures/regimeCoherence.test.ts`, `cobParity.test.ts`;
`src/types/guards.ts`; `src/theme/theme.ts`; `scripts/headless-p8.mjs`.
Also staying with one hit each after the edits: `src/services/mock/history.ts` (`signal_horizon`,
another domain's field).

### How the three surfaces hang together (measured 2026-10-04)

- One store, `frontend/src/store/signals.ts`, feeds both surfaces. Writer: `useSignalFeed`, mounted
  once in `app/App.tsx:43`. Readers: `IntelPage.tsx:50`, `SignalBoard.tsx:17`, and the chart through
  `useOverlayData.ts:22` (`getSignalsFor`, `useSignalStore.subscribe` at `:533`).
- The chart draws two marks off it: the signal arrow (`pins.ts:248 drawSignalPins`, hit kind
  `signal`) and the episode-emission capsule (`pins.ts:311 drawBiasPins`, hit kind `bias`).
  `deriveSignalPins` (`useOverlayData.ts:229`) splits the store's cards into the two.
- The capsule is entangled with the NEWS tablet, which stays: `coveredGroups` (`pins.ts:610`) makes
  a capsule cover a tablet, `drawNewsPins` (`pins.ts:505`) takes the covered set and draws a lip
  (`NEWS_LIP`, `hidden`), the capsule's hit carries the covered release as `under`
  (`engine/types.ts:269`, `ChartEngine.ts:129 hitUnder`), and the bias card prints it
  (`markerCardContent.ts:197`). The tablet also borrows capsule constants: `BIAS_ROW`, `BIAS_H`,
  `BIAS_DASH`, `BIAS_TETHER`, `BIAS_GROUND_ALPHA`, and the signal arrow's `INVALID_ALPHA`
  (`pins.ts:521,531,534,537,546,560`). `BIAS_ROW` is imported by `ChartEngine.test.ts:3`.
- `hoveredMark.ts` is shared by bias (`code`) and news (`key`): `useMarkerInfo.ts:66`.
- Only three files outside `features/intel` import from it: `app/App.tsx:10` (the feed),
  `app/DetailRoute.tsx:9` (SpecialistsPage, stays), `app/SectionRoute.tsx:11` (IntelPage, stays).
- Inside `features/intel`, nothing that stays imports anything that goes: `BriefsReader.tsx`
  imports only `./format` (`ageLabel`); `specialists/*` import nothing signal-related; `useBriefs.ts`
  and `parseBrief.ts` have no hit for `signal|emission|gated|placement` beyond one comment
  (`useBriefs.ts:102` "ungated"). `format.ts` `dayLabel` has one user, `GatedAttempts.tsx:22`
  (to confirm by grep before the delete); `ageLabel` stays.
- Topics: `SIGNAL_CREATED` and `SIGNAL_UPDATED` are in `BASE_TOPICS` (`services/ws/topics.ts:27-28`),
  so every route subscribes to them today.
- Stored settings: `pinsGear.signals` and `pinsGear.bias` (`store/overlaySettings.ts:102,105,187,312,315`).
  `withOverlayDefaults` rebuilds the gear field by field from a literal set, so a key it no longer
  lists is dropped wherever it runs (`:267-271` says so for the retired `vpGrey`). zustand runs
  `migrate` only on a version mismatch (`:160-165`).

### The two peer plans (read 2026-10-04)

- `tasks/news-marks-fix-plan-2026-10-04.md` (STATUS complete, CONTRACT unfrozen). P2, P3, P1 are
  backend only. P4 and P5 are gated on an operator ruling that has not been given (its OPEN 1), and
  they edit `pins.ts`, `store/overlaySettings.ts` (+test), `OverlayPopover.tsx` (+test),
  `overlays/draw.test.ts`, `useOverlayData.ts` (+2 tests), `engine/types.ts`, `overlays/data.ts`,
  `markerCardContent.ts` (+test), `engine/ChartEngine.test.ts`, `types/events.ts`. NM-17 names the
  row "Event + signal pins"; NM-18 bumps `OVERLAY_SCHEMA_REV` 1 to 2.
- `tasks/heatmap-look-plan-2026-10-04.md` (STATUS complete, CONTRACT unfrozen). Its steps edit
  `features/chart/engine/ChartEngine.ts` (+test), `ChartPage.tsx` (+settings test),
  `ChartController.ts` (+test), `features/heatmap/**`, `scripts/headless-heatmap.mjs`,
  `scripts/heatFixture.mjs`.

### WebSocket contract (measured 2026-10-04)

- Python side pins the contract's KEY SETS by equality, both ways:
  `tests/websocket/test_frontend_contract.py:221` `set(CONTRACT["events"]) == set(_serializer_event_payloads())`
  and `:391` `set(CONTRACT["history"]) == set(DOMAINS)`. So deleting `SIGNAL_CREATED`,
  `SIGNAL_UPDATED`, `signal_events` or `signal_attempts` from `frontend/contract/ws_contract.json`
  fails a Python test unless a Python test or `src/` is edited. Ruled out by the brief.
- Frontend side pins its own two lists to the same key sets by equality:
  `frontend/src/services/mock/fixtures/contract.test.ts:35-36` (events) and `:49-50` (history),
  then builds a mock fixture for every listed event (`:55-61`) and every listed history domain
  (`:73-83`).
- The Python tests read only `CONTRACT["ws_contract"]`, `["events"]`, `["history"]` (to verify per
  reader, see below); the file already carries an extra top-level key, `_comment` (`ws_contract.json:3`).
- Every other Python reader indexes a NAMED key and nothing iterates the top level:
  `test_history_api.py:129`, `test_history_pattern_episodes.py:145`,
  `test_history_regime_transitions.py:126,243`, `test_history_signal_attempts.py:147`
  (`["history"]["signal_attempts"]`, so that key must stay), `test_history_specialists.py:251,346,372,448`,
  `test_history_trades.py:210`, `test_new_events.py:36`. A new top-level key is invisible to all of them.
- `src/` does not read the file at runtime: the only `src/` hits for `ws_contract` are a HELLO field
  name and comments (`git grep -n ws_contract c54a948f -- src`).

### Working decisions, taken before the sections are written (2026-10-04)

These are locked for the plan unless a later measurement in this file overturns one; the Decisions
section (not written yet) carries the rationale and the rejected options.

- **Contract.** `events` and `history` in `ws_contract.json` are not touched. The JSON gains one
  top-level key naming the four keys the terminal does not consume. The frontend contract test
  asserts frontend list plus that key equals the contract's key set. No edit under `src/` or to a
  Python test. Not a blocker.
- **Stored settings.** No persist version bump. `signals` and `bias` leave `PinsGear`, its defaults
  and the field-by-field rebuild. A stale stored key is inert and is dropped the next time
  `withOverlayDefaults` runs. This also avoids colliding with the news plan's NM-18 schema bump.
- **Phases.** Three implementer phases: 1 chart, 2 Intel, 3 shared residue (store, feed, topics,
  typed events, mock, contract, headless scripts). **Corrected by D-2 and D-3**: the store, the feed
  and its `App.tsx` mount leave in Phase 2 with their last reader, and `PinsGear.bias` leaves in
  Phase 2 because the board reads it (`SignalBoard.tsx:353,393`). One pre-step belongs to the orchestrating
  session: the card-design reference. Three phases is inside this tier.
- **Order against the peer plans.** ~~The removal lands before the news plan's P4 and P5, which then
  get re-derived.~~ **WRONG as of 20:43Z, replaced by "The news branch is in flight" below**: the
  news fix got its go (`ab30b70a`) and is being applied, so the removal's chart phase goes after
  it. The heatmap plan shares `ChartEngine.ts` and its test.

### The news branch is in flight (measured 2026-10-04T20:43:18Z)

- `git rev-parse HEAD` = `ab30b70a` ("tasks: take the go for the news marks fix").
  `git log --oneline c54a948f..HEAD -- frontend | wc -l` = 0 and `git status --porcelain -- frontend | wc -l` = 0,
  so every `frontend/` citation at `c54a948f` still resolves on `main`.
- `git worktree list` shows `D:/bs-worktrees/bs-news-marks ab30b70a [news-marks-fix]`;
  `git log --oneline main..news-marks-fix` = 0 lines, so nothing is committed there yet.
- That plan's P4 and P5 rewrite the same regions this plan's Phase 1 deletes from: `makePinsOverlay`'s
  draw body, `drawNewsPins`, `PinsGear`, the popover rows, and the tests beside them. Its find texts
  are applied by script, so a removal that lands first breaks them. The removal has no go; the news
  fix has one. So Phase 1 is cut from a `main` that already holds the news merge (or a recorded
  decision that P4 and P5 were dropped), and its find texts for the shared files are checked against
  that base before dispatch. Phases 2 and 3 share one comment line with it (`types/events.ts`).

### Baselines at `c54a948f` (measured 2026-10-04, in `frontend/`)

**Superseded for every edited file by "Baselines at `15ce7af2` (revision 1)" above.** The list of
files deleted whole, at the end of this section, still holds.

| gate | result |
|---|---|
| `npx tsc -b` | exit 0, no output, 15 s warm |
| `npx vitest run` | 201 files passed, 2742 tests passed, 120 s |
| `npx eslint .` | exit 1, 9 errors, 0 warnings. Four are in files this plan deletes or trims: `MarkerInfoCard.test.tsx:103`, `SignalBoard.bias.test.tsx:125,136,137`, `useSignalRange.ts:117`. `MarkerInfoCard.test.tsx:103` is inside a test that stays, so expected after = 5 or 6; count, don't assume. |
| `npm run -s knip` | exit 1, 39 lines: 1 unused file, 26 unused exports, 7 unused exported types, 1 config hint. None is a file this plan deletes. |

Per-file test counts, files that are EDITED: `overlaySettings.test` 38, `markerCardContent.test` 90,
`draw.test` 147, `useOverlayData.hydrate.test` 54, `OverlayPopover.test` 24, `ChartEngine.test` 153,
`useOverlayData.test` 23, `useMarkerInfo.test` 23, `protocol.test` 35, `MarkerInfoCard.test` 14,
`hitIndex.test` 14, `contract.test` 72, `MockDataSource.test` 14, `topics.test` 9,
`intelHistory.test` 6.

Files DELETED whole (17 files, 144 tests): `features/intel/` `SignalBoard.test` 13,
`SignalBoard.placement.test` 14, `SignalBoard.bias.test` 16, `SignalBoard.range.test` 9,
`SignalBoard.decisionSource.test` 4, `SignalBoard.columnStatus.test` 3, `useSignalRange.test` 9,
`placementPath.test` 13, `signalReducer.test` 12, `useGatedAttempts.test` 7, `useSignalFeed.test` 9,
`GatedAttempts.test` 5, `decision.test` 12, `gatedAttempt.test` 6, `intelRange.params.test` 7,
`IntelPage.summary.test` 1; `services/mock/placement.coherence.test` 4.

### Import graph of what goes (measured 2026-10-04, `git show c54a948f:<path>` imports)

- `store/signals.ts` is imported by: `signalCard.ts`, `useSignalFeed.ts`, `useSignalRange.ts`,
  `PlacementSection.tsx`, `SignalBoard.tsx`, `IntelPage.tsx:21`, `useOverlayData.ts:22`, and three
  tests. So it can leave only after both the chart and Intel stop reading it.
- `gatedAttempt.test.ts` imports `services/mock/history`; `intelRange.params.test.tsx` imports
  `GatedAttempts`, `useGatedAttempts`, `useSignalEvents`. Both leave with Intel (Phase 2), before the
  mock loses its builders (Phase 3).
- `services/mock/placement.ts`, `emissionDecision.ts`, `signalIds.ts` are imported only by the mock
  (`fixtures/events.ts:14`, `history.ts:12,22`, `MockDataSource.ts:16,17,21`) and one test. Phase 3.
- `SignalBoard.tsx` imports `store/overlaySettings`; nothing in the chart imports from
  `features/intel`.

### The Tower copy (measured 2026-10-04)

`fd70f529` (`tower/integration`, `tower/u17`) carries `frontend/apps/tower/src/case/SignalBoard.tsx`
(435 lines), `DecisionPanel.tsx` (156), `PlacementSection.tsx` (159), `GatedAttempts.tsx` (132),
`case/intel.css`, and `frontend/packages/kit/src/signals/signalCard.ts`. On `main` the last commit
touching `features/intel/SignalBoard.tsx` is `770644f6`, and the last touching `features/intel` is
`313c98f3`. `frontend/.artifacts/` holds no signal-card picture.

### Test blocks that go, by file (line ranges at `c54a948f`)

**Superseded by "Test blocks that go or change, by file (line ranges at `15ce7af2`; revision 1)"
above.** Kept as the record of revision 0. Do not work from the ranges below.

- `overlays/draw.test.ts`: it 31-33; it 368-381, 383-397, 399-424; describe 429-468; describe
  477-730; it 1079-1104, 1106-1115; describe 1133-1266; it 1991-2003, 2011-2035, 2037-2050; describe
  2059-2199; describe 2283-2429. Mentions to reword: 859-869, 895-903, 937-948.
- `engine/ChartEngine.test.ts`: import line 3; it 2725-2743, 2745-2776, 2778-2792 (bias hits as
  arrange); describe 2798-2871; it 3337-3345.
- `useOverlayData.test.ts`: describe 162-276 (8 tests).
- `markerCardContent.test.ts`: describe 189-221 (5), describe 234-448.
- `useMarkerInfo.test.tsx`: `biasHit` 48-62; describe 319-427 uses bias hits.
- `MarkerInfoCard.test.tsx`: it 114-126 (meter), it 128-135 (note).
- `OverlayPopover.test.tsx`: it 17-40, 42-48, 184-196, 198-210 name the row or the two toggles.
- `overlaySettings.test.ts`: it 187-198, 200-214, 216-224.
- `intelHistory.test.tsx`: import line 20, it 37-42, 54-57, 75-90 go; 29-35, 46-52, 61-73 stay.

### Headless scripts (measured 2026-10-04)

- `frontend/scripts/headless-p9.mjs` (146 lines): briefs reader checks at `:71-92`, signal board
  checks at `:94-113`, live update at `:115-119`, screenshot `p9-intel-<theme>.png` at `:125`.
- `headless-p13.mjs` (139 lines) is wholly the Decision section and `#m-gated`.
  `headless-p15.mjs` (117 lines) is wholly the Placement section. Both wait on
  `#m-signals .sig-card` at `:61`, so both fail once the board is gone.
- `headless-p8.mjs:96` is the UOA `signal_type` vocabulary: not a trading signal, stays.
- The only references to p9, p13 and p15 outside the scripts themselves are
  `frontend/package.json:21,23,25`.

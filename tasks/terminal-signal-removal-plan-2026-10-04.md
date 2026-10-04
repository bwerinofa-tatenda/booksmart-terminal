# Terminal signal removal plan (part 1 of the Intel redesign)

```
STATUS: complete
LAST UPDATED: 2026-10-04T20:52:50Z (pasted). On disk: CONTRACT, Premises, Decisions, Steps (0, 1P, 1R, 1G, 2R, 2G, 3R, 3G, gates, test count), Borderline items, Wording for the operator, Files shared with the two peer plans, Risks and escalation, Working notes.
TOOLS: Bash answered 2026-10-04T20:52:50Z (`git rev-parse HEAD` = ff52c7f4454aef52f65d1a5879c2ea766a74dfa7). HEAD moved twice from c54a948f during the run; `git log --oneline c54a948f..HEAD -- frontend` = 0 lines and `git status --porcelain -- frontend` = 0 lines, so `frontend/` on `main` is unchanged since the brief's commit. PowerShell was not needed.
DECIDED: D-1 to D-14 under Decisions. In short: three phases (chart, Intel, wire layer), each red then green; the contract JSON gains `terminal_unused` and no Python file moves; no settings version bump; Intel in between is the briefs reader at full width; the card design is kept as pictures plus commit pointers under `tasks/signal-card-reference-2026-10-04/`; Phase 1 is cut from a `main` that holds the news merge.
OPEN:
1. Blocks the dispatch of Phase 1 only: the news marks fix (`news-marks-fix`, 12 commits at 20:52Z, unmerged) edits the files Phase 1 edits. Steps 1R and 1G are written against `c54a948f`; step 1P is the check, and if it prints anything, those two steps come back to the planner for a revision against the new base. Phases 0, 2 and 3 are not blocked.
2. For the operator, not blocking the plan: the wording W1 to W6 and the borderline items B1 to B14.
3. Not measured: whether the three headless pictures show every card state (step 0 checks it by eye and adds a picture where one is missing).
4. Nothing starts without the operator's go in words.
```

Brief: `tasks/intel-redesign-2026-10-04.md`, section "Planner brief". Tree read at `c54a948f`.

## CONTRACT

**FROZEN:** YYYY-MM-DD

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

- C1. `git grep -n -E "SIGNAL_CREATED|SIGNAL_UPDATED|signal_events|signal_attempts|useSignal|SignalBoard|SignalCard|signalCard|SignalPin|BiasPin|BiasGroup|BIAS_|GatedAttempt|gatedAttempt|DecisionPanel|PlacementSection|placementPath|emissionDecision|episodeEmission|drawBiasPins|drawSignalPins|store/signals|[lL]istSignal|[gG]etSignal|list_signal|get_signal|signalIds|capsule" -- frontend/src frontend/scripts ':!frontend/src/services/ws/topics.test.ts' ':!frontend/src/services/mock/fixtures/contract.test.ts' | wc -l`
  prints `0`. At `c54a948f` it prints `752` (64 files), so a zero is not an empty instrument. The
  two excluded files hold the absence pins of step 3R, which have to name what is absent.
- C2. `git grep -l -i "signal" -- frontend/src frontend/scripts` lists only files named in
  "The stay-list" under Working notes (31 files at `c54a948f`, plus `services/mock/history.ts`), and
  the five test files that pin the absence: `features/chart/OverlayPopover.test.tsx`,
  `store/overlaySettings.test.ts`, `features/intel/IntelPage.test.tsx`, `services/ws/topics.test.ts`,
  `services/mock/fixtures/contract.test.ts`.
- C3. `git diff <base>..HEAD --stat -- src tests config skills alembic services deploy` prints
  nothing, and `git diff <base>..HEAD -- frontend/contract/ws_contract.json` shows added lines only.
- C4. `npx tsc -b` exits 0.
- C5. `npx vitest run` exits 0 with the file and test counts in "Test count before and after".
- C6. `npx eslint .` reports no error in a file this plan touched, and at most the 9 it reports at
  the base.
- C7. `npm run -s knip` reports no item that the base run did not.
- C8. From the repo root, `PYTHONPATH=src python -m pytest tests/websocket -q` passes with the same
  count as at the base (`tests/websocket/test_frontend_contract.py` alone: 66 passed).
- C9. `npm run headless:p9` exits 0 and its two pictures show Intel with the briefs reader only.
- C10. A browser profile holding overlay settings written by the base build loads the chart with
  no console error; pinned in code by the two `withOverlayDefaults` tests of steps 1R and 2R.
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

## Premises

All rows dated 2026-10-04. `c54a948f:` paths resolve with `git show c54a948f:<path>`.

| # | claim | label | evidence |
|---|---|---|---|
| P1 | `frontend/` at `main` is identical to `c54a948f` | measured | `git log --oneline c54a948f..HEAD -- frontend \| wc -l` = 0; `git status --porcelain -- frontend \| wc -l` = 0 (HEAD `ab30b70a`, 20:43Z) |
| P2 | The Python contract test pins the JSON's `events` and `history` key sets by equality | mechanism | `tests/websocket/test_frontend_contract.py:221`, `:391` |
| P3 | No Python reader iterates the JSON's top level, so a new top-level key is invisible to them | measured | `git grep -n "CONTRACT\.\(keys\|items\|values\)\|for .* in CONTRACT\b\|set(CONTRACT)\|len(CONTRACT)" c54a948f -- tests` = 0 lines; the healthy case for a named-key reader is the hits listed under "WebSocket contract" in Working notes; `_comment` is already an extra top-level key (`ws_contract.json:3`) |
| P4 | `src/` does not read `ws_contract.json` at runtime | measured | `git grep -n ws_contract c54a948f -- src`: a HELLO field name and comments only |
| P5 | The frontend contract test pins its two lists to the same key sets by equality, then builds a mock for each | mechanism | `frontend/src/services/mock/fixtures/contract.test.ts:35-36,49-50,55-61,73-83` |
| P6 | Under `frontend/`, the JSON is read by `contract.test.ts` and `gatedAttempt.test.ts` only; the other hits are comments | measured | `git grep -ln "ws_contract.json" c54a948f -- frontend` = 6 files, read |
| P7 | The server sends a client only the topics it subscribed to | mechanism | `src/booksmart/websocket/server.py:877-885` (`_topics_allow`) |
| P8 | `withOverlayDefaults` rebuilds `pinsGear` field by field, so a stored key it no longer names is dropped | mechanism | `frontend/src/store/overlaySettings.ts:308-318` |
| P9 | The signal board reads and writes `pinsGear.bias`, so that key can't leave before the board does | mechanism | `c54a948f:frontend/src/features/intel/SignalBoard.tsx:353,393` |
| P10 | `store/signals.ts` has readers in both the chart and Intel, so it leaves with the second of them | measured | import list under "Import graph of what goes" in Working notes |
| P11 | Nothing in `features/chart` imports from `features/intel`, and nothing that stays in `features/intel` imports anything that goes | measured | same import list; `BriefsReader.tsx` imports only `./format` |
| P12 | The news tablet's draw code reads capsule state in exactly these places: the `covered` parameter, `hidden`, the lip clip, and five borrowed constants | mechanism | `c54a948f:frontend/src/features/chart/overlays/pins.ts:56,66,505-600` |
| P13 | `isoToEpochSeconds` applies to every frame, not to signal frames only | mechanism | `frontend/src/services/ws/protocol.ts:105-112` (no event type in the function) |
| P14 | The headless scripts start the Vite dev server and write only under `frontend/.artifacts/`, which is ignored | mechanism | `frontend/scripts/headless-p13.mjs:18,21-22,118`; `git check-ignore -v frontend/.artifacts/x.png` = `frontend/.gitignore:27` |
| P15 | `headless-p13.mjs` and `headless-p15.mjs` test only signal surfaces; `headless-p9.mjs` tests briefs and the board | mechanism | `headless-p13.mjs:61`, `headless-p15.mjs:61`, `headless-p9.mjs:71-92,94-113` |
| P16 | Baselines: tsc exit 0; vitest 201 files, 2742 tests; eslint 9 errors; knip 39 lines; Python contract file 66 passed | measured | "Baselines" under Working notes; `PYTHONPATH=src python -m pytest tests/websocket/test_frontend_contract.py -q` = `66 passed` |
| P17 | `fd70f529` carries a copy of the board, the two panels and the gated table under `frontend/apps/tower/src/case/` | measured | `git show fd70f529:frontend/apps/tower/src/case/SignalBoard.tsx \| wc -l` = 435, and the three siblings |
| P18 | 65 lines in 31 files use the word "signal" for something that is not a trading signal, and none of those files is edited by this plan | measured | the grep under "The stay-list" in Working notes |
| P19 | The news marks fix is in flight on `news-marks-fix`, unmerged, and its P4 and P5 edit the files Phase 1 edits | measured | `git worktree list`; `git log --oneline main..news-marks-fix \| wc -l` = 0 at 20:43Z and 12 at 20:52Z; that plan's step headings. Expires when the branch merges or is dropped: step 1P re-measures it |
| P20 | `sections.ts`'s Intel description and chips are rendered only by `PlaceholderSection`, which Intel does not use | mechanism | `c54a948f:frontend/src/app/SectionRoute.tsx:38-58` |
| P21 | Not bumping the store version is safe: zustand runs `migrate` only on a version mismatch, and the merge path already runs `withOverlayDefaults` | mechanism | `frontend/src/store/overlaySettings.ts:160-165,267-271` |
| P22 | A copy of the card source under a tracked folder is not needed to keep the design: every commit on `main` before the removal keeps it | mechanism | git history is append-only on `main`; `git log -1 --format=%h -- frontend/src/features/intel/SignalBoard.tsx` = `770644f6` |

Not measured, and it matters: whether the three existing headless pictures between them show every
card state. It is a check inside step 0, not a premise.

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
- **D-5. No settings version bump** (P8, P21). A stale `signals` or `bias` key in a stored gear is
  dropped by the rebuild. Rejected: a `migrate` step, which adds a code path for a key nothing reads
  and collides with the news plan's own version bump.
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
- **D-9. Tests that used a bias hit only to ARRANGE generic behaviour are moved onto a news hit;
  tests whose subject is the signal or bias mark are deleted.** The list is in "Test count".
  Rejected: deleting the generic ones too, which would unpin `sameMark` and the hover seam.
- **D-10. `headless-p13.mjs` and `headless-p15.mjs` are deleted, `headless-p9.mjs` is trimmed to its
  briefs half** (P15). Rejected: keeping p13 and p15 skipped, which is dead code.
- **D-11. `isoToEpochSeconds` keeps its behaviour; its comments and its test example lose the
  signal wording** (P13). Rejected: removing the tz-less rule, an unmeasured behaviour change on
  every frame.
- **D-12. Phase 1 is cut from a `main` that holds the news merge** (P19). Its find texts for the
  shared files are checked by the orchestrating session before dispatch (step 1P). Rejected:
  landing the removal first, which breaks the script-applied find texts of a task that already has
  its go.
- **D-13. Review need check** (2026-09-23 rule): a review is needed once, on the whole branch before
  the merge, because the change reaches the running terminal and deletes about 150 tests. Scope: the
  files in "Steps" and their direct importers.
- **D-14. Worktree `D:\bs-worktrees\bs-signal-removal`, branch `terminal-signal-removal`.** On D:
  because C: is short of space. `frontend\node_modules` is a junction to the main tree's, made by
  the orchestrating session (`cmd /c mklink /J`) and removed with `cmd /c rmdir` before the worktree
  is removed.

## Steps

Line numbers are those of `c54a948f` and are hints; the anchor is the named symbol or the quoted
text. Paths are relative to `frontend/src/` unless they start with `frontend/` or `tasks/`. The
implementer runs every command from `frontend/` in the worktree. Rules for every green step:

- Delete a symbol with its doc comment. Remove an import only when your delete made it unused.
- Change no line of code that this plan doesn't name. If `npx tsc -b` names an error in a file this
  plan doesn't list, STOP and report the file and the error; don't fix it.
- A comment that still names a signal, a bias mark, a capsule, the board, or D482 after the delete is
  reworded by removing the clause that names it. Comment lines only; never a code line.
- In a test file, a deleted block is deleted whole, from the comment above it to its closing `});`.
- Commit messages: conventional prefix, lowercase summary of at most 50 characters after the prefix,
  body wrapped at 72, no em dash, no attribution footer.

### Step 0 (orchestrating session, before any delete): the card design reference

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

[change] none. Run, in the worktree:
`git diff --stat c54a948f HEAD -- frontend/src/features/chart frontend/src/store/overlaySettings.ts frontend/src/store/overlaySettings.test.ts frontend/src/types/events.ts`.
-> verify: empty output means steps 1R and 1G apply as written. Any output means the news branch
(or another change) has landed in those files: Phase 1 goes back to the planner for a revision of
1R and 1G against the new base, and Phases 2 and 3 may be dispatched first, since they don't depend
on Phase 1 except for the `bias` key (step 2G, item 9, says what to do then).

### Phase 1: the chart

**1R (red).** Tests only.

[change] `features/chart/OverlayPopover.test.tsx`: add inside `describe('OverlayPopover', ...)`,
after the test `'the News toggle starts on and writes its own field'`:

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
`'honors a stored news of false rather than re-filling it from the default'`:

```ts
  it('drops a stored signals key from the pins gear and keeps the rest of it', () => {
    const stored = withOverlayDefaults({
      defaultsRev: OVERLAY_DEFAULTS_REV,
      pinsGear: { absorption: false, sweeps: true, reactions: true, signals: true, bias: true, news: false, sizeMode: 'static' },
    } as never);
    expect(Object.keys(stored.pinsGear)).not.toContain('signals');
    expect(stored.pinsGear.absorption).toBe(false);
    expect(stored.pinsGear.sizeMode).toBe('static');
  });
```

-> verify: `npx vitest run src/features/chart/OverlayPopover.test.tsx src/store/overlaySettings.test.ts`
reports 3 failed, 62 passed (65). The failing assertions: `queryByLabelText('Signals')` is not null;
`queryAllByLabelText(/signal/i)` is not empty; `Object.keys(...)` contains `'signals'`. Any other
failure is a STOP. Commit: `test(chart): pin the absence of signal and bias pins`.

**1G (green).** One commit: `feat(chart): remove signal and bias pins`.

1. `store/overlaySettings.ts`. In `interface PinsGear` delete the line `signals: boolean;`. In the
   defaults, replace `pinsGear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: true, sizeMode: 'relative' }`
   with the same text less `signals: true, `. In `withOverlayDefaults` delete the line
   `signals: bool(pn.signals, d.pinsGear.signals),`. `bias` stays until 2G.
2. `store/overlaySettings.test.ts`. In `'fills bias with false on a gear that predates it...'`
   replace `expect(legacy.pinsGear.signals).toBe(false); // the rest of the stored gear is untouched`
   with `expect(legacy.pinsGear.sizeMode).toBe('static'); // the rest of the stored gear is untouched`.
3. `features/chart/OverlayPopover.tsx`. In `ROWS`, replace `label: 'Event + signal pins', title: 'EVENT + SIGNAL PINS'`
   with `label: 'Event pins', title: 'EVENT PINS'` (wording W1). In `case 'pinsGear'` delete the
   `<Check id="ping-sig" ... />` element, the `{/* One switch, two surfaces: ... */}` comment and
   the `<Check id="ping-bias" ... />` element.
4. `features/chart/OverlayPopover.test.tsx`. Replace `'Event + signal pins'` with `'Event pins'`
   (two places) and `'EVENT + SIGNAL PINS settings'` with `'EVENT PINS settings'` (two places). In
   `'the pins gear carries only toggles that draw on the chart'` replace `toHaveLength(6)` with
   `toHaveLength(4)`, the label list with `['Absorption', 'Sweeps', 'Reactions', 'News']`, and the
   four-line comment that starts `// Bias is back` with
   `// News sits last because it is the only one drawn at a time rather than at a price.` In
   `'the News toggle starts on and writes its own field'` replace `{ news?: boolean; bias: boolean }`
   with `{ news?: boolean; reactions: boolean }` and
   `expect(gear.bias).toBe(false);` with `expect(gear.reactions).toBe(true);`.
5. `features/chart/overlays/data.ts`. Delete `interface SignalPinLive`, `interface BiasPinLive` and
   `type BiasGroup`; the `signals` and `bias` members of `OverlayLiveData`; and their two lines in
   the create function and in the reset function. Reword the `NewsPinLive` comment that starts
   "Like a bias mark".
6. `features/chart/engine/types.ts`. Delete the `BiasGroup` and `SignalPinLive` imports and the
   `signal` and `bias` members of the `MarkHit` union (the `bias` member carries `under?: NewsGroup`
   and a comment; both go). Reword "A group for the same reason bias is one".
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
   - `interface PinsState`: delete `signals`, the comment above `bias`, and `bias`.
   - Replace everything from the comment above `export const BIAS_W` through the line
     `const INVALID_ALPHA = 0.35;` (lines 46-84) with:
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
     ```
   - Replace lines 86-108 (from the comment above `export const NEWS_W` through
     `const NEWS_HOVER_RULE_ALPHA = 0.35;`) with:
     ```ts
     /** The news tablet, 11 x 15 in the axis band, taller than wide. */
     export const NEWS_W = 11;
     export const NEWS_H = 15;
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
   - In `makePinsOverlay`, replace from `const { absorption, sweeps, reactions, signals, bias, news, gear } = getState();`
     through `if (capsules !== null) drawBiasPins(dc, capsules, covered);` with:
     ```ts
           const { absorption, sweeps, reactions, news, gear } = getState();
           if (gear.absorption) drawEventPins(dc, absorption, gear.sizeMode, 'absorption');
           if (gear.sweeps) drawEventPins(dc, sweeps, gear.sizeMode, 'sweep');
           if (gear.reactions) drawReactionPins(dc, reactions);
           // News is the one mark drawn outside the price field, in the axis band.
           if (gear.news) drawNewsPins(dc, newsGroups(dc.vb, dc.i2x, news, dc.lastTs));
     ```
   - Delete, each with its doc comment (one contiguous run, lines 243-475): `drawSignalPins`,
     `capsulePath`, `drawBiasPins`, `biasGroups`, `trailingSeq`, `compareCodesNewestFirst`,
     `drawBiasChevron`. Delete `coveredGroups` (lines 602-626).
   - `tabletPath`: replace its doc comment with
     `/** The rounded rect, built from lines and arcs rather than \`roundRect\`: one path serves fill and stroke, and the corners are the ones the \`tablet\` circumradius is derived from. */`
     wrapped at the file's width.
   - `drawNewsPins`: the signature becomes
     `function drawNewsPins(dc: DrawContext, tablets: Map<number, NewsGroup>): void {`. In its doc
     comment replace "Drawn at a time and never at a price, like the bias capsule, and for a related
     reason:" with "Drawn at a time and never at a price:". In the body: delete the three-line
     comment above `const hidden` and the `const hidden = covered.has(group);` line; replace
     `(hidden ? NEWS_LIP : NEWS_RISE)` with `NEWS_RISE`; remove the `if (!hidden) {` line and its
     matching `}` in both places, keeping what is inside and dedenting it two spaces; delete the
     three-line comment that starts `// A covered tablet gets the lip`, the five-line
     `if (hidden) { ... x.clip(); }` block and the line `if (hidden) x.restore();`; delete the
     two-line comment that starts `// Everything below the lip`. Then rename inside the function:
     `BIAS_ROW` to `BAND_ROW`, `BIAS_DASH` to `NEWS_DASH`, `BIAS_TETHER` to `NEWS_STUB`,
     `BIAS_GROUND_ALPHA` to `NEWS_GROUND_ALPHA`, `INVALID_ALPHA` to `NEWS_NOPRINT_ALPHA` (two places).
   - Then `git grep -n -i -E "bias|capsule|signal|covered|D482" -- src/features/chart/overlays/pins.ts`
     must print nothing; reword any comment line it still prints.
8. `features/chart/overlays/hitIndex.ts`. First run
   `git grep -n -E "'triangle'|'capsule'" -- src/features/chart`; if a line outside `hitIndex.ts`
   and `hitIndex.test.ts` remains, STOP. Otherwise delete `'triangle'` and `'capsule'` from
   `MarkShape` and their two entries (with comments) from `CIRCUMRADIUS`, and reword the tablet
   entry's "The second aspect-dependent entry". In `overlays/hitIndex.test.ts`, in the test
   `'reaches the far corner of a square and of a flat-based triangle'`, delete the
   `circumradius('triangle', 8)` line and retitle it `'reaches the far corner of a square'`.
9. `features/chart/markerCardContent.ts`. Delete the `BiasPinLive` import, the `earlier` helper,
   `case 'signal'` and `case 'bias'`. Reword "on the bias card's pattern". `parseRelease` stays.
10. `features/chart/MarkerInfoCard.tsx`. Delete the `note?` and `meter?` fields of the content
    type with their comments, the `pct` helper, and the two JSX blocks that render the meter and
    the note. `features/chart/chart.css`: delete the `.mk-meter` rules (every selector that starts
    `.mk-meter`), remove `.mkcard .note` from the selector list it shares with `.mkcard .t`, and
    reword the comment that starts "The bias narrative".
11. `features/chart/useMarkerInfo.ts`. Replace the two-line comment and the `hover(...)` line with:
    ```ts
          // The news tablet draws a full-height rule, keyed on the group LEAD, which is the
          // member the card prints.
          hover(hit.kind === 'news' ? hit.mark[0].key : null);
    ```
    `features/chart/hoveredMark.ts`: in the doc comment, "The bias mark the pointer is over, by its
    group lead's `code`" becomes "The news mark the pointer is over, by its group lead's `key`".
12. `features/chart/engine/ChartEngine.ts`. Delete `hitUnder` with its comment. In `samePublished`
    replace the two-line `return` with
    `return p.x === h.x && p.y === h.y && p.kind === h.kind && sameMark(p.mark, h.mark);`. Comments:
    line 57 "stacking the capsule and the chip (O3)" becomes "stacking the news tablet and the chip
    (O3)"; in the `TIME_CHIP_ROW` comment "the bias capsule (`BIAS_ROW` in" becomes "the news tablet
    (`BAND_ROW` in"; in the `sameMark` comment "The two band marks are the exception: their payload"
    becomes "The band mark is the exception: its payload".
13. `features/chart/useOverlayData.ts`. Delete the `store/signals` import (line 22), the two
    signal types at lines 55-56, the `bias` member of `__overlayProbe` with its doc and its value,
    `pinSide`, `deriveSignalPins`, the `signals` and `bias` lines of the overlay state (423-424),
    the whole `syncSignals` block (from the comment `// ── signal pins from the SHARED signal store`
    through the `useSignalStore.subscribe` statement), and `unsubSignals();` in the cleanup. Reword
    "Exported for the reason `deriveSignalPins` above is". `sideBS` stays.
14. Tests, deleted blocks (titles are at the line ranges under "Test blocks that go"):
    - `overlays/draw.test.ts`: the 14 ranges listed there (60 tests). In what remains, delete every
      `signals: ...,` and `bias: ...,` property of a pins state literal, replace `BIAS_ROW` with
      `BAND_ROW` if it appears, drop a third argument passed to a news draw helper, and reword the
      comments at 859-869, 895-903 and 937-948.
    - `engine/ChartEngine.test.ts`: delete `describe('a release the capsule covers ...')` with the
      four-line comment above it (4 tests). Line 3: `BIAS_ROW` becomes `BAND_ROW`. In the last
      describe, `rows(BIAS_ROW)` becomes `rows(BAND_ROW)`, the variable `capsule` becomes `tablet`,
      the title becomes `'gives the news tablet and the time chip disjoint rows inside the band'`,
      and "bias capsule" in the comment above becomes "news tablet". The two group tests are moved
      onto a news hit (arrange only; every `expect` line stays):
      in `'holds the card still while a producer rebuilds the group around it'` replace the
      `member` literal and `group` with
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
      and `const older: NewsPinLive = { ...a, ts: 40, key: 'k-older' };`. Reword the comments of
      those two tests and of `'republishes a single-row mark ...'` ("capsule" to "tablet",
      "emission" to "release", "The two band groups are" to "The band group is").
    - `useOverlayData.test.ts`: delete `describe` of `deriveSignalPins` (8 tests) and its import.
    - `markerCardContent.test.ts`: delete the signal pins describe (5) and the bias marks describe
      (21), their helpers and imports; reword the comments at 119-127 and 767-777.
    - `useMarkerInfo.test.tsx`: delete `biasHit` and the `BiasPinLive` import; delete
      `'publishes the mark under the pointer and asks for one redraw'` and
      `'carries the group LEAD, which is the reading the card prints'` (their news twins stay). In
      the six other tests of `'the hover tether seam'`, `biasHit()` becomes `newsHit()`,
      `biasHit({ code: 'BIAS-2' })` becomes `newsHit({ key: 'NEWS-2' })`, and the expected
      `'BIAS-2'` becomes `'NEWS-2'`. Retitle `'publishes a news tablet too, since it draws the same full-height rule'`
      to `'publishes the news tablet under the pointer and asks for one redraw'` and
      `'... a mark that is not an emission'` to `'... a mark that is not a news tablet'`.
    - `MarkerInfoCard.test.tsx`: delete the meter test and the note test (2).
15. `components/KitchenSink.tsx:228`: `Event + signal pins` becomes `Event pins` (W1).
    `frontend/DESIGN.md:230`: delete the clause "and a signal pin takes its direction colour (plan
    P4b, Pins)" and close the sentence where it stood (W2).

-> verify, each under 30 s:
`npx tsc -b` exits 0 with no output.
`npx vitest run src/features/chart/OverlayPopover.test.tsx src/store/overlaySettings.test.ts` = 65 passed.
`npx vitest run src/features/chart/overlays/draw.test.ts` = 87 passed.
`npx vitest run src/features/chart/engine/ChartEngine.test.ts` = 149 passed.
`npx vitest run src/features/chart/useOverlayData.test.ts src/features/chart/markerCardContent.test.ts` = 15 + 64 = 79 passed.
`npx vitest run src/features/chart/useMarkerInfo.test.tsx src/features/chart/MarkerInfoCard.test.tsx src/features/chart/overlays/hitIndex.test.ts` = 21 + 12 + 14 = 47 passed.
`git grep -n -i -E "bias|capsule" -- src/features/chart ':!src/features/chart/OverlayPopover.test.tsx' | wc -l`
= 0. Measured at `c54a948f`: every hit of that pattern under `features/chart` is in a file this step
edits, and the excluded test keeps the word in the 1R absence pin.
A news test in `draw.test.ts` that fails after these edits is a STOP, not an edit: the tablet must
draw what it drew.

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
      pinsGear: { absorption: true, sweeps: true, reactions: true, bias: true, news: true, sizeMode: 'relative' },
    } as never);
    expect(Object.keys(stored.pinsGear)).not.toContain('bias');
    expect(stored.pinsGear.news).toBe(true);
  });
```

-> verify: `npx vitest run src/features/intel/IntelPage.test.tsx src/store/overlaySettings.test.ts`
reports 3 failed, 39 passed (42). Failing assertions: `#m-signals` is not null; `keys` contains
`'ACTIVE'`; `Object.keys(...)` contains `'bias'`. Commit: `test(intel): pin an intel page with no signals`.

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
   `useSignalRange.ts`, `useSignalRange.test.ts`, `GatedAttempts.tsx`, `GatedAttempts.test.tsx`,
   `gatedAttempt.ts`, `gatedAttempt.test.ts`, `useGatedAttempts.ts`, `useGatedAttempts.test.tsx`,
   `DecisionPanel.tsx`, `decision.ts`, `decision.test.ts`, `PlacementSection.tsx`,
   `placementPath.ts`, `placementPath.test.ts`, `IntelPage.summary.test.tsx`,
   `intelRange.params.test.tsx`. Use `git rm`. If a listed test file has another extension
   (`.ts` or `.tsx`), delete the one that exists. Then delete `store/signals.ts`.
4. `features/intel/intel.css`: delete lines 3-8 (`.badge.neut.muted`, `.sig-ok`, `.sig-bad` and the
   comment above them) and lines 39-185 (every rule after the `.md` rules: the `sig-`, `dec-`,
   `gated-` and `pl-` families). Lines 10-37 (`br-*`, `.md`) stay. Check with
   `git grep -n -E "\.(sig|dec|gated|pl)-" -- src/features/intel/intel.css` = 0 lines.
5. `features/intel/format.ts`: delete `dayLabel`, `DAY_FMT` and their comments. `ageLabel` stays.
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
9. `store/overlaySettings.ts`: delete `bias: boolean;` with its two-line doc from `PinsGear`,
   `bias: false, ` from the defaults, and the two comment lines plus
   `bias: bool(pn.bias, d.pinsGear.bias),` from the rebuild. In the `news` doc, "Default ON, unlike
   bias: it sits" becomes "Default ON: it sits". `store/overlaySettings.test.ts`: delete the test
   `'fills bias with false on a gear that predates it, without touching the stored cob'`; in
   `'fills news with TRUE ...'` replace
   `expect(legacy.pinsGear.bias).toBe(true); // the rest of the stored gear is untouched` with
   `expect(legacy.pinsGear.sizeMode).toBe('static'); // the rest of the stored gear is untouched`
   and reword its first comment line to "A default-ON key arrives on an old blob per key,". (If
   Phase 2 runs before Phase 1, do this item and the `ping-bias` part of 1G item 3 together, and
   the 1R settings test covers both keys.)

-> verify: `npx tsc -b` exits 0.
`npx vitest run src/features/intel` passes, and its file list holds `IntelPage.test.tsx`,
`intelHistory.test.tsx` (3 tests), `parseBrief.test.ts` and the `specialists/` tests only.
`npx vitest run src/store/overlaySettings.test.ts src/features/chart/OverlayPopover.test.tsx` = 39 + 26 passed.
`git grep -n -E "store/signals|useSignal|SignalBoard|GatedAttempts" -- src | wc -l` = 0.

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
3. `types/events.ts`: delete `'SIGNAL_CREATED',` and `'SIGNAL_UPDATED',` from the list, the
   interfaces `SignalCreatedEvent` and `SignalUpdatedEvent`, and their two `WireEventMap` lines.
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
    delete the `headless:p13` and `headless:p15` script lines. `frontend/scripts/headless-p9.mjs`:
    delete every statement that reads `#m-signals`, a `.sig-` class, or the `ACTIVE` and
    `LAST OUTCOME` chips (the board block at 94-113 and the two chip keys near 66-68), and any live
    update step that waits on a signal; keep every `#m-briefs` check and the screenshots; reword the
    header comment and the final log line to name briefs and the strip only.

-> verify: `npx tsc -b` exits 0.
`npx vitest run src/services/ws/topics.test.ts src/services/mock/fixtures/contract.test.ts` = 10 + 70 passed.
`npx vitest run src/services/ws/protocol.test.ts src/services/datasource/MockDataSource.test.ts` = 35 + 14 passed.
C1 prints `0`. `git diff HEAD~1 -- frontend/contract/ws_contract.json` shows added lines only.

### Gates for the orchestrating session, after each phase's green commit

`npx tsc -b`; `npx vitest run`; `npx eslint .`; `npm run -s knip`; after Phase 3 also C1, C2, C3,
C8 and C9, and `npm run headless:p12` (it reaches `#m-briefs` through the INTEL tab). Then
`python scripts/vale_changed.py` for the `README.md` of step 0.

### Test count before and after

| point | files | tests | change |
|---|---|---|---|
| base (`c54a948f`) | 201 | 2742 | |
| after 1R | 201 | 2745 (3 failing) | +3 |
| after 1G | 201 | 2643 | -102: `draw.test` 60, `markerCardContent.test` 26, `useOverlayData.test` 8, `ChartEngine.test` 4, `useMarkerInfo.test` 2, `MarkerInfoCard.test` 2 |
| after 2R | 202 | 2646 (3 failing) | +3, one new file |
| after 2G | 186 | 2502 | -144: 16 files deleted whole (140), `intelHistory.test` 3, `overlaySettings.test` 1 |
| after 3R | 186 | 2505 (3 failing) | +3 |
| after 3G | 185 | 2497 | -8: `placement.coherence.test` 4 (file deleted), `contract.test` 4 generated cases |

Net: 16 fewer files, 245 fewer tests. On a base that holds the news merge the absolute numbers
move; the deltas are what the orchestrating session checks.

## Borderline items, for the operator

| # | item | recommendation |
|---|---|---|
| B1 | The killzone chip on the Intel strip | Stays. It reads `KILLZONE_UPDATE`, a session clock, and appears on other strips too. |
| B2 | The brief's own fields in the briefs reader (killzone, conviction, any directive the brief text carries) | Stay. They are the brief's content, not a signal the terminal tracks. |
| B3 | The specialists page (directive row, bias words in the cycle timeline) | Stays untouched. It shows what the specialists said, and the brief names it as what Intel keeps. Whether part 2 keeps it is part 2's question. |
| B4 | Card-level bias on the board, and the board's own bias switch | Go with the board. The `bias` key leaves the stored settings in Phase 2. |
| B5 | The chart's bias capsule covering a news tablet (the lip, the release printed on the bias card) | Goes with the capsule. Every tablet then draws whole and takes its own hover, which is what it does today wherever no capsule sits over it. |
| B6 | The tz-less timestamp rule in `protocol.ts`, written for signal frames | Keep the behaviour, drop the signal wording (D-11). Removing it is a separate, unmeasured change. |
| B7 | `retention_days.signal_events` in the mock HELLO | Remove from the mock; nothing reads it. The real server still sends it and the terminal ignores it. |
| B8 | The marker card's `note` and `meter` slots and the `.mk-meter` styles | Remove. Only the signal and bias cards used them. If part 2 wants a meter, the design reference and git have it. |
| B9 | The `triangle` and `capsule` hit shapes | Remove; only the signal arrow and the capsule used them. Step 1G item 8 stops if that is wrong. |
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
| W6 | Pins gear | Absorption, Sweeps, Reactions, Signals, Bias, News, size mode | Absorption, Sweeps, Reactions, News, size mode; no label changes |

W1 is the only new string a trader reads. If the news fix's P4 ships, it also touches this row, and
the label is settled once for both.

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

Order: the news fix merges first (it has its go and is applied by script against the current text);
then step 1P; then this plan. The heatmap plan and this one touch different regions of
`ChartEngine.ts` (this plan: `hitUnder`, `samePublished`, three comments) and of its test, so either
order works, and the second to land rebases. `ChartPage.tsx`, `ChartController.ts` and
`features/heatmap/**` are not touched here.

## Risks and escalation

- **No high-risk surface.** Nothing here is on the live trading or emission path, a migration,
  concurrency, or stored production data. The server keeps publishing signals and Telegram keeps
  delivering them. The one stored thing is browser settings, covered by the two red tests and C10.
- **The base moves under Phase 1** (P19, D-12). Step 1P is the gate. A find text that doesn't match
  is a hard stop back to the planner, never the implementer's call.
- **A news tablet changes appearance.** The only intended change is that a tablet a capsule used to
  cover now draws whole. A failing news test in `draw.test.ts` after 1G is a stop.
- **`frontend/dist` is served live.** No step builds. The deploy is `scripts/deploy.ps1`, it is the
  orchestrating session's, and it waits for its own go.
- **Hard stops for the implementer**: a tsc error in a file this plan doesn't list; a caller of the
  `triangle` or `capsule` shape outside the deleted code; a red step that fails on an assertion
  other than the ones named; any test that was failing before its step.
- **The implementer's 30 s limit.** `npx tsc -b` took 15 s warm and may exceed 30 s cold; if it is
  killed, the implementer reports that, and the orchestrating session runs it. The whole
  `npx vitest run` (120 s), eslint, knip and the headless scripts are never the implementer's.
- **Record.** No `Dnnn` is allocated here. Removing signals from the terminal changes what the
  trader sees; the decision is the operator's, already given, and its row in
  `docs/work-inventory.md` is the orchestrating session's to allocate at the merge.

## Working notes

All citations are against `c54a948f`.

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

# Code review: terminal signal removal

```
STATUS: complete
LAST UPDATED: 2026-10-05T02:05:38Z (pasted from `date -u`)
TOOLS: Bash alive throughout (`git -C D:/bs-worktrees/bs-signal-removal rev-parse HEAD` = 59a9381540df1a73b4ef2e00b0ee1ad9c7574331 at the start and at the end; `git status --short | wc -l` in the worktree = 0 at the end). No vitest run, no tsc, no eslint, no knip, no headless script, by the brief. No mutant was applied (the brief forbids edits in the worktree); every mutant below is ARGUED and says so where it stands.
RANGE: 15ce7af2..59a93815, branch terminal-signal-removal, worktree D:\bs-worktrees\bs-signal-removal. Every file:line is against 59a93815 unless it says base.
DONE: brief read whole; plan lines 1 to 275 and 1174 to 1302 read; all three phase reports read; the whole diff of every modified production file read; the diff of every edited test file read by title, and in full for the smaller ones; the four deleted-test questions checked; C1 and C3 re-run.
NEXT: nothing. The caller adjudicates the seven findings; none blocks the merge.
```

## Verdict in one paragraph

No blocker and no major. The branch does what the plan asks: the diff of `drawNewsPins` reduces to
the old function with `hidden` fixed at false, no mark other than the arrow and the capsule left
the chart, nothing of a signal is still subscribed, declared, mocked or routed, and no deleted test
was the only test of something that stays. Seven minor findings, four of them about tests and
orphans, one about the wording of C10, one about the reference folder, one about a report line.

## Findings

All seven are minor. Ranked by what each costs if it ships as it is.

### F1. C10's two tests don't run on the path a production profile takes (minor; the claim, not the behaviour)

C10 says the clean load of a profile written by the base build is "pinned in code by the two
`withOverlayDefaults` tests of steps 1R and 2R". Those tests call `withOverlayDefaults` directly
(`frontend/src/store/overlaySettings.test.ts:229-246`). The base build writes store version 5, and
head is also 5, so a same-version rehydrate never calls that function:

```
$ git grep -n -E "OVERLAY_DEFAULTS_REV =|OVERLAY_SCHEMA_REV =|OVERLAY_STORE_VERSION =|version:|migrate:" 59a93815 -- frontend/src/store/overlaySettings.ts
overlaySettings.ts:143:export const OVERLAY_DEFAULTS_REV = 3;
overlaySettings.ts:152:export const OVERLAY_SCHEMA_REV = 2;
overlaySettings.ts:159:export const OVERLAY_STORE_VERSION = OVERLAY_DEFAULTS_REV + OVERLAY_SCHEMA_REV;
overlaySettings.ts:382:      version: OVERLAY_STORE_VERSION,
overlaySettings.ts:383:      migrate: (persisted) => migrateOverlaySettings(persisted) as OverlaySettingsState,
```

The diff touches neither counter. The suite says the same thing about itself, at
`overlaySettings.test.ts:307-308`: "seeding at the current version would skip it and assert nothing
(the shallow merge would install the blob)". The plan knows the mechanism (P21, D-5), but the
contract line still names these two tests as the pin.

So the two tests pin the migrate path (a version 4 or older blob) and the settings-sync path
(`services/settingsSync.ts:134`), and their titles ("drops a stored signals key") are false for the
profile C10 is about, which keeps both keys in memory and in storage.

- Argued mutant, not applied: a later reader that iterates the gear, for example
  `Object.entries(s.pinsGear)` in the popover, renders `signals` and `bias` rows only for a version 5
  profile. Both tests stay green.
- The behaviour itself is correct today, by reading (analytic): every reader names its key
  (`OverlayPopover.tsx` three `Check` rows, `pins.ts:109-111`), and the popover's own test asserts
  three checkboxes on a default store.
- Fix: one arm in the existing D461 harness (`overlaySettings.test.ts:283-293`):
  `seed(OVERLAY_STORE_VERSION, { ...OVERLAY_DEFAULTS, pinsGear: { absorption: false, sweeps: true, reactions: true, signals: true, bias: true, sizeMode: 'static' } })`,
  rehydrate, assert `absorption` false and `sizeMode` 'static'. Or amend C10's wording at the merge
  beside C6's.

### F2. `draw.test.ts` keeps spy machinery that no test reads (minor; orphan)

The canvas spy still records three arrays and a clip model that only the capsule tests read:

```
$ for k in fillClips strokeClips rectArgs; do ...count of the word in draw.test.ts at head / at base
fillClips head=3 base=7
strokeClips head=3 base=5
rectArgs head=4 base=6
$ git show 59a93815:frontend/src/features/chart/overlays/draw.test.ts | grep -n -E "\b(fillClips|strokeClips|rectArgs)\b"
65:  const rectArgs: Rect[] = [];
73:  const fillClips: (Rect | null)[] = [];
76:  const strokeClips: (Rect | null)[] = [];
126:      rectArgs.push({ x, y, w, h });
144:      fillClips.push(clipRect);
147:      clipRect = rectArgs[rectArgs.length - 1] ?? null;
150:      strokeClips.push(clipRect);
187:    rectArgs,
189:    fillClips,
190:    strokeClips,
```

Declaration, push and return, and no assertion. The only `clip()` left in chart production code is
`overlays/drawings.ts:131`, which this file doesn't test. `draw.test.ts:57` also still says
"the only way to see the D75 invalidated dim", and D75 was the signal arrow's dim. The type check
and knip can't see either, because the fields are properties of a returned object.

- Fix: delete the three arrays, `clipStack`/`clipRect` and their F3/F5 comments from `spyCtx`, and
  reword line 57 to name the no-print dim that `fillAlphas` still serves.

### F3. The mock's nested filter forwarding has no reader left (minor; orphan)

`services/datasource/MockDataSource.ts:176-185` still spreads `params.params` into the bag it hands
`getMockHistory`. The only filter `getMockHistory` ever read was `outcome` for `signal_attempts`,
and 3G deleted it:

```
$ git grep -n -E "params\.[a-zA-Z_]+" 59a93815 -- frontend/src/services/mock/history.ts
history.ts:772:  const before = typeof params.before === 'number' ? params.before : DEFAULT_BEFORE;
history.ts:773:  const since = typeof params.since === 'number' ? params.since : null;
history.ts:774:  const limit = Math.max(1, Math.min(params.limit ?? DEFAULT_LIMIT, capFor(domain)));
```

The spread now carries keys nothing reads, and the three-line comment above it describes a hazard
(a nested pager shadowing the real one) that only exists because of the spread. The implementer
followed the plan's rule not to change an unnamed code line, so this is the plan's gap and not the
implementer's. Harmless at run time.

- Fix: drop `domainFilters` and its spread, keep the three paging args, and delete the test arm at
  `MockDataSource.test.ts:37` with it. Or leave it and record it, since the next filtered domain
  would want it back.

### F4. The topic sweep is hand-listed and misses two lists (minor; taste on the first half)

`services/ws/topics.test.ts:97-104` names six sections by hand. They are all six keys of
`SECTION_TOPICS` today (`topics.ts:22-49`), so the test is complete now, and it can fail: putting
`'SIGNAL_CREATED'` back in `BASE_TOPICS` or in any section's list turns it red (argued, and the red
commit `f1340d96` shows the same assertion failing). What it can't see: a seventh section added
later, and `PEEK_TOPICS` and `WATCHLIST_TOPICS` (`topics.ts:97,100`).

The stronger guard is not this test. `'SIGNAL_CREATED'` is no longer a `ContractEventType`
(`types/events.ts:24-56`), so an un-cast entry in any of those lists, or an un-cast
`ds.subscribe(product, 'SIGNAL_CREATED', ...)`, is a type error at C4.

- Fix, if wanted: build the section list from `SECTIONS` in `app/sections.ts` and add the two
  constant lists to the sweep. Expect the caller to discount this one.

### F5. One of the nine new tests duplicates an edited one (minor; taste)

"the pins gear offers no signal toggle and no bias toggle" (`OverlayPopover.test.tsx:210-219`)
asserts the same gear as the edited "the pins gear carries only toggles that draw on the chart"
(`:185-195`), which now pins exactly three checkboxes and their three labels. Either fails if a
Signals or Bias row returns (argued). Not harmful; one of the two is enough.

### F6. The reference folder points at the Intel card only (minor; interpretation, the operator's to rule)

The operator said "I like the design of the signal cards keep that somewhere". The README's source
table (`tasks/signal-card-reference-2026-10-04/README.md:15-23`) lists seven paths, all under
`features/intel/` and `store/`. The chart had a card too: the bias hover card with its conviction
meter and gate tick (`markerCardContent.ts` case `'bias'`, `MarkerInfoCard.tsx` meter block,
`chart.css` `.mk-meter`, all at base), plus the capsule and the arrow in `overlays/pins.ts`. No
picture shows them and no row names them. Git keeps the source, so nothing is lost; a reader of the
README just isn't told it existed.

- Fix: three rows in the source table for the chart files at `15ce7af2`. Pictures would need a
  checkout of the base. Whether "signal cards" covers the chart's hover card is the operator's call.

### F7. Phase 3 report, OPEN item 1, is wrong (minor; already known to the caller, confirmed)

```
$ git grep -n "mulberry32" 59a93815 -- frontend/src/services
frontend/src/services/mock/fixtures/regimeCoherence.test.ts:14:import { mulberry32, seededStream } from '../prng';
frontend/src/services/mock/fixtures/regimeCoherence.test.ts:32:        const fields = regimeTransitionFields(combo, mulberry32(seed));
frontend/src/services/mock/fixtures/regimeCoherence.test.ts:48:      const fields = regimeTransitionFields(combo, mulberry32(42));
frontend/src/services/mock/prng.ts:9:export function mulberry32(seed: number): Rng {
frontend/src/services/mock/prng.ts:32:  return mulberry32(hashSeed(parts.join(':')));
```

The export has an outside reader. Nothing to edit in code; don't remove the `export` keyword as the
report suggests.

## The eight questions of the brief

1. **Did anything else leave the chart?** No. Read from the diff of `overlays/pins.ts` (analytic,
   no run): the new `drawNewsPins` is the old one with `hidden` false on every line that read it.
   The renamed constants keep their values (`BAND_ROW.height` 13 for `BIAS_H` 13, 0.25, 18,
   `[1, 2]`, 0.35), `bandHitY` gives the same centre, and the hit entry is pushed in the same place
   relative to the no-print `restore`. `drawEventPins` and `drawReactionPins` are untouched. The two
   intended changes of B5 are the only ones: a tablet is never clipped to a lip, and a Medium lead
   is never skipped. Hover: `useMarkerInfo.ts:66` now keys the full-height rule on news only.
2. **Is anything of a signal still reachable?** Nothing found. C1 re-run prints 0. C1 and C2 are
   name greps, so I searched what they can't see: class names and selectors (`sig-`, `dec-`, `gat-`,
   `pp-`, `m-signals`, `m-gated`, `ping-sig`, `ping-bias`, `mk-meter`) across `frontend/src`,
   `frontend/scripts`: the only hits are the two absence assertions in `IntelPage.test.tsx:16-17`.
   Persisted store names (`booksmart.auth.v1`, `booksmart.collapse`, `bs.drawings.v1`,
   `booksmart.peek`, `booksmart.theme`, `booksmart.ui`, `bs.overlaySettings.v1`): none names a
   signal. `git grep -l -i signal -- frontend ':!frontend/src' ':!frontend/scripts'` names only
   `contract/ws_contract.json`. The DEV probe lost its `bias` field and no script reads it.
3. **Can each new test fail?** Yes, all nine, each by putting the removed thing back (argued; the
   three red commits show each failing on the base for the stated assertion). F1, F4 and F5 are the
   limits. The two IntelPage tests carry a positive control (`#m-briefs`, `LATEST BRIEF`), and so
   does the topic sweep (`MARKET_BRIEF`).
4. **Did a deleted test pin behaviour that stays?** No. Checked by title in the six edited chart
   files and in the Intel files. The three I suspected are under "Refuted" below.
5. **Stored browser settings.** A version 5 blob installs whole and keeps `signals` and `bias` as
   keys nothing reads; no version constant moved (`git diff` of `overlaySettings.ts` shows no
   `REV` or `version` line changed except a deleted comment). Clean by mechanism; the pin is F1.
6. **The contract file.** `git diff --numstat` = `4 0`, one new top-level key after `_comment`,
   `events` and `history` untouched. The frontend test now proves that the terminal's lists and
   `terminal_unused` partition the contract's keys (set equality plus the length arm), so a name in
   both, or in neither, fails. I did not run the Python test.
7. **What the removal orphaned.** F2 and F3. Nothing else: `.badge.neut.muted`, `.sig-ok` and
   `.sig-bad` left `intel.css` and no file under `features/intel` uses `muted`; `'triangle'` keeps
   its `levelsOverlay.ts` reader; `rangeBounds` and `dayLabel` had only deleted readers.
8. **What nobody asked for.** Nothing. Every edited file is named by the plan or is one of the two
   orphan commits. No new Intel content, no empty state, no rename beyond D-8's five constants.

## Refuted suspicions

- **News drawing with the pins master off lost its only test.** The deleted "draws the tablet whole
  and no capsule when the pins master is off" pinned it. It is still pinned at
  `draw.test.ts:536-539`: "honours its own switch and the view cull, and ignores the pins master".
- **`sameMark` on a rebuilt group lost its tests with the capsule.** `ChartEngine.test.ts:2726`,
  `:2746` and `:2779` hold the three arms on a news hit, as D-9 asked.
- **A signal frame that arrives before the first `subscribe` breaks the client.** The server admits
  every type while a client's topic set is `None` (`src/booksmart/websocket/server.py:881`), so
  such a frame can arrive. The client has no run-time reader of the event enumeration outside the
  mock (`git grep CONTRACT_EVENT_TYPES|isContractEventType` over non-test `frontend/src`: the
  declaration and `mock/fixtures/events.ts` only), so a frame with no subscriber is dropped like
  any other unsubscribed topic. Analytic; not run against a server.
- **`Write` left mixed line endings in the commit** (the Phase 2 report mentions LF working
  copies). `git ls-files --eol` over the 48 added or modified frontend files: all `i/lf`.
- **The four eslint errors might be the branch's.** `git blame` at head: `MarkerInfoCard.tsx:49` is
  `70e4766e`, `MarkerInfoCard.test.tsx:103` is `b7220962`, `LadderBars.tsx:33` is `1f4b06fa`, and
  `git merge-base --is-ancestor <sha> 15ce7af2` succeeds for all three. `useChartHeatmap.ts` is not
  in the range's diff. I agree that the four predate the branch. I did not run eslint.
- **`0cff9362` removed a helper something still reads.** At base `rangeBounds` from `RangePicker`
  had three importers, all deleted in 2G; `TapePage.tsx:67` declares its own local function of the
  same name.

## What is missing, and already recorded by the plan

No vitest file pins the briefs reader's live `MARKET_BRIEF` path, and `headless-p9` lost its live
check (D-10, OPEN 5). I confirm the gap (`git grep -l MARKET_BRIEF` over test files names
`specialists/useSpecialistCycles.test.tsx` and `ws/topics.test.ts` only). It is older than the
branch and the plan hands it to the redesign; not a finding against this range.

## Contract checks

- C1: met. Re-run at 59a93815, prints `0`.
- C2: not checked by me beyond the count. `git grep -l -i signal -- frontend/src frontend/scripts | wc -l` prints `43`; I did not compare the names with the stay-list.
- C3: met. Re-run: the stat over `src tests config skills alembic services deploy` is empty, the contract file is `4 0`, and no changed file sits outside `frontend/` and `tasks/`.
- C4: not checked by me.
- C5: not checked by me.
- C6: not checked by me. I agree the four remaining errors predate the branch (blame above), so the wording can't be met as written.
- C7: not checked by me.
- C8: not checked by me.
- C9: not checked by me.
- C10: the behaviour is met by reading. The clause "pinned in code by the two `withOverlayDefaults` tests" is not met for the profile it names (F1).
- C11: met. The README names a picture for each of the six card states and the whole page, each named picture is in the commit in both themes, and it gives `15ce7af2` as the address of the source.

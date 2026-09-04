# FT star removal - adversarial review of `28047f0c`

```
STATUS: complete
LAST UPDATED: all six findings written up (F1 z-order unpinned, F2 stale test docstring, F3 no
  retired-key drop test, F4 hover-card tie flip, F5 chart still subscribes LARGE_TRADE_FT, F6
  falsified test name), refuted list populated, cull recorded. Gates run and green.
TOOLS: Bash WORKS (side-effect probe: Bash wrote scratchpad/bashprobe.txt, PowerShell Test-Path -> True;
  stdout also returned). PowerShell WORKS. git works. `npx vitest run` and `npx tsc -b --force` both run
  and return real output/exit codes. Read/Grep used for file contents per AGENTS.md; shell reserved for
  running things. `npm run build` NOT run (frontend/dist is bind-mounted to the live caddy edge).
CHECKED (clean unless a finding below says otherwise):
  - full diff of 28047f0c across all 11 files
  - tasks/ft-star-removal-2026-09-04.md (plan, DECIDED, STATUS, step-2 file list)
  - Q1 residue grep over frontend/src for every named symbol -> clean EXCEPT F5
  - Q1 reachability: LargeTradeFtEvent, normLargeTradeFt, mock/history.ts large_trade_fts -> all
    still reached by the orderflow tape, none orphaned
  - Q2 backend: 0 files under src/ in the commit (mechanical) -> clean
  - Q2 OVERLAY_DOMAINS import census -> only useOverlayData.ts; orderflow has its own DOMAINS list
  - Q3 hit-test path: hitIndex.ts pickHit + pins.ts / largeTrades.ts pushHit geometry -> F4
  - Q3 persisted settings: withOverlayDefaults, migrateOverlaySettings, settingsSync.ts, backend grep
  - Q3 OverlayPopover.tsx:241-269 gear layout after the checkbox removal -> clean
  - registerOverlay census across frontend/src, and every `registered[...]` read in the test suite
  - falsified-prose sweep: case-insensitive `star` across frontend/src, plus sections.ts, hydrate.ts,
    data.ts, useOverlayData.ts, tradeMarks.ts headers
  - topicsForSection / SECTION_TOPICS call and test census
  - staleness.ts observe/restoredAsOf/useRestoredTypes and the WebSocketDataSource onRestored wiring
  - GATES: `npx vitest run` -> 193 files / 2588 tests passed, exit 0. `npx tsc -b --force` -> exit 0,
    zero bytes of output.
CONFIRMED: F1 (major), F5 (major), F2 (minor), F3 (minor), F4 (minor), F6 (minor). See Findings.
OUTSTANDING: none. Cull: 16 raw -> 6 verified -> 10 refuted.
```

Subject: commit `28047f0c`, which removes the chart's follow-through (FT) star marker and
the frontend plumbing that existed only to feed it. Operator authorisation: "yes removing
the star display only was what I had in mind everything else stays the same".

Related commits: `409a9385` (measurement, ledger 2.41), `0279b97a` (red test committed alone).

Scope note: this is the defect axis only. The request/scope axis (`trace-to-request`) is a separate
dispatch and is deliberately not run here.

## Cull

16 raw candidates -> **6 verified** -> **10 refuted**. The refuted set is listed in full below with
the reason each one died, per the standing rule that a dropped finding must stay visible.

## Findings

### [major] F1 - `frontend/src/features/chart/overlays/draw.test.ts:349-377`: the one visible consequence the operator was told about is not pinned by anything

The commit's headline behavioural claim, restated in the commit body, in the plan's DECIDED list
and in the new test's own title, is *"every large-trade bubble now draws under the pins,
uniformly"*. That property is decided in exactly one place, the registration sequence at
`useOverlayData.ts:425-429`:

```
const un0 = controller.registerOverlay(makeRollMarkerOverlay(...));
const un1 = controller.registerOverlay(makeLargeTradesOverlay(ltState));
const un2 = controller.registerOverlay(pinsOverlay);
```

The new test does not read that sequence. It hand-composes its own order inside the test body
(`makeLargeTradesOverlay(...).draw(ctx)`, then `makePinsOverlay(...).draw(ctx)`), so the ordering
it asserts is the ordering it just chose. Swap `un1` and `un2` in `useOverlayData.ts` and the test
still passes; re-add a second `registerOverlay` for large trades and it still passes.

**Verified mechanically, not reasoned:** `registerOverlay` is intercepted in exactly one test file
(`useOverlayData.hydrate.test.tsx:840` and `:868`), and a grep for `registered[` across all of
`frontend/src` returns exactly two hits, both `registered[0]` (`:858`, `:877`) - the roll marker.
No test in the suite ever reads `registered[1]` or `registered[2]`, or the array's length. So
nothing observes the production z-order at all.

Two more things weaken the same test:

- `expect(beforePins).toBe(2)` carries no information beyond the next line.
  `beforePins = s.arcs.length` is sampled after the large-trades pass and before the pins pass, and
  the pins state passed in has `bias: []` and `news: []`. The only `x.arc(...)` calls in `pins.ts`
  are the bias capsule (`:296`, `:298`) and the news tablet's rounded corners (`:488-494`), so this
  pins draw emits no arcs at all. `beforePins` and the final `s.arcs.length` are therefore the same
  number by construction, and `expect(s.arcs).toEqual([22, 22])` on the next line already says it.
- The deleted D77 test had the same hand-composed weakness, so this is inherited rather than
  introduced. It matters more now, because the D77 test at least drew the two large-trade passes on
  either side of the pins pass and so exercised the layer filter; the property that replaced it is
  the one the operator was told to expect on screen.

What the test *does* still pin, and this is real: one registration draws every qualifying print
exactly once (`[22, 22]`, not `[22]` and not `[22, 22, 22]`). That kills a mutant that restores the
`if (ft !== (layer === 'ft')) continue;` filter, which is what the plan's step-3 mutation pass
measured.

**Suggested fix:** assert the order at the seam that decides it. The interception helper already
exists in `useOverlayData.hydrate.test.tsx`; one arm that renders the hook, collects `registered`,
draws them in array order into a single spy and asserts the large-trade arcs land before the
absorption rect would pin the actual claim. Drop `beforePins` at the same time, or give the pins
state a `news`/`bias` entry so it is no longer a restatement.

### [major] F5 - `frontend/src/services/ws/topics.ts:37`: the chart route still subscribes to `LARGE_TRADE_FT`, and nothing on that route consumes it

This is the direct answer to question 1, and it is the one thing that survived.

`SECTION_TOPICS.chart` still lists `'LARGE_TRADE_FT'`. The only chart-side consumer was
`ds.subscribe<LargeTradeFtEvent>(product, 'LARGE_TRADE_FT', ...)` in `useOverlayData.ts`, and this
commit deleted it. The other subscriber, `useTapeLive.ts:28`, is mounted only at `TapePage.tsx:111`,
which is the `/orderflow` route, and `orderflow` has its own correct entry at `topics.ts:51`.

So on `/chart`, `subscribe` still asks the server for a feed with no consumer. `subscribe` REPLACES
the server-side filter (the module's own opening docstring says so), so this is a live wire, not a
dormant constant: the server pushes those frames, the ConnectionManager decodes and dispatches them,
and nothing is listening.

**The module documents the convention this now breaks**, three lines above the offending entry:

```
 * `DEPTH_SNAPSHOT` is subscribed NOWHERE in v2 (no consuming surface). UOA is
 * subscribed ONLY on `/options` (acceptance §6.2).
```

`LARGE_TRADE_FT` is now in exactly `DEPTH_SNAPSHOT`'s position for the chart route, and is handled
the opposite way.

**Blast radius, stated plainly so the severity can be argued with.** There is no correctness bug and
no rendering change. The costs are: bandwidth and per-frame dispatch work on a route that discards
it; a connect-time replay burst of a domain the chart no longer holds; and the plan's step-2 file
list being incomplete, which is what let it through. `topics.ts` appears nowhere in that list. I
graded it major because it is precisely the residue question the review was asked to answer and
because the fix is one line - see below - not because anything is broken on screen.

**Verified:** grep for `LARGE_TRADE_FT` across `frontend/src` returns 26 hits, and after excluding
`types/`, `services/mock/`, and the orderflow feature, `topics.ts:37` is the only one on the chart
path. No test asserts the chart set contains it: `topics.test.ts` asserts only `NEWS_STATE`
membership, the heat union, and the base/section relationship, so the deletion costs no test churn.

**Suggested fix:** delete line 37. If it is kept deliberately (for example so a chart-first session
warms the tape's ring before `/orderflow` is opened), that is a decision and needs one line saying so
in the file, because the docstring currently states the opposite policy.

### [minor] F2 - `frontend/src/features/chart/overlays/draw.test.ts:1966`: docstring falsified by this commit and not updated

```
/** A DrawContext whose `pushHit` collects, sharing one array across both LT layers. */
function withHits(ov: Partial<OverlayFlags>) {
```

There is one LT layer now. The three tests below it were all updated (`makeLargeTradesOverlay(() =>
state, 'base')` became `makeLargeTradesOverlay(() => state)`) and the comment above them was not.
The commit updated the equivalent comment in the same file at `:260` and the ones in
`largeTrades.ts`, `hydrate.ts`, `tradeMarks.ts` and `useOverlayData.ts`, so this is an omission
rather than a policy.

**Suggested fix:** "sharing one array across the pass", or delete the clause.

### [minor] F6 - `frontend/src/features/chart/overlays/tradeMarks.test.ts:73-77`: the test name and its comment both promise a star that no longer exists

```ts
it('hands back the alert objects themselves, so the size label and the FT star survive', () => {
  // The draw loop reads `m.threshold` for the enlarged label and `m.tradeId` for the
  // star. A partition that rebuilt its output would have to carry both, and a tape row
  // has neither.
```

`tradeMarks.ts`'s own module docstring **was** corrected by this commit, at `:16-19`, to say the
star "keyed on `trade_id` and so never matched, and which is gone". Its test was not, so the source
and the test now disagree about whether the star exists, and the test's stated reason for existing
(`m.tradeId` is read for the star) is false.

This matters more than F2 because AGENTS.md puts the intent of a test in its **name**: "In tests the
NAME carries the intent." A name that cites a deleted feature is the artefact a future reader uses to
decide whether the test still earns its place, and it now argues for the wrong answer. The assertion
underneath is still correct and still valuable - identity preservation through the partition - it is
only mislabelled.

**Suggested fix:** rename to something like `hands back the alert objects themselves, so the size
label survives`, and cut the `m.tradeId` sentence from the comment.

### [minor] F3 - `frontend/src/store/overlaySettings.test.ts`: a retired gear key was removed without the drop-test this repo writes for exactly that

`withOverlayDefaults` rebuilds `largeTradesGear` from a literal three-key set
(`overlaySettings.ts:248-252`), so a persisted blob still carrying `ftBadges` comes back without
it. That is the mechanism the plan's DECIDED list relies on, and it is correct.

This file already has two tests whose whole job is to keep that mechanism true for the *previous*
two retirements, and both say so in their own comments:

- `:355` `drops a retired greyscale field rather than carrying it in the stored gear` -
  "This is the assertion that keeps that true if the rebuild is ever turned into a spread."
- `:368` `drops the two retired liquidity-zone fields from a persisted gear (DE-42)`

Both cover `keyLevelsGear`. `largeTradesGear` is a separate rebuild block, so neither test would
notice it being turned into `...lt`. The commit added no equivalent arm for `ftBadges`; it instead
changed an unrelated "untouched" assertion in `setGear shallow-merges a gear object` from
`expect(g.ftBadges).toBe(true)` to `expect(g.minPrintSize).toBe(0)`, which is an equal-strength
replacement for that test but is not a drop-test.

Severity is minor because nothing reads `ftBadges` any more, so the blast radius of the property
breaking is an inert key in localStorage rather than a behaviour change.

**Suggested fix:** one arm mirroring `:355`:
`expect((withOverlayDefaults({ largeTradesGear: { ftBadges: true } } as never).largeTradesGear as
Record<string, unknown>).ftBadges).toBeUndefined();`

### [minor] F4 - hit-testing order flips for a follow-through print that coincides with a pin, and nobody named it

The plan flags the z-order (draw) consequence and the commit body repeats it. There is a second
consequence on a different surface: which mark the hover card picks.

`pickHit` (`hitIndex.ts:83-98`) takes the nearest centre among covering marks, and its tie-break is
`dist <= bestDist`, so **on an exact tie the later push wins**. An absorption pin pushes at
`x: i2x(idx), y: px2y(p.price)` (`pins.ts:186-187`, `:209`) and a large-trade bubble pushes at
`x: i2x(idx), y: px2y(m.price)` (`largeTrades.ts:52-58`), so a print and a pin on the same bar and
the same price produce an exact tie.

Before: FT prints pushed in the `ft` layer, which registered *after* the pins, so an FT print won
the card against a coincident absorption square. After: all large-trade pushes precede the pins, so
the square wins. Plain prints already lost that tie, so the new behaviour is uniform and consistent
with the commit's own rationale - but it is a user-visible change on the hover card that is not in
the plan, the commit message, or the report to the operator, and the exact "absorption square on
the same price and minute" collision is the scenario D77 was created for, so it is not hypothetical.

**Suggested fix:** no code change needed if the operator accepts it. Add the sentence to the
operator report and to the plan's DECIDED entry, so the z-order note covers both surfaces rather
than only the pixels.

## Refuted

Ten candidates that did not survive verification. Kept rather than deleted, per the standing rule.

| # | candidate | why it died |
| --- | --- | --- |
| R1 | `LargeTradeFtEvent` in `types/events.ts` is now orphaned | Reached. `useTapeLive.ts:28` subscribes and `types/events.ts:573` maps it; `mock/fixtures/events.ts:1154` builds it. Orderflow route, kept by design. |
| R2 | `normLargeTradeFt` in `features/orderflow/tapeEvent.ts` is now unreachable | Reached at `tapeEvent.ts:299` from the `LARGE_TRADE_FT` switch arm, and pinned by `tapeEvent.test.ts:74`. |
| R3 | `large_trade_fts` in `services/mock/history.ts` is now dead | Reached. `types/history.ts:32` declares the domain, `useOrderflowHistory.ts:52` requests it, `mock/history.ts:381` generates it, `useOrderflowHistory.test.tsx:302` asserts it. |
| R4 | a backend consumer broke | Mechanical: `git show 28047f0c --name-only \| grep -c "^src/"` returns **0**. `large_trade_fts` is still a registered history domain at `websocket/history_api.py:848`. |
| R5 | the orderflow tape reads the chart's `OVERLAY_DOMAINS`, so deleting the chart spec breaks it | `OVERLAY_DOMAINS` is imported once (`useOverlayData.ts:68`) and used once (`:789`). `useOrderflowHistory.ts:48-59` declares its own independent `DOMAINS` array. Cannot reach. |
| R6 | `defaultsRev` should have been bumped to strip `ftBadges` | Refuted, and a bump would have been actively harmful: `OVERLAY_STORE_VERSION` is derived from it (`overlaySettings.ts:146`) and the re-base rule at `:216` forces `cob` back to default for any blob whose rev is not current, so bumping to drop an inert key would silently re-enable the COB overlay for every user who had turned it off. The plan's call is correct, for a stronger reason than the plan states. |
| R7 | the server-side settings schema rejects or churns on the dropped key | No server-side schema: grep for `ftBadges\|largeTradesGear\|overlaySettings\|overlay_settings` across `src/` returns **no matches**; the backend stores `ui.v1` as an opaque blob. `applyBlob` runs `withOverlayDefaults` (`settingsSync.ts:134`) and `collectBlob` pushes the coerced store, so there is no re-add/re-drop loop. |
| R8 | `OverlayPopover.tsx` layout breaks with the checkbox gone | Read `:241-269`. The `largeTradesGear` case is NumberField / GearLabel / Seg / NumberField, no orphaned separator, no dangling grid cell. Clean. |
| R9 | `hydrate.ts` domain-count prose is now wrong ("eight domains") | Counted the array: 8 entries. The commit updated the count correctly. Same for the `useOverlayData.ts` header, whose "two D10 overlays" clause became *more* accurate, and `app/sections.ts:61`, whose FT chip reference is about the orderflow tape and is still true. |
| R10 | F5 escalates: the S43 staleness badge will now name a feed the chart does not draw | Refuted as a standalone finding, kept as a sub-note under F5. `observe` fires per dispatched frame regardless of subscribers (`WebSocketDataSource.ts:44-45`), and `restoredAsOf` takes the OLDEST epoch, so the mechanism is real - but the store is keyed per PRODUCT and never reset on route change, so the type enters the map anyway once `/orderflow` is visited, and `LARGE_TRADE_FT` has a live producer so a live frame clears it. `staleness.ts:82-87` says naming dead feeds is the badge's intended behaviour. Not a regression. |

## Verified / clean

### Q1 - did anything survive that existed only to feed the star?

Grep over `frontend/src` for
`ftIds|addFtId|FT_ID_CAP|FT_RATIO|FT_INNER_RATIO|isLightSurface|LargeTradeLayer|ftBadges|large_trade_fts|LargeTradeFtEvent|normLargeTradeFt|follow-through|followThrough|ftBadge`.

Zero hits for `ftIds`, `addFtId`, `FT_ID_CAP`, `FT_RATIO`, `FT_INNER_RATIO`, `isLightSurface`,
`LargeTradeLayer`, `ftBadges`. Everything that still matches belongs to the orderflow tape path,
which the plan explicitly keeps, or is a docstring recording the removal - **except `topics.ts:37`,
which is F5**.

The `layer` parameter is gone from `makeLargeTradesOverlay` (`largeTrades.ts:32`), and `ftIds` is
gone from `LargeTradesState` (`:27-30`).

### Q2 - backend untouched (mechanical)

`git show 28047f0c --name-only --pretty=format: | grep -c "^src/"` returns **0**. Ten frontend files
plus one `tasks/` file. Every Python path named in the plan is byte-identical to its pre-commit
state, and `large_trade_fts` is still a registered history domain at
`websocket/history_api.py:848`.

### Q2 - the orderflow tape does not read `OVERLAY_DOMAINS`

`OVERLAY_DOMAINS` is imported once, at `useOverlayData.ts:68`, used once at `:789`.
`useOrderflowHistory.ts:48-59` declares its own independent `DOMAINS` array, still carrying
`{ domain: 'large_trade_fts', kind: 'LARGE_TRADE_FT', cursor: 'ts' }` at `:52`. Removing the
chart's spec cannot reach the tape.

### Q3 - the persisted-settings path, and whether `defaultsRev` should have moved

It should not have, and the plan's reasoning survives scrutiny.

- `withOverlayDefaults` rebuilds every gear from a literal key set, so `ftBadges` is dropped
  wherever the coercer runs (`overlaySettings.ts:248-252`), with two prior retirements on the same
  mechanism as precedent.
- Bumping `defaultsRev` would have a real cost, not a neutral one: `OVERLAY_STORE_VERSION` is
  *derived* from it (`:146`), and the re-base rule at `:216` forces `cob` back to its default for
  every blob whose `defaultsRev` is not current. A bump to strip an inert key would silently turn
  the COB overlay back on for every user who had switched it off. Leaving the rev alone is correct.
- The residue that follows from that is inert: because the store version does not move, zustand
  runs no `migrate`, so an existing localStorage blob keeps `ftBadges` until the next
  server-settings apply passes it through `withOverlayDefaults` (`settingsSync.ts:134`). Nothing
  reads the key in either state.
- There is no server-side schema to break (R7).

### Q3 - the gear popover

`OverlayPopover.tsx:241-269`, the `largeTradesGear` case after the checkbox removal: NumberField,
GearLabel "SIZE MODE", Seg, NumberField. No orphaned divider, no empty row. Clean.

### The two deleted describe blocks

`follow-through star (operator 2026-07-26)` and `z-order split across the pins overlay (D77)` were
both correctly deleted - they pinned behaviour the operator ruled out of existence, so keeping them
would be pinning the defect. The plan's step-3 mutation pass is the right instrument and its result
(1 failed / 147 passed, the new test being the sole failure) proves no deleted test was silently
carrying the new property. F1 is not an objection to the deletions; it is that the *replacement*
does not reach the seam.

### Gates

| gate | command | result |
| --- | --- | --- |
| frontend tests | `npx vitest run` | 193 files, 2588 tests, **all passed**, exit 0 |
| typecheck | `npx tsc -b --force` | exit 0, zero bytes of output (`--force` so it could not report a cached up-to-date build) |

Both match the plan's recorded numbers exactly. `npm run build` deliberately not run: `frontend/dist`
is bind-mounted into the running caddy container and served to the public TLS edge.

Not checked: `npm run lint` cannot start in this tree (`@eslint-community/eslint-utils` missing from
`node_modules`, and `frontend/package-lock.json` is uncommitted from the other session), which the
plan already records and which is not this commit's doing.

## Review hygiene

Read-only with respect to source. The only file I wrote outside this report is `.gitignore`, adding
`!docs/ft-star-removal-review.md` as instructed; `git check-ignore -v` confirms the negation matches
and `git status` lists the report as untracked rather than ignored. Nothing committed.

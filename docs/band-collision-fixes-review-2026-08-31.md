# Band-collision fixes review (F1-F5), 2026-08-31

```
STATUS: complete
LAST UPDATED: final pass done - verdict, one confirmed finding (R-1), refuted
  list, clean list and the could-not-verify list are all on disk below.
TOOLS: Bash tool DEAD on this host (echo hello, git rev-parse HEAD, pwd all returned
  empty output, three probes). No PowerShell tool exists in this agent's function set,
  so there is NO working shell. Read/Grep/Glob/Write work. Consequences: cannot run
  vitest, tsc, git show, or apply any mutant. EVERY finding in this report is ANALYTIC.
  Citations are against the WORKING TREE, not against f8989679, because git show is
  unavailable; the five commits newer than the fix set in the start-of-session git
  snapshot (8e3a248d, a4663b2e, 48d0ea0e, 5c0eb448, 490a3360) have docs/tasks/python
  subjects, so frontend drift is unlikely but is NOT verified.
CHECKED: ChartEngine.ts sameMark/hitUnder/samePublished/resolveMarkerHover/draw-tail
  re-resolve (:120-131, :784-814, :1517-1520); ChartEngine.test.ts hover harness,
  imports, and the F1 describe (:2507-2755); pins.ts constants, makePinsOverlay wiring
  (:140-165), drawNewsPins covered path (:505-600), coveredGroups (:610-626),
  drawBiasPins under push (:311-389); engine/types.ts MarkHit under member (:262-279);
  draw.test.ts spy clip model (:55-201), D482 draw block (:1321-1442), hit-index cover
  block (:2498-2644), rect/clip-count arms (:744-760, :1001); markerCardContent.ts
  bias under block (:170-217) and parseRelease (:62-77); markerCardContent.test.ts
  covered-release block (:319-395), helpers and imports; useMarkerInfo.ts show() path
  (whole file); docs/work-inventory.md D481+D482 rows (F3 record and supersession);
  tasks/band-collision-plan-2026-08-31.md (whole); grep for all consumers of `.under`,
  `sameMark` and `makePinsOverlay` across frontend/src.
CONFIRMED: R-1 [minor] - F5 test gap: the "restore dropped" clip-leak mutant at
  pins.ts:565 survives the whole suite analytically.
OUTSTANDING: nothing. Everything checkable without a shell is checked; what a shell
  would have added is in "What I could not verify".
```

Scope: the five fixes for findings F1-F5 of `docs/band-collision-phase-review-2026-08-31.md`
(committed 490a3360). Review pinned to commit f8989679 by the dispatch; see TOOLS for why
citations are working-tree. Steps A/B/C of the plan are out of scope and were not re-reviewed.

Commits in scope: F1 red 58c251ef / green d28f6f55; F2 test-only 94aec92f; F3 record-only
f8989679; F4 red 64a96e25 / green 969f22fc; F5 red 381b6c36 / green fa05bd61.

## Verdict

**APPROVE WITH MINORS.** All five fixes close their findings, not just symptoms; one minor
test gap (R-1). Every claim here is ANALYTIC - no shell existed on this leg, so no suite,
no tsc, no applied mutant and no `git show` ran. The repo's own rule puts a mechanical gate
above reviewer reasoning; the implementer's claimed gates at f8989679 (2444 passed / 188
files, tsc clean) are the mechanical half and were not re-run here.

Not an escalation: frontend draw and hover code only, no irreversible operation, no
emission path, and this is a fixes leg rather than a whole-plan close.

**Cull: 10 raw candidates -> 1 verified (R-1), 9 refuted.**

## Findings table

| # | severity | where | what |
|---|---|---|---|
| R-1 | minor | `frontend/src/features/chart/overlays/pins.ts:565` / `draw.test.ts` D482 block | the clip-RESTORE is pinned by no arm: deleting `if (hidden) x.restore()` survives every arm analytically, while the identical defect class on the conviction clip has its own arm (`draw.test.ts:750-761`) |

## Per-finding review

### F1 - `samePublished` ignored the covered release. CLOSED, and the fix is right. ANALYTIC

- Code: `ChartEngine.ts:129-131` (`hitUnder`, narrowing to the bias member rather than
  widening `HoverHit`, as the plan specified), `:812-813` (the added
  `&& sameMark(hitUnder(p), hitUnder(h))` clause). `sameMark` (`:120-124`) widened to
  accept `undefined` on either side.
- The widening is safe (dispatch item 5): `undefined === undefined` short-circuits true
  at `:121`; an array against `undefined` falls to the `Array.isArray` check and returns
  false. The clause is ADDITIVE (an extra `&&`), so it can only make fewer pairs equal
  than before the fix, never more - two genuinely different hits cannot become equal
  through it. `sameMark` is module-private with exactly two call sites (`:812`, `:813`),
  both inside `samePublished`; grep over `frontend/src` finds no other consumer.
- End-to-end: the draw-tail re-resolve (`:1517-1520`) recomputes the hit against the
  frame's fresh index, the new clause republishes on an under change, and
  `useMarkerInfo.ts:69` rewrites the card DOM unconditionally on every publish (no memo
  keyed on mark identity), so the republish actually reaches the trader. Both phase-review
  failure scenarios (release appears under a held card; release leaves while claimed)
  are closed by the same clause and each has its own arm.
- No per-frame flicker regression: `newsGroups` builds groups around the store's own
  stable `NewsPinLive` objects with a deterministic sort, so steady-state under arrays
  compare equal element-wise; the control arm (`ChartEngine.test.ts:2743-2754`) pins it.
- Arms (`ChartEngine.test.ts:2682-2755`): appear, leave, same-length replace, plus the
  rebuilt-array control. Traced against the three claimed mutants: dropping the clause
  dies on arms 1-3; reference-compare (`hitUnder(p) === hitUnder(h)`) passes arms 1-3
  and dies on the control ALONE, matching the plan's claim. The fixture builds a fresh
  hit and mark array per push around a stable `emission` const, which is the fixture
  defect the plan says its control caught, fixed.

### F2 - cover keyed by the capsule's bar. TEST-ONLY close is CORRECT. ANALYTIC

- The "code was already right" claim (dispatch item 1) checks out two independent ways:
  the working tree has `out.set(ci, g)` (`pins.ts:620`; was `:610` pre-F5 - the F5 clip
  block above it added lines) with the consumer reading `covered?.get(idx)` at the
  capsule's own bar (`pins.ts:377`); and the phase review, written against the PRE-fix
  tree (df8794d4), quotes `out.set(ci, g)` as the code it reviewed and itself states
  "the code is correct". No code commit exists for F2, consistently.
- The new arm (`draw.test.ts:2615-2624`) is a true cross-bar cover: bias ts 200 -> bar 1,
  news ts 300 -> bar 2, slot 1.4px -> |2.8 - 1.4| = 1.4 <= 3.5. Under the mutant
  `out.set(ni, g)`: the map keys bar 2, `covered.get(1)` returns undefined, the pushed
  bias hit carries no `under`, and `hit.under?.map(...)` is undefined against
  `[news.key]` - the arm fails. The news pass reads only `covered.values()`, unaffected,
  so `hits` stays length 1 and `hits[0]` stays bias: the arm is the ONLY thing that
  dies, matching "survived 243 tests before the arm and dies alone after it".
- The arm pins behaviour (which release rides which entry at a cross-bar cover), not
  the implementation.

### F3 - record only. PRESENT and complete. ANALYTIC

- `docs/work-inventory.md:510` (D482 row): the reasoning cell carries the explicit
  correction ("That sentence is CONDITIONAL on the card existing... Corrected 2026-08-31
  by the phase review's F3"), the markerInfo mechanism with cites, the rejection of the
  glyph-when-pushHit-absent alternative on two stated grounds, and the
  what-would-make-me-wrong cell carries the toggle-usage trigger ("markerInfo turning
  out to be turned off far more than its default suggests"). Matches what the plan's
  STATUS block claims f8989679 carries. D481's row (`:509`) carries the superseded-by
  pointer.

### F4 - the surprise on a covered release. CLOSED, and the edge cases hold. ANALYTIC

- Code: `markerCardContent.ts:197-208`. Two spans - `{name} · ` untoned, then the
  `parseRelease` span carrying the tone - so the tone sits on the reading and the name
  stays neutral context (dispatch item 4's tone check); pinned by the tones arm
  (`markerCardContent.test.ts:367-372`, expecting `[null, 'bull']`, and the `tones`
  helper at `:116` maps `tone ?? null` so the two-span shape is what it reads).
- Unit-mismatch guard: routed through the same `parseRelease` the news card uses
  (`:62-77`), which fails closed on suffix mismatch, unparseable text, empty string and
  null; the covered line then prints the bare name with no dangling separator, because
  the ` · ` lives in the branch that only runs when the surprise exists (arm `:374-384`).
- `hit.under` present-but-empty is unreachable through production: `NewsGroup` is a
  non-empty tuple (`overlays/data.ts:188`) and every runtime group starts life as `[p]`
  (`pins.ts:659`). The section can never render its `release this bar` label with zero
  rows under it.
- Ordering: the release block is spread LAST in `rows`, after level, narrative and
  collapsed-group lines; the arm at `:386-390` pins the emission reading first.
- Mutant trace: dropping the surprise append dies on `:361-365` (and `:339-343`);
  collapsing to one toned string dies on the tones arm alone; breaking the fail-closed
  branch dies on `:374-384`. Consistent with "3 of 3 killed, TWO by exactly one arm".
- Scope: the surprise span alone, not the full `Actual · Fc · Prev` block - exactly the
  operator-ratified recommendation, no drift.

### F5 - clip the covered tablet to its lip. CLOSED; nesting balanced; ONE test gap. ANALYTIC

- Code: `pins.ts:551-556` (save + `rect(X - NEWS_W/2 - 1, top - 1, NEWS_W + 2,
  NEWS_LIP + 1)` + clip), restore at `:565`. Geometry: the clip spans y = top-1 to
  top+NEWS_LIP, whose bottom edge is exactly the capsule's top edge (band offset 1,
  and the arm at `draw.test.ts:1374` pins that equality), and x covers the 1px stroke
  both sides. The silhouette is cut, not re-pathed, so the bottom corners stay square.
- Nesting, all paths (dispatch item 3): three save/restore pairs in the loop body, each
  keyed on a per-iteration const - the root block's own pair (`!hidden`, `:530`/`:541`),
  the noprint pair (`:545`/`:598`), the hidden clip pair (`:552`/`:565`). For
  hidden+noprint the order is save(noprint) -> save(clip) -> restore(clip) ->
  restore(noprint): properly LIFO, and a noprint covered tablet correctly draws its
  faint lip at 0.35 inside the clip. hidden+hovered changes nothing (`isHovered` only
  feeds the `!hidden` root block). Balanced on every path.
- Arms: fill clipped to LIP (`:1366-1375`), stroke clipped with it (`:1377-1383`),
  uncovered control unclipped (`:1385-1389`). Mutant trace: clip dropped dies on the
  fill arm; restore moved BEFORE the stroke dies on the outline arm ALONE (the spy
  records the live clip per stroke), matching the plan's claim and justifying the spy's
  new `strokeClips`; wrong rect dies on the LIP equality; clip applied to the uncovered
  tablet dies on the control. The spy's clip model (replacement, riding save/restore,
  `draw.test.ts:104-160`) is sufficient for all of these and says so in its own comment.
- **The gap (R-1, minor):** no arm kills DELETING the restore at `:565`. Traced against
  every fixture that reaches the covered path (the D482 draw block, `:1267`, and the
  hit-index cover arms): with the restore gone, `fillClips[0]`/`strokeClips[0]` still
  read LIP, the uncovered control never takes the branch, the hit arms read no clip
  state, and the file's only depth-0 arm (`:757`) draws bias without news. On a real
  canvas the leaked clip crops everything the frame draws after the pins overlay
  (`ChartEngine.ts:1427` runs overlays with no save/restore wrapper) to a 13x6 band
  rect - the identical defect class the conviction-clip arm at `:750-761` was judged
  worth its own arm for. Smallest fix, test-only: one assertion on the existing
  `both([econ()])` fixture, e.g. `expect(s.depth).toBe(0)` or
  `expect(s.fillClips[1]).toBeNull()` (the capsule's ground fill). The code is correct.

## Interactions checked (dispatch item 3 and 6)

- F5 x F1: none - draw-only against publish-equality.
- F4 x F1: a republish re-renders the release lines through the same
  `markerCardContent`, so card and screen stay agreed.
- F2's keying x F1's `under`: one group max per capsule (the phase review's R1
  one-to-one property, untouched by the fixes).
- F5's new `rect()` call against pre-existing rect-count arms: the arms that count
  rects (`:744`, `:747`, `:1001`, `:760`) all use fixtures with no covered tablet, so
  none changed meaning.
- Imports for the new arms exist: `NewsGroup, NewsPinLive` at `ChartEngine.test.ts:18`,
  `NewsPinLive` at `markerCardContent.test.ts:17`; helpers `text`/`tones` (`:115-116`)
  and `emission` (`:241`) are defined; `TS_LATER`/`CLOCK_LATER` (`:41-42`) match the
  release fixture's ts. Nothing visible that `tsc -b` would refuse (unrunnable here).

## Refuted (9)

1. **"The under clause could make the card republish every frame"** - group members are
   the store's own stable objects and `newsGroups`' sort is deterministic, so
   element-wise `sameMark` holds across frames; the F1 control arm pins it.
2. **"`sameMark`'s widening could equate two different hits elsewhere"** - the function
   is module-private with exactly the two `samePublished` call sites, and the new
   clause is additive.
3. **"`hit.under` could be present but empty and render a bare label"** - refuted at
   the type level (non-empty tuple) and at the production construction site
   (`pins.ts:659`).
4. **"The F2 arm might be killed by hit-count side effects rather than the keying"** -
   the mutant leaves `covered.values()` unchanged, so hits stay length 1 and only the
   `under` assertion dies; the arm is load-bearing on its own.
5. **"'release this bar' reads singular over two releases"** - it is the plan's §2.4
   item 3 wording verbatim, product prose the operator ratified; not a defect of this
   fix set.
6. **"parseRelease tones a smaller jobless-claims actual as a bear miss"** - true but
   pre-existing news-card behaviour under DECIDED 15/16 of the news-mark plan; F4's
   requirement was consistency with the news card, which reusing the one function
   guarantees.
7. **"F2's cited pins.ts:610 is stale"** - the working tree has `out.set(ci, g)` at
   `:620` because the F5 clip block added lines above it; same function, same line of
   code, nothing to fix.
8. **"The clip rect could be off by one at an edge"** - checked the arithmetic: sides
   at +/-(NEWS_W/2 + 1) cover the half-pixel stroke spill, top at top-1 covers the top
   edge stroke, bottom lands exactly on the capsule's top edge; the arm at `:1374`
   pins the bottom edge.
9. **"hidden+noprint could unbalance the save/restore stack"** - traced all four
   hidden x state combinations; strictly LIFO (see F5 section).

## Checked and clean

- F1's fixture builds fresh arrays around a stable `emission` const, so the control is
  honest (the plan's own fixture defect is fixed in the committed arms).
- `hitUnder` narrows on `h.kind === 'bias'`; BandHit kinds (level/cob/roll) fall to
  undefined; `NewsGroup` is assignable to `HoverHit['mark']`.
- The F1 republish does not disturb hover-rule keying (`useMarkerInfo.ts:66` keys on
  the bias lead's code, which `under` does not change), so no invalidate loop.
- Gear wiring unchanged: `covered` stays null unless both sides are drawn
  (`pins.ts:159-160`), and both gear controls in the D482 block still hold.
- F5 changes nothing for the uncovered tablet or partial overlap (the clip block is
  `hidden`-gated; the control at `:1385` pins it).
- No silent scope drift on any of the five: each fix matches the plan §7 spec and the
  operator-ratified option (F3 option 1, F4 surprise-span-only).

## What I could not verify

No working shell (see TOOLS), so none of the following ran here, and every claim above
is analytic:

- `npx vitest run src/features/chart/` (plan claims 2444 passed across 188 files at
  f8989679) and `npx tsc -b`.
- Any mutant application, including my own R-1 (predicted: SURVIVES) and the plan's
  claimed kills (F1 3/3, F2 1/1 post-arm, F4 3/3, F5 4/4). The one mechanically
  confirmed mutation on record is F2's, run by the implementer per the plan's STATUS
  block, with the revert proved by `git diff --numstat` there, not here.
- `git show f8989679:<path>` - all citations are working-tree; the five commits after
  the fix set in the session-start snapshot have docs/tasks/python subjects, so
  frontend drift is unlikely but unproven.
- The red/green commit split (each red committed alone) for 58c251ef, 64a96e25,
  381b6c36, and the per-commit file lists in the dispatch's table.
- Vale on changed prose.

---

## Adjudication, 2026-08-31, by the implementing session

**R-1 ACCEPTED, MEASURED, and CLOSED at `ff3e62a7`. The prediction was exactly right.**

The leg predicted its own mutant would survive and could not run it. It was run here:
deleting `if (hidden) x.restore()` from `drawNewsPins` **survived all 397 arms** across
`draw.test.ts`, `markerCardContent.test.ts` and `ChartEngine.test.ts`. Reverted, the arm
added, the mutant re-applied, and it is then **killed by that arm alone**, 1 of 161 in
`draw.test.ts`. `pins.ts` is byte-identical to `fa05bd61`; `git diff --numstat --
frontend/src` shows the test file and nothing else.

The consequence claim was checked rather than taken: `ChartEngine.ts:1427` is
`for (const o of this.overlays) o.draw(dc);` with no `save`/`restore` around it, and the
flash ring at `:1430` draws after it. So a leaked clip really does crop the capsule drawn
immediately after, the flash ring, and the rest of the frame.

**What this cost, and it is the lesson rather than the finding.** This is the second time
in one phase that a mutant outlived a set of arms each of which looked sufficient, F2
being the first. Both times the arms read **one index of a recorded sequence**, so they
measured the value under test and never the state the pass left behind. F2's arms asserted
`under` only where the capsule and the tablet shared a bar; F5's asserted `fillClips[0]`
and `strokeClips[0]`, which are the clipped tablet whether or not the clip is ever given
back. 🔑 **Assert the balance, not only the entry.** The generalisation of F2's own lesson,
recorded in its commit as *vary the key where a value is used as a map key*, is the same
shape: vary the axis the arm is blind on.

**The leg's blindness was reported rather than asserted past, which is why R-1 cost one
command instead of a diagnosis.** It labelled every claim ANALYTIC, named the one command
worth running, and stated its prediction. That is the correct behaviour for a gate with no
instrument, and it is what made the finding actionable. ⚠️ **Two review legs in a row now
have run on this host with a dead `Bash` and no `PowerShell` tool.** The second leg had no
shell at all rather than a broken one, since `PowerShell` is not in `opus-phase-reviewer`'s
function list. That is a structural gap in the reviewer definition, not a flake, and it is
raised as such rather than carried as a schedule item.

**Refutations 1 to 9 accepted**, and refutation 7 is worth keeping visible: the phase
review's `pins.ts:610` citation for F2 is now `:620` in the working tree because the F5
clip block added lines above it. Same function, same line of code. That is exactly the
drift the citation rule exists for, and it resolves with `git show 490a3360:<path>`.

**Nothing else in the report requires a change.** No blocker, no major, and the one minor
is closed, so the verdict stands as APPROVE WITH MINORS with the minor discharged.

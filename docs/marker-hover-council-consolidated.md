# MH9 council, consolidated

Two legs, dispatched concurrently on the same brief against `b060899d..087235a7`,
`frontend/src/features/chart` only.

- **Opus leg** (`opus-reviewer`, Opus 5 max): `docs/marker-hover-council-opus.md`, saved
  at `a73c6f1a`. Verdict NEEDS-FIXES, blockers O1 and O2.
- **Codex leg** (`gpt-5.6-sol`, `model_reasoning_effort=xhigh`, read-only):
  `docs/marker-hover-council-codex.md`. Verdict NEEDS-FIXES, six blockers.

**Both legs cleared the two constraints the brief named as automatic blockers.** The D22
seam holds: one canvas, one post-price pass, no second surface anywhere in the range. The
perf gate holds: `useMarkerInfo.ts` carries no React state and the card is written through
`writeMarkerCard` and `style` alone.

**The council was worth running as a council.** Each leg found blockers the other missed
entirely, and the overlap is only three findings out of eleven. Opus alone found both of
the defects a trader would have seen on the first page load; Codex alone found the
containment deviation and the unpinned page integration.

## What I verified myself

Every finding below carries my own verdict, not the leg's. A leg's severity is recorded
where it differs from mine. Nothing here is taken on the reviewer's word.

| # | Leg | Verdict | Finding |
|---|---|---|---|
| **C1** | Opus O1 | **CONFIRMED, blocker** | The card never hides. `chart.css:374` is `.mkcard { display: flex }`, author origin, and it beats the UA `[hidden] { display: none }`. `MarkerInfoCard.tsx:44,59,90` use the `hidden` attribute as the ONLY hide mechanism, and `[hidden]` matches nothing anywhere in `frontend/src` (grep, zero hits). An empty bordered box with the card's shadow sits on the chart from first paint and parks at the last card position after every clear. |
| **C2** | Opus O2 | **CONFIRMED, blocker** | Five of seven GEX lines card as `GEX WALL`. `gex.ts:57,65` push the two walls and `gex.ts:86` pushes the top-5 ladder strikes, all three under `cls: 'gex'`; `markerCardContent.ts:76` keys the label off `cls` alone. The ladder rows already carry a distinct descriptor (`GEX - <signed>` against `CALL WALL - <signed>`), so the card contradicts its own detail row. GEX is on by default. |
| **C3** | Codex 1, Opus O3 | **CONFIRMED, blocker** | A visible card is not cleared when the geometry moves under it. `setBars` (`:259`), `setView` (`:269`), `applyLiveView` (`:287`) and the `ResizeObserver` (`:243`) all invalidate and redraw without clearing. **The codebase already states the principle at one site**: `handleWheel` (`:917`) clears with the comment *"the marks move under the pointer; the card would lie"*. That is the same reasoning, applied at one of the five places it holds. |
| **C4** | Codex 2 | **CONFIRMED, spec deviation** | `cardPlacement.ts:37-38` clamps the low edge last on purpose, so a card larger than the plot keeps its top-left corner and overruns the far edges. The spec is unconditional at `docs/work-inventory.md:2660,2662`: *"never leaves the plot"*, *"Never overlaps the price gutter or the time axis"*. The code comment records the trade and `cardPlacement.test.ts:190` pins it, so this is a deliberate reading rather than an oversight, but it is a reading the spec does not authorise and no `Dnnn` records it. |
| **C5** | Codex 3, Opus O4 | **CONFIRMED, real** | Placement avoids the mark's CENTRE, not the drawn disc. `clears()` (`cardPlacement.ts:48`) is a point test and `useMarkerInfo.ts:45` discards `HoverHit.r`. Both legs computed the same failure independently and got the same number: the card's nearest corner sits about 17 px from the centre, inside any bubble at or above roughly 60% of the visible maximum. |
| **C6** | Opus O6 | **CONFIRMED, minor** | A right-click leaves the card up: `ChartEngine.ts:790` returns on `e.button !== 0` ahead of both clear sites. Not on MH6's suppression list, so a gap rather than a spec miss. |
| **C7** | Opus O5 | **CONFIRMED, minor** | Absorption pins draw as squares and hit-test as discs, so the corners are unreachable past about `r > 7.24`. The square is pre-existing; the HIT TEST is MH1b (`pins.ts:8-10` cites it and D453), so the MISMATCH is this sprint's and mine. Corrected 2026-08-28: my "not introduced by this sprint" was true of the shape and false of the defect. Magnitude scales with the pin. Static mode is `STATIC_PX = 8` throughout (`pins.ts:31`), corner at 11.31 against a hit radius of 11, so a 0.31 px sliver. Relative mode reaches `r` 22 (`format.ts:34-38`), corner at 31.11 against 25, so a 6.1 px dead band on the largest pins, which are the highest-volume absorptions. |
| **C8** | Opus O7 | **CONFIRMED, hygiene** | `destroy()` does not cancel `markerHoverRaf`. Provably harmless behind the `disposed` guard and the nulled sink; recorded, not urgent. |
| **C9** | Codex 5 | ~~PLAUSIBLE~~ **REFUTED 2026-08-28** | A history row admitted with a non-empty `outcome` but an omitted `state` reaches `reactionBadge('')`, so the card reads `SUPPORT` where it should read `SUPPORT HELD`. The serializer contract Codex could not close is closed below, and it refutes the finding. |

## What I refuted

| Leg finding | Why it does not stand |
|---|---|
| **Codex 4, blocker: added comments break the three-line budget** (`chart.css:366`, `ChartEngine.test.ts:2573`, `ChartPage.settings.test.tsx:93`) | **The gate is Python-only.** `scripts/comment_budget.py:232` diffs `-- "*.py"`, so no CSS or TypeScript file is in scope, and none of the three cited files can violate it. **The fault is mine, not the reviewer's**: my brief quoted the budget without its scope, so Codex applied a real rule to files it has never governed. A brief that states a constraint has to state what it binds. |
| **Codex, nobody asked for: the six DE-42 label-column toggles are unauthorised** | **Separately ruled work, not unauthorised work.** Opus independently identified the same commits and reached the correct reading: `975c346a` (D456), `0d1e628d` (D459), `ef0cc53a` (D462), `eef53702` (D463) and `2d2f8514` are other ruled items that landed in the same range. **The composition error is mine again**: I handed both legs a commit range rather than the sprint's own commits, so five unrelated rulings were inside the scope I asked them to judge. The observation stands and is worth keeping: a revert of this range takes four unrelated rulings with it. |
| **Opus, apparent MH4 violation in the `lastSide` read** | Opus refuted this itself: ratified at `work-inventory.md:2468-2475` and confined to `net === 0`. Correct as shipped. |
| **C9, an omitted `state` under a non-empty `outcome`** | **The row Codex describes cannot be produced.** `core/booksmart_data_models.py:390` is `state = Column(Text, nullable=False)`, while `scenario`, which is the wire's `outcome`, is nullable at `:391`. So the column that would have to be missing is the one the schema requires, and the nullable one is the other half of the pair. `websocket/history_api.py:411-427` then emits both keys unconditionally, `"state": row.state` at `:424`. The two together close it: the persisted path admits no such row and the serializer omits no such key. Adding a guard would be error handling for an impossible scenario. **The fault is mine, not the reviewer's**: Codex was scoped to the frontend and the deciding fact is one grep away in Python, so the leg could not have closed it and my brief should have carried the boundary. I then wrote its limitation into the verdict as if it were the project's. |

## Test quality, consolidated

Both legs converged on the same shape: **the suite is green in places where it cannot see
the property it claims to pin.**

1. **No jsdom test can ever catch C1**, and Opus measured the control rather than asserting
   it: jsdom 29.1.1 returns `display: none` for `.mkcard[hidden]` and `flex` for a plain
   `.mkcard`, so it parsed the author rule and simply does not model cascade origin. Every
   visibility assertion in the sprint reads the `hidden` IDL attribute, so all of them would
   be green with the card fully visible on screen. The guard has to be a source-level one.
2. **`markerCardContent.test.ts:380-383` blesses C2**, pinning `GEX WALL` off a hand-built
   fixture, so the defect is not merely unpinned, it is asserted.
3. **The placement sweep models a disc as a point** (`cardPlacement.test.ts:144`), which is
   exactly the wrong property, and `:190` positively asserts the prohibited overrun in C4.
   A well-built harness measuring something slightly beside the requirement.
4. **No arm shows a card and then moves the geometry**, which is why C3 passes today.
5. **The real page integration is unpinned** (Codex 1): removing `useMarkerInfo` or
   `MarkerInfoCard` from `ChartPage.tsx` leaves every unit harness intact and the shipped
   page with no card.

## Verdict

**NEEDS-FIXES.** Three blockers to fix before this sprint closes: C1, C2, C3. Then C4 and
C5, which are spec deviations rather than crashes, and C6, which is one line.

~~C7, C8 and C9 are recorded and not fixed here: C7 and C8 are pre-existing and harmless,
and C9 needs a serializer fact neither leg could establish.~~

**Superseded 2026-08-28. All three of those calls were wrong, and none of them survived the
first check.** C8 came into scope as soon as C3 extracted the cancel helper, which is the
only reason it had been held. C7 is not pre-existing: the square is, the hit test is MH1b,
so the sprint created the mismatch. C9 is refuted outright, above.

**And the shape of the miss is worth more than the three items.** Every one of them was
parked in a sentence at the bottom of a report, and a report is not a register: nothing
sweeps this file, no `Dnnn` cites it, and the DEFERRED EVALUATIONS table at
`docs/work-inventory.md:611` has no row for any of them. D373 requires the row **in the turn
the deferral is taken**, and this is exactly the failure it names, which is that a probe
closing is the highest-risk moment for the rule: the conclusion reads as finished, so the
residue inside it is what escapes. Three items sat unowned for a day because the deferral was
recorded where the reader already believes the work is done.

## Closed 2026-08-28

**All nine confirmed findings are fixed or refuted, and the sprint's record is `D467`.** C1,
C2 and C3 landed first; C4 and C5, C6 and C8, and C7 followed, each with its failing test
committed alone ahead of the fix. C9 needed no code: `core/booksmart_data_models.py:390` is
`state = Column(Text, nullable=False)` on `LevelReactionModel`, and
`websocket/history_api.py:411-424` emits it unconditionally, so the row Codex described
cannot exist.

**Two things this report got wrong, both corrected in the direction of more work.** C7 was
called pre-existing and is not: the sprint's own hit test created the mismatch. C9 was
carried as PLAUSIBLE and is refuted outright. The second is a composition error of mine
rather than a Codex error, since that leg was frontend-scoped and the deciding fact is one
grep away in Python; the brief should have said so.

**And the premise check beat both legs on C7.** Auditing all six `pushHit` sites rather than
fixing the one site the report named found the signal arrow failing identically, which
neither leg reported.

⚠️ **The mutation pass then EARNED two arms rather than certifying the set**, and both
survivors were coverage gaps rather than equivalent mutants: the disc-aware overlap test was
load-bearing only on the clamp path, which no arm carrying a radius reached, and the
draw-end cancel is a cost guard whose every state effect is masked by `samePublished`. Both
are pinned now. Full derivation in `D467` and in `tasks/todo.md`.

**The two items `D467` left open are closed at `D468`, and one of them was not a wording
call after all.** The `CALL WALL` / `PUT WALL` retitle is rejected and not built: the title
would become a verbatim prefix of the descriptor line under it and would delete the only
token on the card naming the overlay. The C7 shape convention became a mechanism, a total
`Record<MarkShape, number>` that a sixth shape cannot be added to without stating what its
corners do.

⚠️ **Auditing the remaining shapes for that change found two more already under-declaring**,
which neither council leg reported and which the C7 fix itself had walked past: the reaction
flag's pennant tip at `s√1.25` and the stack/pull triangle's base corners at `5√2`. Neither
is a live defect, because the 3 px slop covers both at their fixed sizes. What they lost is
that the slop was spent on their own shape, leaving 2.06 px and 0.93 px of forgiveness where
every other mark has 3. **The reasoning that walked past them is in this repo's history and
is worth reading**: it asked whether the corner was REACHABLE, which the slop answers,
rather than whether the declaration was TRUE, which only the shape answers.

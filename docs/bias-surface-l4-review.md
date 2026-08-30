# Bias surface gate over layers 3 and 4

```
STATUS: in progress
LAST UPDATED: THE OPUS LEG IS COMPLETE AND IS WRITTEN BELOW IN FULL, before the
              Codex leg was looked at. Bash probed THREE times and dead every
              time (`echo council-bash-probe-9c4d`; `echo probe-two-9c4d && pwd &&
              git rev-parse --short HEAD`; `echo council-bash-probe-third-9c4d;
              pwd; git rev-parse --short HEAD`) - all empty, and none of those
              can legitimately return empty. The opus leg is therefore a STATIC
              review through Read and Grep only. NOTHING IN IT WAS EXECUTED.
              Note also: the Edit tool is disabled in this session, so this file
              is rewritten whole by Write on every checkpoint.
LEGS: opus: BLIND REVIEW WRITTEN IN FULL (static only, no command run)
      codex: pending
      codex run 1: raw output to be written to scratchpad/codex-leg-raw.txt and
      appended here verbatim by the caller
CONFIRMED: O1 O2 O3 O4 O5 O6 O7 O8 O9 (9 verified from 21 raw; 11 refuted, 1
           recorded as an adjudication of the brief rather than a code finding)
OUTSTANDING: the Codex leg, and the caller's adversarial re-verification of both
             legs. Two questions the opus leg could not settle are in its OPEN
             QUESTIONS section, and both need a command rather than a read.
```

## Scope

Final adversarial gate over **L3 and L4** of `tasks/bias-surface-plan-2026-08-28.md`, run as a
two-model council: Opus 5 at max and Codex `gpt-5.6-sol` at xhigh, launched concurrently by the
caller so blindness is a property of the harness rather than of either leg's discipline.

- **Review revision:** `3552048a`. `frontend/src/features/chart` is byte-identical between
  `3552048a` and HEAD, measured before dispatch, so the working copy is the review revision for
  every file in scope.
- **L3, eight commits:** `935a0a30`, `695924eb`, `d87af4fc`, `96075950`, `4a3dfdd2`, `894d6b13`,
  `b1721010`, `bbfa10ec`.
- **L4, six commits:** `96a5675c`, `bd937dfe`, `0a8dddf7`, `8b13ab2f`, `d758e6f1`, `3552048a`.
- **Diff:** 1,742 lines over 17 files, `git diff '935a0a30^..3552048a' -- frontend/src/features/chart`.
- **Out of scope:** `frontend/src/features/heatmap` and `src/booksmart/**`, both changed by the
  peer session on this shared working tree since the review revision. L5 is dropped by operator
  ruling (D471) and is not built.

## Gates measured before dispatch

| gate | result |
|---|---|
| `cd frontend && npx tsc -b` | exit 0, no output |
| `cd frontend && npx vitest run src/features/chart` | 45 files, 853 tests, all passed, exit 0 |
| L4 close, chart + intel + store | 79 files, 1,204 tests, all passed |
| L3 mutation pass | 15 mutants, 14 killed, 1 equivalent (**M1 survived**) |
| L4 mutation pass | 13 mutants, 12 killed, 1 equivalent (**N13 survived**) |

## Environment note handed to both legs

The main thread's **Bash tool is dead in this session**, measured twice on commands that cannot
return empty. Two earlier legs on this plan ran with a dead Bash and neither said so until the
end of its report. Both legs were instructed to probe Bash as their first action and to declare
the result in their first line.

---

## Opus leg, blind

**Bash is DEAD in this leg too.** Probed as the very first action with
`echo council-bash-probe-9c4d` -> empty; again with
`echo probe-two-9c4d && pwd && git rev-parse --short HEAD` -> empty; and a third time mid-review
with `echo council-bash-probe-third-9c4d; pwd; git rev-parse --short HEAD` -> empty. None of those
can legitimately return empty. **Every claim in this leg is a static read of the source through
`Read` and `Grep`. Nothing was executed: no test, no build, no `git`, no runtime probe.** The
commands I wanted to run are listed at the end, with what each one would have settled.

### Cull

**21 raw -> 9 verified, 11 refuted, 1 recorded as an adjudication of the caller's brief rather
than as a code finding.**

Refuted, with the evidence that killed each one, so none of them has to be re-derived:

| # | candidate | refuted by |
|---|---|---|
| R1 | N13's equivalence is wrong; the real clear path is gated on `markerShown` and the stub is more permissive than production | The stub **does** re-publish the null (`useMarkerInfo.test.tsx:85`, with a comment saying why), and the ordering the plan cites holds: `ChartEngine.ts:764` sets `markerShown` before `:770` publishes, so a non-null hit always reaches `show` with the flag already true and `:805`'s gate always lets the clear through. Only two sink call sites exist (`:770`, `:808`). |
| R2 | M1's equivalence is wrong; some reader consumes an emission's `entryPrice` | Three reader sites in non-test source, all guarded. `useOverlayData.ts:230,233` sits after the `episodeEmission` early continue at `:216-228`. `SignalBoard.tsx:206` is inside the else-branch of `signal.episodeEmission ? ... : ...` at `:195-215`. `SignalBoard.tsx:277` is inside `placement !== null` at `:272`, and an emission's `to_signal()` carries no `placement_path` key at all. `useSignalRange.ts` is a time-range hook and reads no price. |
| R3 | `placeCard` is handed a bias anchor at `y = H - padB + 7.5`, which is BELOW `plotRect`, so the card mis-places | Worked through `cardPlacement.ts:42-78`. `off = 12 + 6.5`; `aboveY` lands inside the plot for any normal pane, the `y` selector at `:60` picks it, and `clears()` at `:64-69` returns a 18.5px separation against `r = 6.5`. Placement is correct and the card sits above the band. |
| R4 | A NaN conviction makes `x.rect(..., NaN, ...)` and silently drops the fill | `signalCard.ts:78` is `finiteNumber(raw.conviction)`, so the field is null or finite. Null skips the whole block at `pins.ts:254`. |
| R5 | `bKey` (`useOverlayData.ts:423-437`) joins on `:` and `|`, and `reasoning` is free text, so two different bias sets can collide | The reasoning grammar is `episode_emission.py:65-74` plus the ledger changelog at `ledger.py:397-400`. Neither can emit `|`, and `code` leads every record, so a collision needs a `|` that cannot arrive. Unreachable. |
| R6 | `pinsGear.bias` defaults false with no `OVERLAY_DEFAULTS_REV` bump, so a persisted gear is a migration defect | A NEW key legitimately falls back to its default: `overlaySettings.ts:288` is `bias: bool(pn.bias, d.pinsGear.bias)` and `:165` is `bias: false`. Fresh and persisted agree. D461's reasoning holds. |
| R7 | hover -> redraw -> end-of-draw re-resolve -> hover is unbounded | `setHoveredMark` returns whether the value moved (`hoveredMark.ts:21-25`) and `useMarkerInfo.ts:39` hangs the `invalidate()` off that return. The second pass compares equal and stops. Pinned by the arm at `useMarkerInfo.test.tsx:313-323`, which the plan records as killing N2 and nothing else. |
| R8 | The capsule is drawn outside `plotRect`, so it is not hoverable at all | `hitMark` (`ChartEngine.ts:533-547`) and `pickHit` (`hitIndex.ts:70-85`) apply no plot clamp, and `queueMarkerHover` (`:737-749`) records the raw canvas-relative pointer with no Y bound. The pad band is hittable. |
| R9 | Toggling the marker-info setting off while a bias card is up leaves the tether extended forever, because `resolveMarkerHover` early returns at `:762` without clearing | `setMarkerInfo` (`:312-316`) calls `clearMarkerInfo()` on the false transition. Closed. |
| R10 | A pan drag sets `dragging`, `markerHoverLive` goes false, and the tether is stranded | `handlePointerDown` calls `clearMarkerInfo()` at `:847`, **before** `dragging` or `clientOwnsPointer` is set at `:848-858`. The comment at `:845` says this is deliberate. Closed. Same for `mouseleave` at `:221-227`. |
| R11 | Escape strands the tether | `clearMarkerCard` -> `clearMarkerInfo` -> publish null -> `show(null)` -> `hover(null)`. Pinned indirectly by the arm at `useMarkerInfo.test.tsx:333-341`. |

### The two named survivors

Both classifications are **correct**. I attacked each one and neither broke. What follows is the
verification, then the residue each one leaves.

#### M1 - equivalent, and the classification stands

M1 is the step-8 parser mutant: give an emission the confirming level as its `entry_price`
(`signalCard.ts:54`). The plan's recorded reason is *"NOTHING on the emission path reads that
field"*. That is true, and it is now enumerated rather than asserted: the grep for `entryPrice`
over non-test frontend source returns exactly three reader sites, and R2 above walks each one to
its guard.

Two things I did not accept, and one of them is worth carrying (**O9**, below): the survival is
**over-determined**. `useOverlayData.test.ts` seeds `SignalCard` objects directly in camelCase
(`:167`, `:181`, `:194-195`), so it never calls `parseSignalCard` at all. M1 mutates
`parseSignalCard`. So the step-8 arm the mutant was written for **could not have observed M1 under
any semantics**, and the survival therefore says nothing about that arm's strength. The plan reads
the survival as evidence for the semantic proposition and reaches the right answer, but from a run
that could not have distinguished the two causes. What actually measured the arm was `a8cde213`
(the L2 fixture that had no trade geometry, so the board took the right branch by accident) and
M1b. That correction is on record in the plan at the twenty-fifth write and it is the right one;
the residue is only that the mutant did not do the work it is credited with.

#### N13 - equivalent, and the classification stands. The caller's brief misnames its site

The plan (twenty-seventh write, lines 101-116) records N13 as *dropping `hover(null)` from the
**armed-tool** branch*. **The council brief handed to this leg describes it as the `hit === null`
branch.** Those are different lines and only one of them is equivalent:

- On the `hit === null` branch (`useMarkerInfo.ts:43-47`) the mutant is **killed twice over** by
  `useMarkerInfo.test.tsx:333-341`, which asserts `getHoveredMark()` is null and `redraws === 2`.
- On the armed-tool branch (`:54-57`) the mutant survives, and the plan's cited reason is exactly
  right. I re-derived it: `clearMarkerCard()` -> `clearMarkerInfo()` -> the `!markerShown` gate at
  `ChartEngine.ts:805` passes because `:764` set the flag before `:770` published -> the null
  re-enters `show` -> branch 1 -> `hover(null)`. The `invalidate()` still happens, one step later,
  inside the same synchronous task. Genuinely equivalent.

I also checked the thing that would have made the equivalence an artifact of the harness: the stub
at `useMarkerInfo.test.tsx:80-86` publishes the null unconditionally, where production publishes it
only when `markerShown` is true. That is *more* permissive than production, which is the direction
that manufactures false equivalence. It does not here, because the ordering makes `markerShown`
unconditionally true on that path. The plan cites that ordering rather than asserting it, which is
the correct treatment, and the "keep the line" ruling at `:110-116` is right.

**So the finding here is about the brief, not the code.** A reader of the brief alone would go
looking at the wrong line and find a mutant that three assertions kill, and would then conclude the
mutation record is wrong. It is not.

### Verified findings

Ranked by the brief's rule: a wrong capsule, tether or card value is a false trading signal.
O1 and O2 can put a wrong claim on the chart. O3 destroys the mark at the moment it is read.

---

**[O1] [major] `frontend/src/features/chart/overlays/pins.ts:301` - the group sort is not a total
order, so the drawn DIRECTION of a collapsed bias group is decided by array arrival order, and the
two store paths order ties differently.**

*The line:* `for (const g of out.values()) g.sort((a, b) => b.ts - a.ts);`

*Why it is wrong.* `Array.prototype.sort` is required to be stable, so equal `ts` falls back to the
order the pins arrived in. The lead, `group[0]`, then decides everything a trader reads off the
mark: the capsule colour (`pins.ts:222`), the chevron direction (`:271` via `p.side`), the
conviction fill height (`:254-266`), the level the tether points at (`:226`), and on the card the
`BIAS LONG` / `BIAS SHORT` headline, its accent tone and the meter (`markerCardContent.ts:129-153`).

*The path where it breaks.* Timestamps collide at **one-second** resolution, not microsecond:
`to_signal()` emits `self.at.isoformat()` and the frontend runs it through `toEpoch` ->
`isoToEpochSeconds` (`signalCard.ts:21-25`), which yields epoch **seconds**. Two emissions in the
same second are then identical to the sort. Opposite sides in one flush is an ordinary shape:
`runner.py:733` iterates `pending.items()`, a `dict[side, at]` that can hold both `LONG` and
`SHORT`, and `_arm` fires per decision.

The two store paths then disagree on which of the pair leads:

- `signals.ts:143` `upsertCreated` prepends the new card and stable-sorts by timestamp desc, so on
  a tie the **live arrival** ends up first.
- `signals.ts:130-135` `mergeById` builds a Map (existing inserted first, incoming second) and
  stable-sorts the same way, so on a tie the **previously known** card is first.

So the same two emissions render as a bull capsule with an up chevron while the trader watches them
arrive, and as a bear capsule with a down chevron after a reload, product switch-back or any
`loadInitial`. Same data, inverted direction, no warning.

*Why no test catches it.* Every bias group fixture in the suite uses distinct timestamps -
`draw.test.ts:667` (200/250), `:676-677` (200/250), `:690` (200/300), `:743-744` (200/300),
`:754-755` (200/250). The mutation pass covered the sort's **direction** (M8 reversed to
oldest-first, M8b dropped for arrival order, each killed by two arms) and never its **totality**. A
tie has never been in a fixture, so the behaviour is unpinned in both the draw and the card.

*Suggested fix.* Make the comparator total on a field that is unique and deterministic on both
paths. `code` is `EPISODE_CODE_PREFIX + build_signal_code(...)` with a per-session sequence, so it
orders the same way `ts` does and never ties:

```ts
g.sort((a, b) => b.ts - a.ts || (a.code < b.code ? 1 : a.code > b.code ? -1 : 0));
```

Then add one arm with two same-`ts` opposite-side members asserting the lead, and one asserting
that `deriveSignalPins` fed from `upsertCreated` order and from `mergeById` order produces the same
lead. That second arm is the one that pins the actual defect.

---

**[O2] [major] `frontend/src/features/chart/useMarkerInfo.ts:89-93` - the effect cleanup never
clears `hoveredMark`, so a remount can paint an extended tether and a solid terminus at a price with
nothing hovering it.**

*The lines:*

```ts
return () => {
  window.removeEventListener('keydown', onKey);
  controller.setMarkerInfoSink(null);
  writeMarkerCard(host, null, null);
};
```

*Why it is wrong.* `hoveredMark` is a **module-level singleton** (`hoveredMark.ts:9`), so it
outlives every engine, controller, and React tree on the page. `ChartEngine.dispose()` nulls the sink
at `:696` without publishing a null, and this cleanup does not clear the singleton either. So the
last hovered emission's `code` survives teardown.

*The path where it breaks.* Trader hovers a bias capsule; `hovered = 'GCEP...'`. They navigate off
the chart page, or the chart remounts for any reason. On the next mount the first draw runs
`drawBiasPins`, reads `getHoveredMark()` at `pins.ts:218`, matches `p.code === hovered` at `:226`,
and draws the **extended** tether to `levelPrice` plus the solid `BIAS_TERMINUS` tick at that price
(`:240-250`), with no card up and no pointer anywhere near the mark. That is precisely the visual
the design reserves for "the trader is asking about this mark", rendered as an unprompted claim that
a specific price matters.

It is self-healing on the **first pointer move over the canvas** (the resolve publishes null,
`show(null)` clears it), which bounds the damage but does not remove it: the common case is
navigating back with the pointer still on the nav rail, so the stale tether is what the first paint
shows.

*The tell that this is a leak and not a design.* The test file resets the singleton itself:
`useMarkerInfo.test.tsx` carries `afterEach(() => { useChartToolsStore.setState({ tool: null });
setHoveredMark(null); })`. A module singleton that the harness has to reset between tests is one
that production has to reset between mounts.

*Suggested fix.* Add `setHoveredMark(null);` to the cleanup. No invalidate is needed, because the
engine is being torn down and the next mount draws fresh. Pin it with an arm that hovers a bias hit,
unmounts, and asserts `getHoveredMark()` is null - and note that arm only means something once the
`afterEach` reset is removed or the arm is ordered before it.

---

**[O3] [major] `frontend/src/features/chart/engine/ChartEngine.ts:1458-1461` - the crosshair time
chip is drawn after the overlays and paints an opaque box over 12 of the bias capsule's 13 pixel
rows, in the DEFAULT cursor mode, exactly when the capsule is being read.**

*The geometry, all of it verified by reading:*

- The capsule occupies `y` in `[H - padB + 1, H - padB + 14]` (`pins.ts:216` `top = H - padB + 1`,
  `BIAS_H = 13` at `:40`) and `x` in `[X - 9, X + 9]` (`BIAS_W = 18` at `:39`).
- The chip is `x.fillRect(X - 25, H - padB + 2, 50, 15)` in **opaque `C.bg3`**, then a `C.line`
  `strokeRect` over the same box, then the text. So it covers `y` in `[H - padB + 2, H - padB + 17]`
  and `x` in `[X - 25, X + 25]`.
- Overlays, including `drawBiasPins`, are drawn at `:1394`. The crosshair block runs at
  `:1422-1466`. **Later wins.**
- Both `X` values are `i2x(index)` of the same bar whenever the pointer is in the capsule's column,
  and the chip is 50px wide against the capsule's 18, so a one-slot difference does not save it.

*Why nothing suppresses it.* The gate is `this.cursorMode === 'cross' && this.hoverI >= 0 &&
this.hoverI < vn` (`:1423`), and `CHART_DEFAULTS.cursor` is `'cross'` (`chartSettings.ts:32`), so
this is the default mode rather than an opt-in. `hoverI` is computed from **clientX only**, with no
Y bound at all (`:723-725`), so a pointer down in the pad band over the capsule still yields a valid
index. The crosshair's other two pieces are correctly confined - the vertical line stops at
`H - padB` (`:1429`) and the price chip is gated on `hoverY` being inside the plot (`:1431`) - and
the time chip is inside neither guard.

*The consequence.* The moment a trader moves onto a bias capsule to read it, the capsule vanishes
under a time label: the side colour, the conviction fill, and the chevron all go. The card still
appears with correct content, and the tether above the band survives (it is drawn above
`H - padB`, and the chip starts two pixels below that). But the conviction fill - the whole point of
`pins.ts:254-266`, and a value the card renders only as a meter - **can never be read at the moment
of hover**. It is worse than that in passing: sweeping the crosshair across the chart blanks each
bias capsule as the pointer crosses its column, whether or not the trader is aiming at it.

*Why no test catches it.* `draw.test.ts` exercises `drawBiasPins` through a spy context in
isolation. The crosshair is engine code in a different pass and is never composed with the overlay
in any arm. This is the class of defect the brief names: each layer passed its own review and the
composition is wrong.

*Suggested fix.* This is a design collision, not a typo - two features claim the same axis band at
the hovered column, and F17 deliberately put the capsule there. The cheap correct fix is to make the
capsule draw **after** the crosshair, which the D22 single-pass seam permits since it is an ordering
change inside one pass rather than a second canvas. The alternative, moving the time chip when the
hovered column carries a bias mark, is worse: it makes the chip's position data-dependent. **This one
is a product decision about the axis band and belongs back with the operator rather than being taken
autonomously** - it is text-and-visual product surface, not a coding call.

---

**[O4] [major, test gap - no live defect] `frontend/src/features/chart/overlays/pins.ts:265` - the
`restore()` that ends the conviction clip is unfalsifiable, because the canvas spy's `clip()` is a
no-op with no stack, and no mutant in either pass targeted it.**

*The code.* `pins.ts:258-265` is `save()` / `beginPath()` / `rect()` / `clip()` / `capsulePath()` /
`fill()` / `restore()`.

*Why it is unpinned.* `draw.test.ts:93` is literally `clip() {}`. The spy models `save`/`restore`
for `globalAlpha`, the line dash and `strokeStyle` (`:59-70`) and for nothing else, and the plan
records adding the no-op deliberately (twenty-first write: *"The spy gained a `fillStyles` record and
a no-op `clip`"*). So the clip's **arguments** are pinned - `rectArgs` exists precisely so the fill
height can be read as the conviction - and its **lifetime** is pinned by nothing.

The L3 draw mutant set is M4, M7, M8, M8b, M9 (plan, twenty-fifth write) and the L4 set is N5 to
N11; N10 removes the save/restore around the **dash** at `:231`/`:239`, not this one. So this
`restore()` has never been mutated.

*What deleting it would do on a real canvas.* Clip regions intersect and do not reset. The first
capsule would leave an 18x13 clip installed for the remainder of the frame; a second bias mark would
intersect its own disjoint rect with that one, giving an **empty** clip. Everything drawn after the
first capsule - the remaining capsules, every later registered overlay, the flash ring, the whole
crosshair - would be invisible. Under the spy, every recorded fill, stroke and rect is byte-identical,
because the spy has no clip state to leak; the unbalanced `save` stack changes no recorded value
either, since `strokeStyle` is restated explicitly at `:268` before the next `stroke()`.

*Suggested fix.* Give the spy a clip stack that `save`/`restore` push and pop, and have `fill` and
`stroke` record whether the current clip is empty (an intersection of two disjoint rects). One arm:
two bias marks in view, assert the second capsule's fill is recorded. That single change also makes
every future clip in this file falsifiable. This is the same shape as the terminus bug the plan
records catching at the twenty-sixth write, where the spy did not restore `strokeStyle` the way a
real context does - the spy is the weakest instrument on this surface and it has now been wrong once
already.

---

**[O5] [minor] `frontend/src/features/chart/overlays/data.ts:145-146` and
`useOverlayData.ts:224-225,432-433` - `episodeType` and `confirmingAt` are write-only on
`BiasPinLive`, and the comment that justifies carrying them cites a layer that has been dropped.**

Grepped across all non-test frontend source: the only sites are the two that write them
(`useOverlayData.ts:224-225`) and the two that fold them into the redraw key
(`useOverlayData.ts:432-433`). `pins.ts` reads `side`, `code`, `levelPrice`, `conviction`, `ts`.
`markerCardContent.ts:125-155` reads `side`, `levelPrice`, `reasoning`, `conviction`, `threshold`,
`ts`. Neither field is read by anything that draws or prints. (`tapeEvent.ts:251` reads a different
`episode_type` off the tape wire shape, not off `BiasPinLive`.)

The justification at `useOverlayData.ts:420-422` is *"a bias mark's drawn surface grows across L3 to
L5, so a key naming today's fields is one that goes stale under the next layer"*. **L5 is dropped
by operator ruling (D471).** The premise is gone, so these are the change's own orphans under the
global instructions' §3 ("remove imports/variables/functions that YOUR changes made unused") and
this repo's "replace, do not accumulate". They cost a redraw whenever `episodeType` changes with no
pixel consequence, which is harmless but is the visible symptom.

*Suggested fix.* Drop both fields from `BiasPinLive`, from the two writes and from `bKey`, and
update the comment to say the key names every drawn field because the drawn set is now closed. If
they are being kept deliberately against a future revival of L5, that is a recorded decision with an
owner and a removal trigger, not a default.

---

**[O6] [minor] `frontend/src/features/chart/useOverlayData.ts:220` - the side mapping fails OPEN to
LONG, and disagrees with the three-way mapping the same wire field gets one layer up.**

*The line:* `side: s.signalType === 'SHORT' ? 'S' : 'B',`

Anything that is not exactly the string `'SHORT'` - `''`, `'short'`, `'NEUTRAL'`, a missing field
that `signalCard.ts:51` degrades to `''` - renders as a **bull-coloured capsule with an up chevron**
and a **`BIAS LONG`** headline in bull tone. L2 refuses to do that: `SignalBoard.tsx:60-63` is a
three-way `sideOf` returning `{ glyph: '●', variant: 'neut' }` for anything it cannot read, on the
principle that an unreadable direction is not a direction. The same card therefore reads "unknown"
on the board and "LONG" on the chart.

*Reachability, stated honestly.* Not reachable from today's backend. `EpisodeEmission.side` is
`decision.side` (`episode_emission.py:172`), which comes from `emission_check(side, ...)`, which
calls `_raw_score` -> `_case(side)`, and `ledger.py:529-537` raises `KeyError` for anything outside
`SIDES = ("LONG", "SHORT")`; `self._spent[side]` at `:426` would raise too. So an emission carrying
a third value cannot be built. The defect is that the chart's rendering does not depend on that
guarantee holding, and it is the layer with the least ability to signal doubt.

*Suggested fix.* Either widen `BiasPinLive.side` to carry a neutral and render it the way the board
does, or - cheaper and enough - route through the same predicate the board uses so a future backend
change lands in one place. Note that `:234` has the identical shape for signal arrows and predates
this change; under minimal blast radius, fix the bias line and mention the arrow line rather than
sweeping it.

---

**[O7] [minor] `ChartEngine.ts:775-782` composed with `pins.ts:287-303` - while a bias card is up,
every frame rebuilds the card's DOM and takes two forced synchronous layouts, inside the draw pass.**

`samePublished` compares `mark` **by reference** (`:781`). `biasGroups` mints a brand-new array per
group on **every draw** (`pins.ts:291`, `:296-297`), so a bias hit can never compare equal to the
one published a frame earlier. The end-of-draw re-resolve at `:1480-1483` therefore publishes on
every frame, `show()` runs, and `useMarkerInfo.ts:62-69` rewrites the card content and then calls
`controller.plotRect()` (which reads `this.wrap.clientHeight`) and `host.getBoundingClientRect()` -
two forced layouts, in the middle of a canvas draw, on every tick.

This is not new to L3/L4: `lqm` clusters are built in-pass too and have the same property, and the
comment at `:779-781` acknowledges the cost as "one redundant write rather than a stale card". But
`F6`'s whole point was to take one forced layout per pointer move, and this path takes two per
**frame**, which in a live tape is a strictly higher rate. Bias is the mark that makes it
unconditional, because the group array is rebuilt with no caching at all.

*Suggested fix.* Compare bias groups by content rather than by reference - the lead's `code` plus
the group length is enough and is already the identity the tether uses - or memoise the `Map` in
`biasGroups` on the visible-range and pin-array identity. Either removes the per-frame republish
without touching the seam.

---

**[O8] [minor] `pins.ts:227-250` - when the confirming level sits at the bottom of the visible price
range, hovering makes the tether SHORTER rather than longer, and at exactly `lo` it disappears.**

`onScreen` is `level >= lo && level <= hi`, so `level === lo` is on-screen and `tipY = px2y(lo)`,
which is the bottom of the plot, `H - padB`. The tether is then drawn from `top - 1` (which **is**
`H - padB`) to `H - padB`: zero length. The terminus draws as a 9px horizontal tick sitting on the
axis line, where it reads as part of the axis.

The resting tether is 18px **upward** (`top - 1 - BIAS_TETHER`). So as a trader scrolls the price
range down toward a mark's level, the hovered tether shrinks from 18px to nothing and the mark
appears to lose its hover response entirely at the moment the level reaches the bottom edge - which
is the moment it is most relevant.

*Suggested fix.* Floor the extended tether at the resting length, so an on-screen level at or below
`top - 1 - BIAS_TETHER` still draws at least the stub: `tipY = Math.min(px2y(level), top - 1 -
BIAS_TETHER)` on the on-screen branch. One arm with `levelPrice === lo` pins it.

---

**[O9] [minor, methodology] The M1 survival is over-determined, so the step-8 arm it was written for
was never actually measured by it.**

Stated in full under "The two named survivors" above. The plan's conclusion is correct; the residue
is that the run credited with reaching it could not have distinguished "no reader consumes the
field" from "the arm does not exercise the mutated module". `useOverlayData.test.ts` seeds
`SignalCard` objects directly and never calls `parseSignalCard`. Worth one line in the plan's record
so a later reader does not treat M1 as evidence about the step-8 fixture's strength; `a8cde213` and
M1b are what carry that.

### Open questions

Neither confirmed nor refuted. Both need a command, and Bash was dead.

1. **Does the crosshair chip actually land on the same `X` as the capsule at every zoom?** I derived
   it from `i2x` of the same index in both places, which is sound, but the chip's `X - 25` half-width
   against the capsule's 9 makes the conclusion robust only if the two indices agree. At very dense
   zoom (roughly 860 visible slots) a slot is under a pixel and the pointer's slot and the capsule's
   slot are the same by construction; at very sparse zoom they are also the same. I could not find a
   case where they differ, but I could not render one either. **What would settle it:** an arm that
   drives a real `ChartEngine.draw()` with one bias pin and a `hoverI` on its bar, and asserts the
   chip rect and the capsule rect against each other.

2. **Can two emissions genuinely land in the same second on the live tape?** O1's severity turns on
   this. The mechanism is present (`runner.py:733` flushes a `dict[side, at]` that can hold both
   sides, and the frontend truncates to seconds), and nothing bounds the two sides apart in time.
   What I cannot do statically is say how often it happens. **What would settle it:** a query against
   `booksmart_data.signals` for emission rows sharing an instrument and a `date_trunc('second',
   timestamp)`. Note that O1's *fix* does not depend on the answer - a non-total sort on a surface
   that renders direction is wrong whether or not it has fired yet - but the priority does.

### Commands I could not run

Every one of these was wanted and none was executed. Listed with what each would have settled, so
the caller can run the ones that matter rather than re-deriving the list.

| command | what it would settle |
|---|---|
| `cd frontend && npx vitest run src/features/chart` | That the suite is green on the tree I actually read, rather than on the tree the pre-dispatch gate measured. |
| `cd frontend && npx tsc -b` | Same, for types. |
| `git diff '935a0a30^..3552048a' -- frontend/src/features/chart` | Which of my nine findings are **new** in L3/L4 and which are pre-existing. I inferred this from file content and the plan's own record; O7 in particular I believe to be pre-existing-and-extended, and a diff would confirm it rather than leaving it as my reading. |
| `git show 3552048a:frontend/src/features/chart/overlays/pins.ts` (and the other 16) | That the working copy really is byte-identical to the review revision. I took the caller's pre-dispatch measurement on trust; it is the one premise in this leg I did not verify myself. |
| A vitest arm driving `ChartEngine.draw()` with a bias pin and a live `hoverI` | Open question 1, and O3 end to end rather than by geometry. |
| A vitest arm with two same-`ts` opposite-side emissions through both store paths | O1, directly. This is the arm I would write first. |
| `docker compose ... psql -c "select ..."` over `booksmart_data.signals` | Open question 2. |
| `python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests` | Not needed for this scope (backend is out of scope) but they are what "verified" means in this repo and I could run neither. |

### What I verified, and how

**Nothing was executed.** Every claim above is a static read. What that means precisely:

- **Verified by reading the source at a cited line, and I stand behind these:** all of O1's
  geometry and both store orderings; O2's cleanup and the singleton's module scope; O3's full pixel
  arithmetic and draw ordering; O4's spy definition and the two mutant lists; O5's exhaustive
  reader grep; O6's backend guarantee traced from `ledger.py:529-537` through `to_signal()`; O7's
  reference comparison; O8's boundary arithmetic; both survivor classifications; and all eleven
  refutations in the cull table.
- **Verified by reading the plan's own record rather than by measurement:** the mutant inventories
  (15 and 13), the gate results in the table above, and the byte-identity of the working copy to
  `3552048a`.
- **Not checked at all:** anything requiring a render, a test run, a build, a `git` command or a
  database. The whole of that list is in the table above. In particular I could not confirm that the
  suite is green, so if any of my suggested arms conflicts with something already passing, that
  conflict is unmeasured.

The single largest weakness of this leg is that it is a reading review of a **drawing** surface. O3
and O4 both concern what reaches a real canvas, and a real canvas is exactly the instrument I did
not have.

---

## Codex leg, raw output verbatim

`gpt-5.6-sol` at xhigh, `codex exec` with the prompt on stdin, `-s read-only`, exit 0, returned
2026-08-30T17:20Z against `3552048a`. The same text is also at
`docs/bias-surface-l4-codex-leg.md`, which carries the dispatch table and the scratch paths; it was
written there first because this file was still owned by the Opus leg, which rewrites it whole on
every checkpoint. One run, no re-run, so there is no second capture to reconcile.

**This leg had a working shell and the Opus leg did not.** Its `echo` probe returned and it ran an
executed timezone control. It could NOT start Vitest: esbuild was denied access resolving
`frontend/vitest.config.ts` (`Cannot read directory "../../..": Access is denied`), so it claims no
test run and none should be read into it.

Nothing below is edited, reordered, or summarised. Vale is fenced off because this is another
program's output rather than this repository's prose.

<!-- vale off -->

```text
fix-first

11 raw -> 4 verified, 7 refuted

## Findings

[blocker] frontend/src/features/chart/hoveredMark.ts:9: hovered emission state is module-global and survives chart teardown -> `useMarkerInfo.ts:91` detaches the sink without clearing the singleton, so a new chart can draw an extended tether without a current hover or card -> hover an emission, navigate away before pointer-leave, then remount the same product while that emission remains visible -> make hovered state controller/engine-instance state; at minimum clear it during hook cleanup and add hover→unmount→remount and two-instance arms.

[blocker] frontend/src/features/chart/useMarkerInfo.ts:43: N13 is not equivalent for the mutation stated in the brief -> `ChartEngine.ts:764` sets `markerShown=false` before publishing `show(null)`, so the proposed later `clearMarkerInfo()` repair is blocked by `ChartEngine.ts:805`; removing line 44 therefore leaves the tether state stale -> pointer moves from an emission capsule to empty chart space -> reconcile and rerun N13 against the exact line: the repository plan says the survivor removed the separate armed-tool clear at line 55, while the brief says it removed the load-bearing hit-null clear at line 44; retain the existing bias→null test as the required kill.

[major] frontend/src/features/chart/markerCardContent.ts:148: bias-card timestamps use the browser-local `fmtTs` while the chart axis and signal board explicitly use `Africa/Harare` -> the card can state a different emission time from the mark and list representing the same event -> with `TZ=UTC`, `2026-08-29T09:14:30Z` renders as `09:14:30` in the card path but `11:14:30` in the chart timezone -> use an explicit shared chart-timezone formatter and test under a non-Harare process timezone.

[minor] frontend/src/features/chart/overlays/draw.test.ts:59: the canvas spy's save/restore model omits `lineWidth` -> a real canvas restores the pre-save width, but the spy leaves the tether's internal `1` behind, hiding removal of the terminus width restatement at `pins.ts:245` -> signals draw at `1.5`, then the first bias tether saves, changes to `1`, restores, and draws its terminus -> stack and restore `lineWidth` in the spy and add an arm that begins with a non-1 width and kills removal of line 245.

## Open questions

- `pins.ts:301` sorts only by descending timestamp. JavaScript's stable sort preserves input order for equal timestamps, but no secondary key makes hydrate/live lead selection deterministic unless equal emission timestamps are impossible or upstream ordering is guaranteed. I did not prove either guarantee.
- Newest-first is implemented consistently across capsule conviction, card lead, and tether level. Whether highest conviction should instead lead is a trading-doctrine decision that the code cannot settle.

## What I actually verified and how

- The required first command ran successfully: `echo council-bash-probe-9c4d` returned `council-bash-probe-9c4d`.
- `git diff --stat 3552048a -- frontend/src/features/chart` was empty, confirming the inspected chart working copy matches the pinned revision.
- I traced the hover cycle through `useMarkerInfo`, `hoveredMark`, `ChartEngine.resolveMarkerHover`, `clearMarkerInfo`, teardown, and the bias draw pass.
- M1 was refuted as a blocker: the parser keeps `entry_price` and `level_price` distinct, routing branches on `episodeEmission` before reading `entryPrice`, and the routing fixture already supplies a finite `entryPrice`. The proposed parser mutation changes no chart route. M3's reasoning path exists through serializer, parser, overlay derivation, and card data.
- The unbounded-loop candidate was refuted: identical codes stop invalidation; stable overlapping hits remain deterministic; actual group-lead changes cause one additional redraw and then settle. Empty-string codes remain distinct from `null`.
- Group display disagreement was refuted for non-tied timestamps: conviction height, card lead, side, and tether level all use the same newest member.
- Tether geometry was refuted: finite parsing excludes NaN/Infinity, bounds are inclusive, `px2y` handles the inverted screen coordinate, and the engine's DPR transform keeps constants in CSS pixels.
- Scale, null-handling, theme, persisted-default, and switch-off candidates were refuted. Conviction and threshold remain on the same 0-1 scale; price uses product decimals; legacy gears hydrate `bias:false`; changed CSS uses theme variables; the same `pinsGear.bias` key suppresses both surfaces, and the chart's additional master-pins prerequisite is explicitly recorded as intentional.
- An executed timezone control produced `fmtTs-local=09:14:30` and `chart-zone=11:14:30`.
- I attempted the four targeted Vitest files, but Vitest did not start because esbuild was denied access while resolving `frontend/vitest.config.ts` (`Cannot read directory "../../..": Access is denied`). I therefore do not claim a fresh test run.
- I made no repository changes and wrote no report file.
```

<!-- vale on -->

---

## Caller verification and consolidated findings

Stage 3 of §8.1, run in the main thread at max. **Every row below was re-derived against the code
before it was accepted, including the refutations**, and several changed verdict on the way. Where a
leg's reasoning was sound but its conclusion wrong, that is said rather than smoothed over.

### What the two legs did to each other

They were dispatched concurrently and neither saw the other, which is what makes the overlap worth
something. Raw totals were 21 from leg A and 11 from leg B; the merged, verified list is **7 to fix,
1 for the operator, and 1 correction to this plan's own record**.

**Two findings were reached independently by both legs**, and those are the two I hold with most
confidence: the `hoveredMark` singleton surviving teardown, and `pins.ts:301` not being a total
order. Neither leg could see the other's report.

**They also converged on refuting M1**, which is the single most important result in the council,
because §6 M1 predicted that mutant as the plan's likely false green **before any code was written**.
A survivor there was the most suspicious line in the whole record. Leg A cleared it by showing all
three `entryPrice` readers are guarded; leg B cleared it by showing the parser keeps `entry_price`
and `level_price` distinct and that routing branches on `episodeEmission` first. I then cleared it a
third way, which neither leg had available, and that is below.

**Each leg found a real hole the other missed, and both holes are the same shape:** a line no mutant
in either pass ever targeted, protected by a test spy that cannot model the property in question.
Leg B found `lineWidth`; leg A found the clip `restore()`. Read together they are one finding about
the spy, not two about the code.

### The third refutation of M1, which came from the tape

Neither leg could run a query. I could, and it settles M1 in a way no amount of reading can:

```
select id, payload ? 'entry_price' as has_entry, payload ? 'level_price' as has_level
  from booksmart_data.signals where (payload->>'episode_emission')::text='true';
```

**All six emissions that have ever existed carry `level_price` and no `entry_price` key at all.**
The mutation M1 describes, making the parser set `entryPrice = levelPrice` for an emission, cannot
produce the routing confusion the plan feared, because the field it would have to corrupt is absent
from the wire. M1 is equivalent on three independent arguments and the matter is closed.

The same query sizes two other things and is worth recording for that alone. There are **six
emissions in the entire database**, all on 2026-08-28 between 14:09Z and 15:31Z, three GC, three
NQ, and none for ES. Their conviction runs **0.3285 to 0.4588** against thresholds of 0.32 to 0.36.

### The merged table

`who` is the attribution §8.1 requires. `both` means the two legs reached it independently.

| id | who | finding | filed as | verdict | action |
|---|---|---|---|---|---|
| F1 | **both** | `useMarkerInfo.ts:89-93` cleanup never clears the `hoveredMark` singleton | blocker / major | **CONFIRMED** | fix + arms |
| F2 | **both** | `pins.ts:301` sorts on `ts` alone, so group lead is not a total order | open question / major | **CONFIRMED**, latent | fix + arms |
| F3 | opus | `pins.ts:265`'s clip `restore()` is unfalsifiable: the spy's `clip()` is a no-op | major, test gap | **CONFIRMED** | spy + arm + mutant |
| F4 | codex | the spy's save and restore omits `lineWidth`, so `pins.ts:245` is unpinned | minor | **CONFIRMED** | spy + arm + mutant |
| F5 | codex | every marker card time is host-local while the chart axis is `Africa/Harare` | major | **CONFIRMED**, latent | fix, scope call |
| F6 | opus | `useOverlayData.ts:220` fails open to `'B'` where `sideOf` is three-way | minor | **CONFIRMED**, latent | fix + arm |
| F7 | opus | `episodeType` and `confirmingAt` are carried and rendered nowhere | minor | **CONFIRMED** | remove or re-justify |
| O3 | opus | the crosshair time chip paints over the bias capsule | major | **CONFIRMED**, and worse than filed | **OPERATOR** |
| X1 | codex | N13 is not equivalent | blocker | **REFUTED**, and the record corrected | none in code |

### O3, which is the one that leaves this desk

Verified by arithmetic rather than by agreement:

- the capsule occupies `y` from `H - padB + 1` to `H - padB + 14` (`pins.ts:216`, `BIAS_H = 13`)
- the time chip is an **opaque** `C.bg3` `fillRect(X - 25, H - padB + 2, 50, 15)` (`ChartEngine.ts:1459`)
- the chip is drawn at `:1422`, **after** the overlays at `:1394`, so it wins
- `cursor: 'cross'` is the **default** (`chartSettings.ts:32`), as is `markerInfo: true`

That covers 12 of the capsule's 13 rows. **Two things make it worse than leg A filed it.** The chip
sits outside the `hoverY` gate that gets applied to the price chip at `:1431`, so it paints whenever
the pointer is anywhere in that column, including high up in the price area with no intent to touch
the mark at all. And the live conviction range measured above, 0.33 to 0.46, means the fill is **4 to
6 pixels**, entirely inside the covered rows. So the conviction encoding is not merely obscured on
hover, it is unreadable whenever the pointer shares the capsule's column.

**This is a product decision about the axis band and it is not mine to take.** The fix is not obvious
in one direction: the chip could gain the same `hoverY` gate the price chip has, or become
translucent, or move off the capsule's rows, or the band could move. Each changes what a trader sees
at the bottom of every chart, not only on bias marks. It goes back to the operator with those
options and stays *finished but unapplied* in the sense §9 of AGENTS.md means: the mechanism is
measured, the geometry is exact, and the decision is one word.

### X1, and what it cost

Leg B filed N13 as a blocker. The chain is worth writing down because three separate readings were
wrong before the arm settled it.

1. **My brief was wrong.** It told the council N13 removed the hit-null clear at
   `useMarkerInfo.ts:44`. The plan says the armed-tool clear at `:55`. Both lines exist, they behave
   differently, and the plan is the correct record. Leg A caught this independently and said only the
   plan is right.
2. **Leg B's mechanism was correct for the line it was given.** At `:44` the flag is already false
   when `show(null)` runs, so `clearMarkerInfo` returns at `:805` and nothing repairs the hover.
3. **My first correction was also wrong.** I concluded `:44` was an unmutated line that would
   therefore survive, and filed it as a test gap.
4. **The arm settles it.** `useMarkerInfo.test.tsx:333-341` hovers a bias mark, drives the sink with
   `null`, and asserts both that `getHoveredMark()` is null and that exactly two redraws were
   requested. Removing `:44` fails both. The mutant is killed twice.

**The lesson, and it is the one to carry:** leg B reasoned correctly from mechanism to a defect and
never checked whether a test already covered the line, and I repeated the same omission when I
verified it. A mechanism is a hypothesis. The arm is the measurement.

The plan's equivalence claim for `:55` stands, re-derived rather than re-read: `clearMarkerCard`
reaches `clearMarkerInfo` while `markerShown` is still true, because `ChartEngine.ts:764` sets the
flag before `:770` publishes, so the `:805` gate lets the clear through and the null it publishes
re-enters `show` and clears the tether by the hit-null path.

### What I ran that neither leg could

Both legs were handed the gate results rather than measuring them, and neither could start Vitest.
These are mine, from PowerShell:

| command | result |
|---|---|
| the `entry_price` / `level_price` query above | 6 emissions, none carrying `entry_price` |
| same-second tie count over `booksmart_data.signals` | **0** rows in tied groups, across 387 signals |
| the six emissions' timestamps | all distinct seconds; two NQ 110s apart share a 5M bar |
| the emission payload fields | `conviction` is a real 0..1 float, not the `LOW` tier |

**The tie count is what sizes F2.** Grouping is real and observed, because the two NQ emissions at
14:14:31Z and 14:16:21Z land on one 5M bar. An exact-second tie has never happened. So F2 is a real
determinism gap with a one-line fix and no evidence of ever having fired, which is why it is filed as
latent rather than urgent, and fixed anyway because the fix is one line.

One thing I checked and cleared, so it does not come back: every emission carries `confidence = LOW`,
a tier string, which would be `NaN` through the capsule's fill arithmetic. It never reaches it.
`conviction` is a separate payload key parsed with `finiteNumber` (`signalCard.ts:78`), and the six
live values are 0.3285 to 0.4588. No finding.

# Bias surface, L3 + L4 — final gate 1, OPUS leg

```
STATUS: complete  (this LEG. The COUNCIL is NOT complete: the codex leg is a separate
        artifact, is not represented anywhere in this file, and the caller consolidates
        the two. Anyone reading this file alone is reading half a council.)
LAST UPDATED: full blind review written and closed. All eight findings verified and all
              fourteen refutations recorded. Both "equivalent mutant" claims (L3 M1, L4
              N13) were re-derived from the code and BOTH STAND. Lead 7 swept. Nothing
              outstanding except the three open questions below, which are open on their
              merits and not by omission.
LEGS: opus: blind review COMPLETE (this file) | codex: dispatched by the caller, never
      visible to this leg. I did not dispatch or simulate the other leg.
CONFIRMED: F-A, F-B, F-C, F-D, F-E, F-F, F-G, F-H.
OUTSTANDING: nothing I intended to check and did not.

TOOLING INCIDENT 1 - the Bash tool is DEAD in this workspace, with AND without the
      sandbox. Seven probes: `git rev-parse`, `echo`, `pwd`, `powershell -Command`,
      `date > probe.txt` (no file was created, so commands are not merely losing stdout -
      they are not executing), `git -C . rev-parse`, and one retry with
      `dangerouslyDisableSandbox: true`. All returned "(Bash completed with no output)".
      CONSEQUENCE: `npx tsc -b`, `npx vitest run`, `git show 147573f6:<path>` and every
      mutation are UNRUNNABLE. EVERY kill and every pass below is ANALYTIC - traced by
      hand against the source, with the trace written out so it can be checked or refuted.
      No mechanical gate outranks anything in this report, because none could be run.
      (The `Edit` tool is also disabled here, so this file is rewritten whole on each
      write. That is why there is one write per phase rather than one per finding.)

TOOLING INCIDENT 2 - the working tree is MOVING under this review and is NOT 147573f6.
      The brief says 147573f6 "is also origin/main and the current HEAD". Read from the
      git plumbing with `Read` (no shell):
        .git/refs/remotes/origin/main = 147573f6
        .git/refs/heads/main          = a5d75d40   (start of the run)
        .git/refs/heads/main          = 1070bbe4   (later in the run)
      Local main was five commits ahead of the reviewed commit when I started and moved
      again during it. Three sessions share this tree with no branches (AGENTS.md).
      EVERY citation below is against the WORKING COPY as read, not against 147573f6.
      The reflog subjects for those commits are docs / gitignore / tasks / test(news-state),
      none naming frontend/src/features/chart or intel, but I could not diff to prove it.
      Anchor on the identifier, not the line number.
```

Reviewed commit: **`147573f6`** (see TOOLING INCIDENT 2).

---

## Verdict

**fix-first.** I am **one leg of two**; the Codex leg is not visible to me and I did not
dispatch it, so this is half a council and must not be read as a whole one. Two majors
(F-A, F-C) should land before the plan closes; the rest can ship with them or after.

---

## Cull

**22 raw candidates → 8 verified → 14 refuted.**

| | count |
|---|---|
| raised against the code | 22 |
| survived my own attempt to refute them | 8 |
| refuted (listed in full below, with why) | 14 |
| of the refuted, claims the brief flagged as likely soft | 2 (both equivalence claims — **both stand**) |

By severity: 0 blocker, 2 major, 6 minor.

---

## Findings

### F-A [major] `overlays/pins.ts:122-127` with `overlays/hitIndex.ts:81-96` — the hit index INVERTS the paint order the code documents, over the top half of the bias capsule

**What the code claims.** `pins.ts:122-127`:

> They do compete with each other, on any bar carrying both: bias is positional and
> actionable, news is context, so news goes under and bias draws over it.

`drawNewsPins` is called at `:126` and `drawBiasPins` at `:127`, so bias paints over news
and pushes its hit entry second. `pickHit` breaks an **exact tie** to the later entry
(`hitIndex.ts:89-92`, `<=` not `<`), which is deliberately the top-drawn one. On a tie the
intent holds.

**Ties are not what decides.** `pickHit` is nearest-centre-among-covering, and the two
centres were never aligned:

| | drawn top | half-height | centre `y` | `hitR` | `hitRadius` |
|---|---|---|---|---|---|
| news tablet (`pins.ts:424-425`, `:478-485`) | `H-padB-1` | 7.5 | `H-padB+6.5` | `hypot(5.5,7.5)` = 9.30 | 12.30 |
| bias capsule (`pins.ts:279-280`, `:338`) | `H-padB+1` | 6.5 | `H-padB+7.5` | `hypot(9,6.5)` = 11.10 | 14.10 |

The bias centre sits **1 px below** the news centre, because `NEWS_RISE = 2` lifts the
tablet while `NEWS_H` (15) exceeds `BIAS_H` (13) by only 2. For any point with
`y < H-padB+7.0` the news centre is strictly nearer, so `pickHit` returns **news** whenever
both cover — whatever is painted on that pixel.

Worked case, both marks on one bar (same `idx`, so identical `X`). Pointer at
`(X, H-padB+2)`, inside the capsule's drawn 13 px height and on a pixel where the capsule is
painted **over** the tablet:

- news: `dist = 4.5`, covered (4.5 <= 12.30). Pushed first, sets `bestDist = 4.5`.
- bias: `dist = 5.5`, covered (5.5 <= 14.10). `5.5 <= 4.5` is false, so bias is not taken.
- **`pickHit` returns news.**

The wrong region is `y` in `[H-padB+1, H-padB+7)` — **6 of the capsule's 13 rows, its whole
top half** — and it extends horizontally past the tablet's own drawn width. At `dx = 8`
(outside the tablet's +/-5.5 half-width, so a pixel where **no tablet is drawn at all**),
`y = H-padB+2`: news `hypot(8,4.5)` = 9.18 <= 12.30 covered; bias `hypot(8,5.5)` = 9.71.
News still wins.

**Why it is a trading-surface defect rather than a cosmetic one.** `useMarkerInfo.ts:66`:

```ts
hover(hit.kind === 'bias' ? hit.mark[0].code : hit.kind === 'news' ? hit.mark[0].key : null);
```

so one wrong pick produces three wrong outcomes at once:

1. the trader hovers a bias capsule and gets a **news release card** — the whole L2/L3
   content mapping is bypassed;
2. `getHoveredMark()` holds a news key, so `p.code === hovered` at `pins.ts:289` is false and
   **the L4 tether does not extend**. The headline feature of the phase under review silently
   does not fire;
3. `drawNewsPins`'s `isHovered` is true, so a **full-height rule to `padT`** is drawn across
   the whole plot (`pins.ts:445`) for a release the trader was not pointing at.

**Reachability, and it is correlated rather than rare.** `visibleIndexForTs` quantises to a
bar, so "same bar" means same minute at 1 m and same hour at 1 H. An episode emission is a
reading of book pressure, which is exactly what a scheduled release produces, so bias marks
cluster *around* news marks rather than being independent of them. `overlaySettings.ts:169`
ships `bias: false, news: true`, so the trader must turn bias on — which is the feature.
Precondition I could not check without a shell: how much of the NEWS_STATE producer is live
today. The frontend path is complete regardless.

**Why no per-phase review could see it.** The news tablet is another session's work and is
out of scope by the brief; the capsule is in scope. Neither layer reviewed alone owns the
interaction, and the in-scope side is the one asserting the intent that is violated. This is
the composition class this gate exists for.

**Suggested fix.** Make the picker honour the stated order instead of leaving it to an
accident of two centres. Push both band marks at one shared band centre — e.g.
`y = H - padB + BIAS_ROW.offset + BIAS_H / 2` for both — keeping each shape's own `hitR`.
The tie-break at `hitIndex.ts:89-92` then decides, which is exactly what it was written for.
`y` is also the card anchor (`useMarkerInfo.ts:79`), so a 1 px anchor move is harmless.
Partitioning `this.hits` by band inside `hitMark` is the alternative and buys nothing extra
for a larger change.

**Arm that would pin it (analytic).** In `draw.test.ts`, draw one bias mark and one news mark
at the same `ts`, collect the pushed hits, and assert
`pickHit(hits, X, capsuleTop + 2)!.kind === 'bias'`. **No arm anywhere currently pushes a
bias hit and a news hit in one pass and picks between them.** The nearest,
`draw.test.ts:1101-1126`, draws both and asserts **paint order only** — it passes today and
would keep passing with the picker inverted. That arm is why this looked covered.

---

### F-C [major] `useOverlayData.ts:252` — the D474 fail-open is right, and it is pinned by NOTHING, which is what makes the owed DE-44 refactor dangerous

The brief asked me to attack the D474 reasoning. I did, and **the decision survives**. What
does not survive is the belief that it is safe to defer.

**The decision is correct.** `useOverlayData.ts:249-252`:

```ts
// Still two-way where the bias push above is three-way, and the asymmetry is
// recorded rather than resolved: dropping a signal pin removes a call a trader
// may hold. D474 carries the argument and the follow-up.
dir: s.signalType === 'SHORT' ? 'S' : 'B',
```

Three attacks, all of which fail:

1. *Make it three-way like `biasSide` and skip.* This silently removes a signal pin. The
   signal surface is the one carrying an `entry_price` and an `INVALIDATED` lifecycle
   (`:253`), so a trader may hold a position against it. A mark drawn with a guessed side is
   visible and arguable; an absent mark is neither. D474 rejects this and is right.
2. *Draw it neutrally.* Not available without new work. `drawSignalPins` has no neutral
   glyph — the map is locked to up-arrow / down-arrow (`pins.ts:1-13`) — and inventing one is
   a design change to the live signal surface, which is text a human reads and not this
   task's to take. **D474's list of rejected alternatives does not contain this option**; its
   absence is a gap in the record, not in the decision.
3. *It is inconsistent with `SignalBoard.tsx`'s three-way `sideOf`.* True and irrelevant: the
   board has a neutral glyph (`SignalBoard.tsx:60-64`) and the canvas does not. The two
   surfaces differ because their vocabularies differ.

**The coverage is wrong, in the direction that makes the deferral unsafe.**
`useOverlayData.test.ts` touches `signalType` at four sites only, and I checked every
`signalType:` occurrence under `frontend/src` to be sure:

- `:167` `'LONG'` and `:194` `'SHORT'` — the two happy paths
- `:238` `deriveSignalPins([emission({ signalType: 'NEUTRAL' })])` — the **bias** skip arm
- `:246` `'LONG'` — that arm's positive control

There is **no arm feeding a non-emission card an unrecognised `signalType` and asserting
`dir === 'B'`.**

**Analytic mutation.** Change `:252` to `dir: s.signalType === 'LONG' ? 'B' : 'S'`, or to the
three-way `const d = biasSide(s.signalType); if (d === null) continue;`. **The whole suite
stays green.** The first flips every unknown-side signal pin from a bull arrow to a bear
arrow on the live chart; the second deletes it. Both are precisely the outcomes D474 weighed
and rejected by name, and nothing in the repository would tell you it had happened.

**Why this outranks an ordinary coverage gap.** DE-44 is an *owed refactor*: D474 says the two
resolvers should be unified behind one function with the fail-open explicit as a defaulted
argument. That refactor is by construction an edit to this exact line, made later, by someone
reading a docstring rather than this decision. A refactor whose stated purpose is "make the
fail-open explicit", landing on a line no test constrains, is the highest-probability route to
the very inversion D474 exists to prevent.

**Suggested fix.** One arm, in `useOverlayData.test.ts`, citing the decision by number so the
next reader of DE-44 has to delete something that names D474 rather than quietly editing a
ternary:

```ts
it('keeps an unknown-side SIGNAL as a long rather than dropping it (D474)', () => {
  const out = deriveSignalPins([card({ signalType: 'WATCH', entryPrice: 3400 })]);
  expect(out.signals).toHaveLength(1);
  expect(out.signals[0].dir).toBe('B');
});
```

This is the cheapest item on the list and it protects the **live** signal surface, not the
new one.

---

### F-B [minor] `overlays/pins.ts:332` — the capsule outline width is unpinned, and the one arm that looks like it covers it is masked four lines earlier

The item the brief left open. Confirmed, with the mutation that proves it.

**Analytic mutation.** Delete `pins.ts:332` (`x.lineWidth = 1;`). **Every bias arm passes.**

**The trace, with an arrival `lineWidth` of 4:**

- `:294-302` save / dash / `lineWidth = 1` at `:300` / stroke / **restore** — the restore puts
  the width back to **4** and drops the dash. This is why `:308` and `:332` exist at all.
- `:303-313` `if (onScreen)` sets `lineWidth = 1` at `:308` for the terminus tick.
- `:317-329` the conviction clip is `save`/`restore`, so it hands the width back unchanged.
- `:330-333` the outline stroke.

On the **`onScreen === true`** path `:308` has already set the width to 1, so `:332` is
redundant and deleting it changes nothing. On the **`onScreen === false`** path — every
unhovered mark, every mark whose level is off-range, every mark with a null level — `:308`
never runs, so deleting `:332` strokes the outline at the inherited **4**.

**And the only arm with a non-1 arrival width is on the masked branch.**
`draw.test.ts:643` makes `lineWidth` a parameter for exactly this hazard, and
`draw.test.ts:846-858` is the sole call site passing a non-default value:

```ts
const s = drawBias([mark({ levelPrice: 2800 })], {}, 4);
```

`2800` is inside the drawn range (2000..3000) and the mark is hovered, so that arm runs
`onScreen === true`. It then asserts the width of the terminus tick and of the tether, and
never of the capsule outline. Every other bias arm arrives at width 1, where an inherited
width and an assigned one are indistinguishable.

**Suggested fix.** One arm on the unhovered path; the spy already records `width` per stroke
(`draw.test.ts:125`), so nothing else is needed:

```ts
it('outlines the capsule at width 1 whatever width the frame arrived at', () => {
  const s = drawBias([mark()], {}, 4);          // nothing hovered -> onScreen === false
  const outline = s.strokes.filter((k) => k.dash.length === 0 && k.from.y !== k.to.y);
  expect(outline.every((k) => k.width === 1)).toBe(true);
});
```

**Minor, stated deliberately.** `:332` is present and correct, so there is no live defect; the
finding is that a future edit can delete it and the suite stays green. The consequence is not
hypothetical though: `makePinsOverlay` runs four other draw functions first and the overlay
itself runs mid-frame in a shared post-price pass, so a non-1 inherited width is the normal
case rather than a contrived one — see F-F, which is the same seam failing in the other
direction.

---

### F-F [minor] `overlays/pins.ts:387-389` — `drawBiasChevron` leaks `lineWidth = 1.5` out of the overlay pass, and the crosshair inherits it, so turning the bias gear on thickens the entire crosshair

`drawBiasChevron` is the **last thing drawn per bias mark**, and `drawBiasPins` is the **last
draw function in `makePinsOverlay`** (`pins.ts:127`). It ends:

```ts
x.strokeStyle = stroke;
x.lineWidth = 1.5;
x.stroke();
```

with **no `save`/`restore`**, so the pass exits at width 1.5.

`ChartEngine.draw` runs the overlays at `:1407` inside a bare `for` loop with no isolation,
and the crosshair block that follows at `:1436-1479` sets `strokeStyle`, `setLineDash`,
`fillStyle`, `font` and `textAlign` — and **never `lineWidth`**. So with a bias capsule in
view and the crosshair up, all four of these render at 1.5 px instead of 1:

- `:1443` the vertical crosshair line
- `:1448` the horizontal crosshair line
- `:1457` `strokeRect` — the price chip border
- `:1474` `strokeRect` — the time chip border

The flash ring at `:1410-1433` is not a defence; it is inside `if (this.flash)` and it
`save`/`restore`s, so it hands 1.5 straight back.

On a canvas a 1.5 px stroke on the half-pixel grid renders as a blurred 2 px line where a 1 px
one is crisp, and the crosshair is the most-used affordance on the chart.

**Honest scoping, because this decides whether it is this phase's to fix.** The leak is
pre-existing in *shape*: `drawSignalPins:240-241` does exactly the same thing and predates
this work, so a chart with a signal pin in view already leaks 1.5. What this phase changed is
that it added a **new last writer** whose gear is `bias: false` by default
(`overlaySettings.ts:169`), so a trader turning the new feature on acquires a thicker
crosshair as a side effect of doing so. That is caused by this phase for that user.

It is also a direct inconsistency with the file's own stated discipline, which it applies
carefully to two other pieces of context state and not to this one: *"a leaked dash would dot
every overlay that draws after this pass"* (`:292-293`, `:439-440`) and *"Saved and restored
around the whole mark, so the shared pass gets alpha 1 back"* (`:434`).

**Suggested fix.** Cheapest and local: wrap the chevron's two-line state set in
`x.save()` / `x.restore()`, matching what the dash and the alpha already do a few lines up.
Structural and better, but it touches the D22 seam so it is the operator's call: `save`/
`restore` around `o.draw(dc)` at `ChartEngine.ts:1407`, which closes the whole class
including the pre-existing `drawSignalPins` case.

---

### F-G [minor] `engine/ChartEngine.ts:787-794` — L3's grouping makes the hover card rebuild its DOM on EVERY frame, which no other mark kind does, and the comment excusing it understates it by an unbounded factor

`samePublished` compares the payload **by reference**:

```ts
// `mark` by reference: a producer that rebuilds its rows each draw republishes,
// which is one redundant write rather than a stale card.
return p.x === h.x && p.y === h.y && p.kind === h.kind && p.mark === h.mark;
```

Every other overlay pushes `mark: p`, an element of the store's own array — a stable reference
across frames, so `samePublished` is true and the sink is not called. `biasGroups`
(`pins.ts:350-370`) allocates a **fresh array per frame** and `pins.ts:338` pushes it as
`mark`. So for a bias mark, every frame:

- the draw calls `resolveMarkerHover()` because `markerShown` (`ChartEngine.ts:1493-1496`),
- `hitMark` returns a hit whose `mark` is this frame's new array,
- `samePublished` is false,
- `markerInfoSink(h)` runs, so `show()` does `writeMarkerCard(...)` (DOM write) then
  `host.getBoundingClientRect()` (forced synchronous layout) then a reposition
  (`useMarkerInfo.ts:69-84`).

"One redundant write" is true of a producer that rebuilds *once*. Here it is one rebuild per
draw, for as long as the pointer rests on the mark, and a live GC tape draws several times a
second. The card cannot be text-selected, any CSS transition on it restarts continuously, and
the chart takes a forced layout per frame that it did not take before.

**There is no infinite loop and I checked for one specifically.** `show()` calls
`hover(mark[0].code)`; `setHoveredMark` returns false because the code is unchanged, so no
`invalidate()` is requested (`useMarkerInfo.ts:42-45`). The `c309b621` cycle terminator holds.
This is a cost, not a wedge.

**Refutation I tried and could not make stick:** that the chart does not redraw while the
pointer is stationary. It does — `redraw()` is driven by store updates, not by pointer motion,
and the bias surface exists to be read while the tape moves.

**Suggested fix.** Compare on the identity of the **lead**, which is what the card prints,
rather than of the container; or memoise the group arrays in `biasGroups` on their member
references. Either keeps the stale-card protection the comment defends. The same applies to
the news tablet, which has the identical group shape.

---

### F-H [minor] `overlays/hitIndex.ts:40` — `CIRCUMRADIUS.capsule` hard-codes the capsule's proportions as literals in a second file, and the comment states outright that nothing would catch a drift

```ts
// The one ASPECT-dependent entry. Every other multiple is shape-intrinsic and holds at
// any size; this one is 18 x 13 divided by its half-height, so re-proportioning the
// capsule silently invalidates it and nothing else would catch that.
capsule: Math.hypot(9, 6.5) / 6.5,
```

`9` is `BIAS_W / 2` and `6.5` is `BIAS_H / 2`, both declared in `overlays/pins.ts:49-50` and
neither exported. The comment is accurate, which is the problem: the coupling is named and
then left un-gated.

**Analytic mutation.** Change `BIAS_W` from 18 to 24 in `pins.ts:49`. `draw.test.ts:664`
fails, because `capsulePath`'s `moveTo` is at `cx - run` with `run = BIAS_W/2 - r`, so the
arm's `expect(tops.every((m) => m.x === 10 - 2.5))` breaks. A developer fixes that arm — and
`CIRCUMRADIUS.capsule` is now **stale, with no arm failing**, so the hit region no longer
matches the drawn mark and F-A's geometry moves in an unmeasured direction.

Worth naming alongside it: the arm titled *"is 18 by 13 and never scales"*
(`draw.test.ts:672-680`) asserts only `s.arcs.every((r) => r === 6.5)` — the **13**. The
**18** is pinned solely by that incidental x-coordinate in `:664`, which sits inside an arm
about vertical position whose own comment records that it was **already narrowed once** at L4
("Narrowed at L4 because the TETHER is deliberately in the plot"). A second narrowing loses
the width entirely.

**Suggested fix.** Export `BIAS_W` and `BIAS_H` and derive the entry, or — smaller, and it
keeps `hitIndex.ts` free of overlay imports — one arm in `draw.test.ts`:

```ts
expect(circumradius('capsule', BIAS_H / 2)).toBeCloseTo(Math.hypot(BIAS_W / 2, BIAS_H / 2), 10);
```

---

### F-D [minor] `useOverlayData.ts:101-103` — the DEV probe's doc comment counts fields that were removed at `655d8fe2`

> a count cannot tell a mark built from a card from one that landed on **eight** blanks

`BiasPinLive` (`overlays/data.ts:136-160`) carries **seven** fields after F7 dropped
`episodeType` and `confirmingAt`: `ts, code, side, conviction, threshold, levelPrice,
reasoning`. A stale field count is later read as evidence that a field exists, which is how a
golden-shape arm gets written against a phantom.

**Suggested fix.** "seven", or drop the count — the sentence does not need it.

---

### F-E [minor] `chart.css:214-221` — O3 (D473) left the CSS comment stating the OLD `PAD_B`, the OLD file:line, and a clearance figure now wrong by 3 px

> the engine reserves the bottom `PAD_B = 26` px of the canvas for the time axis
> (`ChartEngine.ts:48`), drawing the axis line at `H - 26` ... 36px clears the band with
> 10px to spare

All four numbers moved with O3. `ChartEngine.ts:56-58` is `export const PAD_B = 29;` (and the
declaration is at `:56-58`, not `:48`), so the axis line is at `H - 29` and the clearance is
**7 px, not 10**. The `bottom: 36px` value itself is still correct and
`chartLayout.contract.test.ts` still passes: it reads `PAD_B` out of the source with a regex
and asserts `36 >= padB`. Only the prose is wrong.

**Why a comment is worth a finding here.** This one is load-bearing prose by its own
admission — it says the 36 is "load-bearing rather than inherited taste" and then gives the
derivation that justifies it. A derivation stated against `PAD_B = 26` invites the next person
tightening the layout to re-derive downward: at the stated 10 px of slack `bottom: 30px` looks
safe, and at the true 7 px it is 3 px from covering the axis line. Same failure class AGENTS.md
documents at length — a stale mechanism stated as fact.

**Suggested fix.** Correct the three numbers and the `file:line`, and cite D473 rather than
restating the derivation, per the comment-budget rule ("the record goes to the record").

---

## Refuted — 14 candidates I raised against the code and killed

The two the brief flagged are first, because they are the ones it expected to be soft.

**R1. "L4's N13 is not really equivalent."** *Re-derived, not re-read.* **The claim stands.**
N13 removes `hover(null)` from the armed-tool branch (`useMarkerInfo.ts:59-63`). The
equivalence rests on an ordering in `ChartEngine.ts`, which the brief correctly says was cited
rather than derived. Deriving it against the current file:

- `resolveMarkerHover` sets `this.markerShown = h !== null` at **`:776`**, *before* it
  publishes at **`:782`**. So when `show(hit)` runs with a non-null hit, `markerShown` is
  already true.
- `clearMarkerCard()` reaches `clearMarkerInfo()`, whose gate at **`:817`** is
  `if (!this.markerShown) return;` — passed — and which then publishes `null` at **`:820`**.
- That re-enters `show(null)`, whose first branch is `hover(null)` (`:49`). The hover is
  cleared regardless.
- `markerInfoSink` is invoked at **exactly two sites**, `:782` and `:820`, and I grepped to
  confirm it. The `:820` call passes `null`, so the armed-tool branch is reachable **only**
  from `:782`, where `:776` guarantees the flag. The argument has no hole.
- The redraw count is identical too: unmutated, `hover(null)` at `:60` invalidates once and
  the re-entrant `hover(null)` returns false; mutated, only the re-entrant one invalidates.
  One either way.
- And it holds in the harness for the same reason: `useMarkerInfo.test.tsx:96-102`'s
  `clearMarkerCard` stub does `sink?.(null)`, with a comment saying exactly why a
  count-only stub would be wrong.

Two things worth handing on. `useMarkerInfo.ts:60` is **not** dead weight to be deleted on the
strength of this: it is what makes the branch independent of a cross-file ordering in a file
this plan does not own, and removing it would make correctness depend on `ChartEngine.ts:776`
staying above `:782` with nothing pinning that. Keep it. And the plan's own §8.3 already
corrected a wrong version of this claim (C2, where the earlier brief named `:44` instead of
`:55`); that correction is right too — `:44`'s equivalent, the hit-null `hover(null)` at the
current `:49`, is killed twice over by `useMarkerInfo.test.tsx:366-374`.

**R2. "L3's M1 is not really equivalent."** **The claim stands**, on the two arguments I could
re-derive. M1 gives an emission the level as its entry price in the parser
(`signalCard.ts:54`). Every reader of `entryPrice` in `frontend/src` is guarded:

- `useOverlayData.ts:245` and `:248` — unreachable for an emission, because `:231-243`
  `continue`s out of the loop before them;
- `SignalBoard.tsx:206` — the ENTRY cell is in the **else** of
  `signal.episodeEmission ? ... : ...` at `:195-215`, and the emission branch renders LEVEL
  instead;
- `SignalBoard.tsx:277` — passed to `PlacementSection` only inside `placement !== null`
  (`:272-281`), and an emission carries no `placement_path`.

⚠️ **One caveat on the record, not the code.** §8.4 says M1 "is equivalent on three
independent arguments, the third being that no emission on the wire carries `entry_price` at
all." That third leg is a **non-sequitur**: the mutant *injects* an entry price, so a claim
that the wire never supplies one establishes only that the mutation genuinely changes state,
which is an argument that it is **not** a no-op. The equivalence rests on the two guard
arguments alone, and those are sufficient. Worth correcting because it is a load-bearing count
("three independent arguments") that is really two.

**R3. "The hover → redraw → resolve cycle does not terminate."** `setHoveredMark`
(`hoveredMark.ts`) returns `false` when unchanged, and `useMarkerInfo.ts:44` hangs the
`invalidate()` off that return. The re-resolve reaches the same mark and the same code, so the
second pass asks for no redraw. Pinned by `useMarkerInfo.test.tsx:329-339`, whose comment
correctly notes that every other arm in the block passes with the comparison removed.

**R4. "F7's removal of `episodeType`/`confirmingAt` is unpinned."** §8.4 says no arm was
needed, which reads as a gap. `useOverlayData.test.ts:162-264` contains a `toEqual` shape arm
over the whole `BiasPinLive` object, and `toEqual` fails on an extra property, so re-adding
either field fails it. The §8.4 note is wrong about its own coverage, in the safe direction.

**R5. "The unmount path wipes a sibling chart's hover."** `useMarkerInfo.ts:103` is
`if (getHoveredMark() === ownHover) setHoveredMark(null);` with `ownHover` per-effect (`:41`).
Pinned by `useMarkerInfo.test.tsx:413-426`. The only way to break it is two charts hovering
the *same* code at once, which one pointer cannot do.

**R6. "`biasGroups` can produce an unstable lead across reloads."** `pins.ts:366-368` sorts
`b.ts - a.ts` and then breaks the tie on `code`, so the order is total and independent of
arrival order. This is the C5 finding from the earlier council, and it is fixed.

**R7. "`BiasGroup`'s non-empty-tuple type is decoration and `[0]` can still be undefined."**
`biasGroups` only inserts via `out.set(idx, [p])` (`:359`) and only grows via `g.push`
(`:360`), so no empty array can enter the map. `[0]` is sound.

**R8. "`bKey`'s `:`/`|` delimiters can collide, so a redraw is missed."**
`useOverlayData.ts:500-512` joins seven fields with `:` and marks with `|`, and `reasoning` is
free LLM text that can contain both. A collision needs one mark's reasoning to reproduce the
exact `|code:ts:side:conviction:threshold:levelPrice:reasoning` shape of the marks it is
replacing. That is adversarial, not accidental, and the wire is not adversarial here.
`reasoning` is also last in the tuple, so it cannot displace a field within its own segment.

**R9. "A product switch leaves stale bias marks on the chart."** The effect that owns
`syncSignals` closes at `useOverlayData.ts:924` with deps `[ds, controller, product, contract]`,
so a product change tears down and re-runs it; `lastBiasKey` is a fresh closure variable
starting at null, so the first `syncSignals()` at `:520` always redraws.

**R10. "A hovered mark whose level is off-screen is indistinguishable from one with no
level."** The tether renders the same in both cases (`pins.ts:289-291`, pinned by
`draw.test.ts:787-799`), but the **card** does not: `markerCardContent.ts:186` emits the level
row whenever `levelPrice !== null`. So a level exists and is legible; only the tether declines
to point at it. A degradation, not an ambiguity.

**R11. "Conviction is on a 0-100 scale, so `Math.min(Math.max(c,0),1)` saturates every
capsule."** `episodes/ledger.py:144-147` validates `0.0 < conviction_threshold <= 1.0` and
`episode_emission.py:97` rounds conviction to 4 dp on the same scale. The clamp at
`pins.ts:320` is a defensive no-op, which is what it should be.

**R12. "Something in the frontend exists only for the dropped L5."** Grepped `frontend/src`
for `L5`, `deep.?link`, `deepLink`, `intel link`, case-insensitive: **one hit**, and it is an
unrelated RANGE deep-link in `SpecialistsPage.tsx:55`. All seven `BiasPinLive` fields are read
by shipped code (`code` by the hover key and the hit, `threshold` by the card meter, the rest
by the capsule and the card). No L5 residue.

**R13. "O3's row arithmetic is wrong, or the arm is vacuous."** Checked the arithmetic
independently. `BIAS_ROW` gives rows 1..13, `TIME_CHIP_ROW` rows 14..28, `PAD_B` 29, so the two
are disjoint and both inside the band with the chip's bottom landing exactly on `H`. The
tablet spans rows -1..13, which is why the arm's `>= 0` bound excludes it deliberately. The
arm (`ChartEngine.test.ts:3036-3049`) is arithmetic rather than rendered, and its docstring
gives the right reason: a render exposes the overlap only at the one hover column that
collides.

**R14. "The capsule's stroke overlaps the chip or the axis line."** A 1 px stroke centred on
`H-padB+14` bleeds 0.5 px into the chip's first row, and the top edge bleeds 0.5 px into the
axis row. The chip's opaque `fillRect` at `:1472` draws after the overlay pass and covers it.
Sub-pixel and invisible; not a finding.

---

## Open questions

Neither confirmed nor refuted. Kept out of the findings deliberately.

1. **The capsule shows conviction with no reference to its gate, and the card in the same
   phase says a value without its gate cannot be interpreted.**
   `markerCardContent.ts:194-195`: *"The gate travels with the value or not at all. The
   predicate has two limbs, so 0.71 on its own cannot say whether this one fired."* The
   capsule's fill height is exactly 0.71 on its own. Within one product the threshold is a
   template field (`products/templates.py:245`), so it is usually constant across a chart —
   but `config/templates/*.yaml` is a **live bind mount**, so a threshold change lands
   mid-session and older capsules then carry a different gate from newer ones on the same
   chart. Whether a gate tick on the capsule is wanted is a design call whose product is
   something a human reads, so it is the operator's and not mine. Cost if wanted: about three
   lines beside `:320-328`.
2. **A long `reasoning` on the group lead is clipped with no affordance.**
   `markerCardContent.ts:180` splits the lead's reasoning uncapped, where the older members
   are capped to one line each with the stated reason that "three narratives is a card taller
   than the chart". `useMarkerInfo.ts:71-75` caps the card to the plot rect and `.mkcard`
   clips the remainder. The escape hatch is real — the L2 board carries each reasoning in
   full — so this may be exactly the intended tradeoff. I could not measure a typical
   `bias_reasoning` length without running anything, so I cannot say whether it clips in
   practice.
3. **Whether the five-plus commits between `147573f6` and the working tree touch these
   files.** Unresolvable without a shell. See TOOLING INCIDENT 2.

---

## What I verified

**Commands run: none.** The Bash tool does not execute in this workspace (seven probes, with
and without the sandbox). `npx tsc -b`, `npx vitest run`, `git show` and every mutation were
unrunnable, so **no mechanical gate outranks anything above**, and every kill is analytic. I
have written each trace out in full rather than asserting the result, so each one can be
checked or refuted by a leg that has a shell.

**Read in full or in the cited ranges:** `overlays/pins.ts` (whole), `overlays/hitIndex.ts`
(whole), `overlays/data.ts`, `overlays/draw.test.ts` (the spy, the bias block, the tether
block, the both-marks arm), `useOverlayData.ts`, `useOverlayData.test.ts`, `useMarkerInfo.ts`
(whole), `useMarkerInfo.test.tsx` (fixtures, controller stub, harness, the tether-seam block),
`hoveredMark.ts` (whole), `markerCardContent.ts` (the bias and news cases),
`engine/ChartEngine.ts` (layout, `hitMark`, `plotRect`, the hover publish/clear pair, the
overlay loop, the flash ring, the crosshair block, the marker-card hook),
`engine/ChartEngine.test.ts` (the O3 arm), `chartLayout.contract.test.ts`, `chart.css`,
`features/intel/SignalBoard.tsx`, `features/intel/signalCard.ts`, `store/overlaySettings.ts`,
`docs/work-inventory.md` D471-D474, `tasks/bias-surface-plan-2026-08-28.md` (STATUS block,
the L3 and L4 mutation tables, §8.3's C1-C5 table, §8.4's "what is NOT on this list"), and
`src/booksmart/episodes/ledger.py` plus `src/booksmart/signals/episode_emission.py` for the
conviction scale.

**Explicitly could not check:** anything requiring execution; the content of `147573f6` as
distinct from the working copy; browser-level rendering (including the `headless-uiscale.mjs`
clearance F-E refers to, and whether F-F's 1.5 px crosshair is visible at the deployed device
pixel ratio); how much of the NEWS_STATE producer is live, which sets how often F-A fires
today; and typical `bias_reasoning` length, which is open question 2.

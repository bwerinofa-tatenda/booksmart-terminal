# Axis-band collision - phase review (2026-08-31)

```
STATUS: complete
LAST UPDATED: all five findings (F1-F5), all five refutations (R1-R5), the clean
  list, the open questions and the verdict are on disk. One clean-list claim was
  corrected on the last pass (the `coveredGroups` cost bound cited a
  non-existent "session cap on emissions is 3"; the real bound is RING_CAP 250
  at overlays/data.ts:193, and the post-cluster anchor spacing is what binds).
TOOLS: Bash is DEAD on this leg. `echo hello`, `pwd; echo PROBE_OK`, a git probe,
  one call with dangerouslyDisableSandbox=true, and a real
  `npx vitest run src/features/chart/overlays/draw.test.ts` ALL returned
  "(Bash completed with no output)". So on this run there are NO mechanical
  gates: no `npx vitest run`, no `npx tsc -b`, no `git show`, no applied
  mutants, no perf measurement. Read/Grep/Glob work; Edit is disabled, so this
  file was produced by whole-file Write. EVERY claim below is ANALYTIC (traced
  by reading) unless it says otherwise, and is labelled at the claim.
  CONSEQUENCE FOR CITATIONS: I cannot run `git show df8794d4:<path>`, so I read
  the WORKING TREE (b0508229). The task states b0508229 adds only prose over
  df8794d4 and no code; I could not verify that, so line numbers are cited
  against the working tree and are believed equal to df8794d4.
CHECKED: overlays/pins.ts (whole), engine/types.ts (MarkHit),
  markerCardContent.ts (whole), overlays/data.ts, overlays/hitIndex.ts,
  engine/axes.ts paneMaps, useMarkerInfo.ts, ChartEngine.ts hover/publish/
  hit-index path, draw.test.ts (news block, D482 block, hit-index news and
  cover blocks, plus a sweep of every arm the step-A respacing could touch),
  markerCardContent.test.ts D482 block, store/chartSettings.ts markerInfo,
  chartPerf.test.tsx scope, tasks/band-collision-plan-2026-08-31.md (whole).
CONFIRMED: F1 major, F2 major, F3 minor, F4 minor, F5 minor.
OUTSTANDING: nothing. Everything checkable without a shell is checked; what a
  shell would have added is named in "What I could not verify" at the foot.
```

Reviewed revision: `df8794d4` (read via working tree `b0508229`).
Subject: axis-band collision - `newsGroups` screen-space clustering (step A) and
covered-tablet yields-the-band (step B).

**Cull: 9 raw candidates -> 5 verified, 4 refuted.**

---

## Findings

### F1 [major] `frontend/src/features/chart/engine/ChartEngine.ts:805` - a change of cover while a card is up is never published

`samePublished` is the gate on whether a re-resolved hover reaches the sink:

```ts
return p.x === h.x && p.y === h.y && p.kind === h.kind && sameMark(p.mark, h.mark);
```

`sameMark` (`ChartEngine.ts:120-124`) is `a.length === b.length && a.every((m, i) => m === b[i])`
over the group array, and `biasGroups` rebuilds the array each frame from the SAME
`BiasPinLive` object references held in the ring, so two frames' bias hits for one
capsule compare equal. **`under` is not in the comparison at all.**

`ChartEngine.ts:1509-1512` re-resolves after every draw while a card is shown, so
the new hit IS computed - it is then discarded by this equality.

Failure scenario A (the D482 hole re-opens):
1. Trader hovers a bias capsule on bar B. No release within 3.5 px. Card publishes
   with `under === undefined`.
2. A `NEWS_STATE` frame lands a release on bar B. `applyNewsState` replaces
   `news` and invalidates; `overlays/data.ts:234-236` says this list is a
   wholesale snapshot, not a ring.
3. Next draw: the tablet is now covered, so it draws a 5 px lip, no glyph, no
   badge and **pushes no hit** (`pins.ts:558-587`). The bias hit now carries
   `under`.
4. `resolveMarkerHover` computes it, `samePublished` returns true, the sink is
   never called. The card on screen still has no `release this bar` block.
5. Net: the release is legible NOWHERE - not as a tablet (it pushes nothing) and
   not on the card (not republished) - until the pointer leaves the capsule and
   returns. That is exactly the state D482 was written to make impossible.

Failure scenario B (the card asserts a release that is gone): same capsule, card
already showing `release this bar / 13:30 Core CPI m/m`; the next NEWS_STATE
snapshot drops that row as out of window. x, y, kind and the bias group are all
unchanged, so the card keeps printing a release the chart no longer carries.

Why this is new in `df8794d4`: `under` is introduced by this commit. Under D481
the covered tablet pushed its own entry and the bias hit's content did not depend
on the news list at all, so no equality could go stale on it.

Not covered by any test: every D482 arm calls `draw()` once and reads the pushed
`hits` array directly (`draw.test.ts:1328-1345`, `:2488-2500`); none goes through
`resolveMarkerHover` / `samePublished`.

Suggested fix: add the `under` identity to `samePublished`, e.g. compare
`(p.kind === 'bias' ? p.under : undefined)` against the same on `h` with the
existing `sameMark`. One extra clause, the same shape as the `mark` comparison
already there.

ANALYTIC - traced by reading `ChartEngine.ts:120-124`, `:787-806`, `:1505-1512`,
`pins.ts:376-388`, `pins.ts:514-521`, `overlays/data.ts:234-236`. Not executed:
Bash is dead on this leg, so I could not drive the engine through two frames.

---

### F2 [major] `frontend/src/features/chart/overlays/pins.ts:610` - the cross-bar `under` path is asserted by NO arm, and a one-token mutant on it survives the whole suite

This is the mutant the set does not carry. `coveredGroups` keys its output by the
CAPSULE's bar index:

```ts
out.set(ci, g);   // pins.ts:610
```

Mutate to `out.set(ni, g)` - key it by the tablet's bar instead. `drawBiasPins`
reads `covered?.get(idx)` with `idx` the CAPSULE's bar (`pins.ts:377`), and the
news pass reads `new Set(covered.values())` (`pins.ts:161`), which is unaffected.
So under the mutant:

- the tablet is still hidden (it is still a value of the map), and
- the capsule gets `under === undefined` whenever `ci !== ni`.

**Surviving behaviour is a real user-visible defect**: at a slot narrow enough for
a capsule to cover the tablet on the NEXT bar - the plan's own worked case, "at
the 1M range a slot is about 1.4px" (`draw.test.ts:2549-2551`, plan §2.3) - the
release is hidden AND absent from the card. That is the pre-D482 state with an
extra 3 px of lip.

Why it survives. `under` is asserted at exactly ONE place in `draw.test.ts`:

```
grep -n '\bunder\b' draw.test.ts  ->  1127, 1130 (a local variable named `under`),
                                      1385 (the only assertion)
```

`:1385` is inside `both([econ({key:'A'}), econ({key:'B'})])`, where the bias pin
and both releases are at `ts: 200`, so `ci === ni === 1` and the mutant is
identical to the original. Every cross-bar cover arm is in the hit-index block and
asserts only `hits.length` and `pickHit(...).kind`:

| arm | line | what it asserts | kills `out.set(ni, g)`? |
|---|---|---|---|
| resolves to the capsule one bar over | 2547 | `hits.length === 1`, `pickHit -> 'bias'` | no |
| covers to the pixel | 2567 | `pickHit -> 'bias'` | no |
| covers a tablet on EITHER side | 2574 | `pickHit -> 'bias'` | no |
| hands the release to the capsule entry | 1381 | `h.under` keys | no (same bar) |

I worked each of those four through by hand against the mutant and all four stay
green. So the plan's "11 of 11 killed" does not cover the keying, and the keying
is the single line the one-to-one property is cashed out through.

Suggested fix (test only, the code is correct): add one arm to the hit-index cover
block that asserts `under` on a CROSS-BAR cover, e.g. inside `atSlot(1.4, 300)`
narrow the hit to `kind === 'bias'` and assert
`h.under?.map((o) => o.key)` equals the release's key. One arm, and it kills the
mutant outright.

ANALYTIC - the mutant was reasoned against the code and against each arm's inputs,
not applied. Bash is dead, so I could not run the suite with it in place. The
grep result above IS executed (Grep tool), the mutant trace is not.

---

### F3 [minor] design: with `markerInfo` off, the lip is a mark the trader can see and cannot interrogate - which refutes the plan's decisive argument in that one configuration

The plan's §2.2 argument for yielding is an asymmetry: *"Yielding's worst case is
today's behaviour; lifting's worst case is a new false claim."*

That holds only while the card exists. `markerInfo` is a per-product user toggle
(`store/chartSettings.ts:23`, default `true` at `:34`, an explicit `false`
preserved at `:68` and pinned by `chartSettings.test.ts:29`). When it is off the
engine passes no `pushHit` at all (`ChartEngine.ts:1310-1314`), so there is no hit
index and no card.

In that configuration a covered release renders as an 11 x 5 px blank rounded
stub above a capsule, with no glyph, no badge, no root, and no route to its
meaning anywhere in the UI. I checked for a second surface and there is none: the
only consumers of `NewsPinLive` outside the draw pass are `markerCardContent.ts`
and `useOverlayData.ts` (grep over `frontend/src` for `news`, case-insensitive:
22 files, of which the only UI ones are the chart overlay, the hover card, and
`OverlayPopover` which is the gear toggle). There is no news list, no L2 panel.

So yielding's worst case in that configuration is NOT today's behaviour. Today a
covered tablet is fully hidden and the trader sees nothing; after this change they
see something and cannot find out what it is, which is a new confusion rather than
the old silence. It is the exact failure the task named.

This does not overturn the ruling - the toggle defaults on and the confusion is
mild next to a mark that lies about a price - but the plan's argument as written
is stated unconditionally and is not.

Suggested fix: state the dependency in the D482 row, or (cheaper and better) keep
the covered tablet's glyph when `pushHit` is absent, since with no hit index there
is no picker ambiguity to resolve and the glyph is then the only thing left. The
draw pass already has `pushHit` on `DrawContext`.

ANALYTIC - traced by reading; the "no second surface" claim rests on an executed
Grep over `frontend/src`, the rest on reading.

---

### F4 [minor] `frontend/src/features/chart/markerCardContent.ts:199` - the covered release loses its whole payload, and which version the trader gets depends on the zoom

`under` prints `${cardTs(o.ts)} ${o.name}` and nothing else. The news card for the
same row (`:210-245`) prints the currency and impact, `Actual · Fc · Prev`, the
computed surprise (`beat fc by 0.1pp`, `markerCardContent.ts:62-77`), and the
`awaiting print` / `no print recorded` state.

This matches the plan's §2.4 item 3 verbatim, so it is not scope drift. It is
still worth naming, because cover is decided by pixel distance and therefore by
the zoom:

- Slot 5 px, bias and release on adjacent bars: not covered (5 > 3.5). Hover the
  tablet -> `USD · High`, `Actual 0.2% · Fc 0.1% · Prev 0.1%`, `beat fc by 0.1pp`.
- One wheel notch out, slot 3 px: covered. Hover the capsule -> `13:30 Core CPI
  m/m`. Same release, same second, and the surprise - the one number that decides
  whether the print mattered - is gone with no cue that anything was dropped.

Fix, if taken: append the same `Actual · Fc · Prev` span the news card composes,
or at minimum the `parseRelease` surprise span, to each `under` line. `parseRelease`
is already exported from this module.

ANALYTIC.

---

### F5 [minor] `frontend/src/features/chart/overlays/pins.ts:550-555` - a covered tablet still paints its full 15 px body under a translucent capsule, and tints it

`hidden` gates the root, the glyph, the badge and the push, but not the fill or
the stroke, so a covered tablet fills 11 x 15 at `top = band offset -4`, i.e. down
to band offset 11. The capsule spans offsets 1 to 14 and its GROUND is
`mix(col, BIAS_GROUND_ALPHA)` = 25 % alpha (`pins.ts:354`). With a conviction of
0.5 the top 6.5 px of the capsule is that translucent ground, and a released
tablet is solid `C.mid`, so the grey body shows through offsets 1 to 7.5 and the
capsule's unfilled half reads grey-tinted rather than as the background.

Not a regression - the pre-D482 tablet sat 3 px lower and tinted MORE of the
capsule - and not a correctness bug. It is 10 px of paint per covered tablet that
nothing can see plus a colour artefact, where clipping the covered draw to the lip
would remove both. Flagged as the one place the change could be materially
simpler, not as a defect.

ANALYTIC.

---

## Refuted

### R1 - "one capsule covers at most one tablet, and one tablet by at most one capsule" HOLDS

I attacked this hardest and could not break it. Each link checked:

- `i2x` is `(i) => ((i + 0.5) / g.slots) * g.plotW` (`engine/axes.ts:69`). Linear
  and strictly increasing in `i` for `slots > 0, plotW > 0`. No non-linearity to
  exploit and no quantisation inside it.
- Both cluster loops (`pins.ts:418-427`, `:655-664`) start a new cluster only when
  `i2x(idx) - i2x(anchor) >= CLUSTER_PX`, iterating `idx` ascending. Consecutive
  anchors are therefore `>= CLUSTER_PX` apart, and by monotonicity of `i2x` ALL
  anchors are pairwise `>= CLUSTER_PX` apart.
- Cover is `|i2x(ni) - i2x(ci)| <= 3.5` (`pins.ts:609`), a 7 px window. Two tablet
  anchors are `>= 11` apart and two capsule anchors `>= 18` apart, so neither pair
  fits in one 7 px window. Margin is 4 px on the tighter side.
- Degenerate `i2x` (slots 0 -> NaN, plotW <= 0 -> non-increasing) makes the `>=`
  test always false, collapsing each side to a SINGLE cluster. Still one-to-one.
- The future-clamp (`pins.ts:641-650`) writes into `byBar` BEFORE the cluster
  loop, so a clamped release is an ordinary bar index by the time spacing is
  measured. It cannot produce a second anchor inside 11 px. The clamp also cannot
  create a second index: everything clamped goes to `n - 1`.
- `coveredGroups` measures on the same `i2x` and the same anchor indices the two
  passes draw at, so there is no anchor-versus-drawn-position mismatch.

So the `break` at `pins.ts:612` and the capsule-keyed `out.set` are sound, and
`under?: NewsGroup` being singular rather than a list is justified. Note this is
a claim about the CODE being safe; F2 is a claim about the TESTS not pinning it.

ANALYTIC - the arithmetic is by hand, not executed.

### R2 - the 5 px lip IS reachable; it is not an undiscoverable affordance (when the card exists)

I expected to find the lip visible and un-hoverable. It is not.

Capsule hit centre: `bandHitY = H - padB + 1 + 6.5`, band offset 7.5
(`pins.ts:65-67`). `hitR = circumradius('capsule', 6.5) = hypot(9, 6.5) = 11.1018`
(`hitIndex.ts:42`); `hitRadius` adds `HIT_SLOP_PX = 3` -> **14.1018**.

Covered lip: band offsets `-4` to `1`, `X +/- 5.5` (`pins.ts:521`). Worst point is
a top corner: `hypot(5.5, 11.5) = 12.748 < 14.1018`. Top centre is 11.5. So every
visible pixel of the lip resolves to the capsule, and the card it opens carries
the release.

Checked for a competing nearer centre: an uncovered tablet one bar over at the
default 10 px slot has centre distance `hypot(10, 11.5) = 15.24` against its own
`hitRadius(9.301) = 12.301`, so it does not cover the point and cannot steal it.

(F3 is the residue of this attack: reachable only while `markerInfo` is on.)

ANALYTIC - arithmetic by hand off `hitIndex.ts:10-12, :42, :51-53, :72-74` and
`pins.ts:65-67, :521`.

### R3 - the engine DOES re-resolve when cover changes between frames; nothing holds a stale `MarkHit`

`ChartEngine.ts:1509-1512` re-runs `resolveMarkerHover()` at the end of every draw
while `markerShown`. The stale-card risk is not in the holding; it is one layer up
in the publish equality, which is F1.

### R4 - step A did not silently change the meaning of any pre-existing arm

The hazard the task named is real: the harness slot is 10 px against an 11 px
cluster distance, so any two news pins on ADJACENT bars now merge by default. I
swept every arm in the news block for it. Bars sit at ts 100/200/300 -> indices
0/1/2 -> x 0/10/20, and the last bar's window runs to 400.

| arm | line | pins | spacing | changed? |
|---|---|---|---|---|
| ONE tablet for two releases on the same bar | 1068 | ts 200, 250 | both index 1 | no - same bar either way |
| keeps two bars apart once the tablets clear | 1101 | ts 100, 300 | idx 0/2, 20 px | **respaced**, and correctly: the arm now bounds the merge from above |
| re-leads a merged group | 1133 | ts 200, 300 | idx 1/2, 10 px | new arm, comment states the cross-bar merge |
| leads with the economic release | 1142 | ts 200, 250 | both index 1 | no |
| leads on earliest, then on the name | 1153 | ts 200/250 and 200/200 | same bar | no |
| the five clamp arms | 1165-1203 | one pin each | n/a | no |
| the four hover-rule arms | 1205-1244 | one pin each | n/a | no |
| extends the hovered mark only | 1246 | ts 100, 300, 310 | idx 0 and idx 2 x2 | **respaced**, comment says so; B and C share bar 2, A is 20 px clear |
| glyph centring, badge placement | 1289, 1300 | one pin / same bar | n/a | no |
| hit-index: ONE entry for a bar | 2446 | ts 200, 250 | both index 1 | no |

Two arms were respaced, both are the two the task and the plan already name, and
both keep a meaning that is still worth asserting. No arm was left asserting
something the merge now satisfies for a different reason.

The strongest boundary arm is `:1120`, which overrides `i2x` to 11 and 10.9 and
asserts 8 corners then 4. That pins the distance to the pixel AND separates
`NEWS_W` from `NEWS_H`, so a mutant setting the distance to `BIAS_W`, to `NEWS_H`,
or to 0 dies there.

### R5 - the temporary mutation scaffold was fully removed and `coveredHitX` is gone

`grep -n 'hidden|if \(true|coveredHitX'` over `frontend/src` returns, in
`pins.ts`, exactly `:520 const hidden`, `:521` (the rise), `:529 if (!hidden)` and
`:558 if (!hidden)`. No `if (true`, no per-statement guard residue, and
`coveredHitX` returns **zero** hits anywhere in `frontend/src`, so the plan's
step B4 retirement is complete. (Executed - Grep tool.)

---

## Checked and clean

- **Gear wiring** (`pins.ts:157-162`). `capsules`/`tablets` stay gated on their
  own gear keys; `covered` is null unless BOTH are non-null, so the news pass gets
  an empty set and the bias pass `undefined`. A gated-off capsule cannot cover
  anything, pinned by `draw.test.ts:1399` and `:2581`.
- **`under` carries the whole group**, not the lead (`markerCardContent.ts:199`
  maps every member), and `markerCardContent.test.ts:346-352` pins it.
- **Card ordering.** The release block is appended last, after the level, the
  narrative and the collapsed-group lines, pinned by
  `markerCardContent.test.ts:354-358`.
- **Hover identity.** `useMarkerInfo.ts:66` keys `setHoveredMark` on the bias code
  for a bias hit, so a covered tablet's `isHovered` is correctly false and its
  (skipped) hover rule cannot fire.
- **The `!hidden` guard covers exactly the three claimed sub-behaviours** - root,
  glyph plus badge, hit push - and nothing else. The tablet body sits outside it,
  which is what leaves the lip (and see F5).
- **The bias card's `time` field spans the bias group only** (`:202`), while each
  `under` line carries its own `cardTs(o.ts)`. So a release at a different second
  from the emission is stamped correctly on its own line; the header time is
  scoped by the `BIAS LONG` label. I raised this as a candidate and refuted it.
- **`markerCardContent.test.ts` arms do not self-compute.** Expected strings are
  literals derived from an independently written `Africa/Harare` formatter, not
  from the module under test - the file says so at `:22-30`.
- **Per-frame cost of `coveredGroups`.** O(capsules x tablets), both post-cluster.
  Capsule anchors are >= 18 px apart and tablet anchors >= 11 px apart, so on an
  1100 px plot the ceiling is about 61 x 100 = 6,100 cheap iterations; the bias
  ring is separately capped at 250 (`overlays/data.ts:193`, `RING_CAP`), so the
  post-cluster anchor spacing is the binding bound. Not worth hoisting. Note the
  perf gate (`chartPerf.test.tsx:1-7`) measures React re-renders and
  draws-per-frame, NOT per-draw cost, so it would not have caught a regression
  here either way.
  (CORRECTION, last pass: this entry first cited "the session cap on emissions is
  3" against a garbled `pins.ts`/`data.ts` pair. No such cap exists; `data.ts`
  carries `RING_CAP = 250` and nothing smaller. The conclusion is unchanged
  because the anchor-spacing ceiling was always the binding half.)
- **`newsGroups` empty-buffer path.** `live` is `n > 0 && ...`, and with `n === 0`
  the clamp branch is skipped and `visibleIndexForTs` culls. No crash.
- **`anchor = 0` initialiser** is never read: `cluster === null ||` short-circuits
  on the first iteration, and even if the operands were swapped the result would
  be identical.

---

## Open questions

1. **Is 5 CSS px legible at 1x, at `noprint`'s 0.35 alpha?** The plan's own
   measurement 4 only establishes that it is 10 device px at 2x. At 1x the lip is
   an 11 x 5 stub with a 1 px stroke, so roughly a 9 x 3 interior, and at 0.35
   alpha over the pane ground I cannot say. The plan lists it under OPEN and that
   is the right place for it. Needs eyes on a 1x display, not a test.
2. **The 4 px of plot intrusion.** A covered tablet's lip crosses the axis line at
   `H - padB` (`ChartEngine.ts:1254-1255`) by 4 px, against 2 px for an uncovered
   one, so the covered mark protrudes twice as far into the price field as the
   uncovered one. I do not think this reaches the "reads as sitting at a price"
   failure the plan rejects lifting for - 4 px hard against the axis reads as
   attached to it - but it is the one place the yielding design moves in the
   direction of the thing it rejected.

---

## What I could not verify

Bash was dead for this entire leg, so none of the following was run and none of it
should be read as confirmed by me:

- `npx vitest run src/features/chart/` - the plan's "2433 passed across 188 files".
- `npx tsc -b`.
- The plan's mutation claims: "6 of 6 killed, five by exactly one arm" (step A)
  and "11 of 11 killed, SIX by exactly one arm" (step B). F2 is my reasoned
  counter-example to the completeness of the step B set; it was not applied.
- `git show df8794d4:<path>`, so I could not confirm that the working tree
  (`b0508229`) is code-identical to the reviewed revision. All line numbers are
  against the working tree.
- Any pixel or DPR observation (open question 1).

---

## Verdict

**fix-first.** F1 is a live-path defect that re-opens the exact hole D482 exists to
close, and it is one clause in `samePublished`. F2 is a one-arm gap over the case
the plan itself calls the common one. Neither is architectural: the design in §2 of
the plan survives the attack, the one-to-one property survives it (R1), and the lip
is reachable (R2).

Not an escalation. This touches no irreversible operation, no live trading or
emission path, and is one phase of a plan rather than a whole-plan close. It is
frontend draw and hover code, reversible by revert, and `frontend/dist` is not
written by anything here.

One caveat the caller should weigh: with no shell there were no mechanical gates on
this leg, and this repo's own rule says a mechanical gate outranks a reviewer's
reasoning. F1 and F2 are both reasoned, not executed. If the leg is worth
re-running with a working `Bash`, the two commands that would settle them are
`npx vitest run src/features/chart/` with `out.set(ci, g)` mutated to
`out.set(ni, g)` (F2 predicts GREEN, i.e. the mutant survives), and a two-frame
engine test that adds a release under a hovered capsule (F1 predicts the sink is
not called a second time).

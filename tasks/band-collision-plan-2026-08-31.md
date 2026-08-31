# The axis band's collision surface: a plan

Written 2026-08-31 on Fable 5 at max effort, for implementation on **Opus 5 at high effort**.

This plan closes the three items the bias-surface plan left open at its close. Two of them were
routed to the operator as design calls; the operator delegated both on 2026-08-31 with *"I'll go
with your recommendations for these items, I want you to plan for their implementation, pause
before we switch to opus at high effort for the work"*.

⚠️ **Per D298 the resulting calls are MINE, not the operator's.** Record them as *operator went
with a decision I recommended*. Ratifying is not authoring, and it is not review either: the
operator is agreeing to reasoning I claimed to have already done, so the diligence bar sits on
this file and not on their message.

Source items, in the plans that raised them:

- `tasks/bias-surface-plan-2026-08-28.md` §10.4: is there a neutral chart glyph?
- `tasks/bias-surface-plan-2026-08-28.md` §10.5: the news tablet is invisible under a capsule.
- `tasks/news-mark-plan.md` §A.1 clustering: `newsGroups` groups by bar index, which no longer
  mirrors `biasGroups` as that section says it does.

---

## STATUS

```
STATUS:       CODE COMPLETE, PHASE REVIEW IN FLIGHT. All three items are
              built, gated, committed and pushed. An opus-phase-reviewer
              is running at xhigh against df8794d4; see NEXT.
LAST UPDATED: 2026-08-31, fifth write, in the turn the review was
              dispatched. STEPS A, B AND C ARE GREEN.
DONE:         STEP A (news clustering), red at 3ec6b4f6 and 34bdbe08,
              green at 7c00462a. Mutation 6 of 6 killed, five of the six
              by exactly one arm each.
              STEP B (the covered tablet yields the band), red at
              459c6b05 (eight arms, six failing, two controls green),
              green at df8794d4. Mutation 11 of 11 killed, SIX of the
              eleven by exactly one arm each. The three sub-behaviours
              behind the one `!hidden` guard were isolated with a
              temporary scaffold (outer `if (true)` plus a per-statement
              guard) so no arm in the set rides on another.
              STEP C, the record: 046de7af carries this plan, D482, the
              delegation entry in tasks/operator-rulings.md, the §10.4 and
              §10.5 closes and the news-mark-plan pointer; the D481
              superseded-by pointer is in the commit carrying this line.
              GATES: whole frontend suite 2433 passed across 188 files;
              npx tsc -b clean; Vale 0 on changed lines. No tape learning
              arose, so docs/market-dynamics-ledger.md is untouched.
NEXT:         ⚠️ AN AGENT IS RUNNING. The operator set effort to xhigh and
              the phase review was DISPATCHED on 2026-08-31. It is the one
              piece of state here that lives outside this tree, so a
              resume cannot rebuild it and these five facts are what it
              needs:
                agent:  opus-phase-reviewer, xhigh
                commit: df8794d4 (cite findings against THAT revision:
                        git show df8794d4:<path>, not the working copy,
                        which has moved to b0508229)
                scope:  the two clusterings and their interaction, the
                        cover pairing and its at-most-one claim, the
                        covered tablet's suppressed draw and hit, `under`
                        on MarkHit, the mutation set, and the design call
                        itself
                report: docs/band-collision-phase-review-2026-08-31.md,
                        un-ignored by a !docs/ line in .gitignore in the
                        commit carrying this block
                check:  ls docs/band-collision-phase-review-2026-08-31.md
                        An empty result after the agent is gone is a LOST
                        GATE and an incident to raise, not a schedule
                        item to carry.
              AFTER the report lands: read it, decide which findings are
              taken, and per the §8.1 protocol implement fixes at opus
              high, which is another operator effort change.
              Everything in DONE is committed and pushed through
              b0508229, so an interruption loses only the running agent.
              ⚠️ TWO THINGS A RESUME MUST NOT RE-DERIVE. The test harness
              slot is 10px, UNDER the 11px cluster distance, so any two
              news pins on adjacent bars merge by default and an arm
              wanting two tablets must space them two bars apart or
              override i2x. And the covered tablet's top is TOP - 3 in
              that harness, because the lip is 5 against a rise of 2.
DECIDED:      D-1 the neutral chart glyph is NOT built (§1).
              D-2 a fully covered tablet YIELDS the band and keeps a lip,
              rather than lifting out of the band or merging into a new
              mark (§2). This supersedes D481's hit snap and retires
              `coveredHitX`.
              D-3 `newsGroups` clusters in screen space, mirroring
              `biasGroups` as its own spec already says it does (§3).
              D-4 step B3's arm retargeting was folded INTO the green
              commit rather than following it, because two of D481's arms
              assert a hit count the fix changes and splitting them out
              would have left the tree red at a commit. Only the record
              half stayed separate.
OPEN:         Nothing blocking. The lip height (5px) and the card wording
              are the two things most worth a second look on screen, and
              both are one-line changes now the mechanism is in.
              ⚠️ One observation, not a defect of this work: a full-suite
              run mid-session returned one failure in
              frontend/src/features/heatmap/heatmapDevRoute.test.tsx,
              which passed alone and passed on the immediate re-run. The
              peer session reverted its heatmap working-tree edits during
              that run, so vitest read a tree that changed under it. Worth
              knowing before anyone treats a lone heatmap failure here as
              a regression.
```

---

## What was measured

Four things, because each one decides a call below and none of them was safe to reason about.

| # | Question | Command | Answer |
|---|---|---|---|
| 1 | Does a non-directional signal ever reach the chart? | `select signal_type, count(*) ... from booksmart_data.signals group by 1` | **390 of 390 rows are LONG or SHORT.** Zero others in the whole history, emission rows included. |
| 2 | Is the null side already pinned? | `useOverlayData.test.ts:230` and `:252` | Yes, both surfaces, and `''` as well as `NEUTRAL`. |
| 3 | Is there room in the band below the capsule? | `ChartEngine.ts:58,69` against `pins.ts:56` | **None.** `PAD_B` is 29, the capsule holds band rows 1 to 13, and D473 gave rows 14 to 28 to the crosshair time chip. |
| 4 | Is a 5px lip legible? | `ChartEngine.ts:1109,1138` | The canvas is DPR-scaled, so 5 CSS px is 10 device px on a 2x display. |

Measurement 1 is the whole of §1's answer. Measurement 3 is why §2 cannot be solved by moving
either mark down, which is the cheapest shape and the first one anybody reaches for.

---

## 1. The neutral chart glyph: it is NOT built

**Ruling (mine, ratified): `pinSide` keeps returning null for a side that is neither LONG nor
SHORT, and a null side keeps drawing nothing.** §10.4 of the bias-surface plan closes with this
answer and no code.

The reasoning the plan already carried was that a capsule and a triangle each ARE a direction, so
neither has a neutral rendering to fall back on (F6, then G2). What the plan could not say, and
measurement 1 now does, is the **rate**: across every signal this system has ever stored, not one
was non-directional. The null branch is a defensive path against a malformed payload, not a market
state. A glyph for it is a fourth thing in the band for a trader to learn that has never once
appeared, and the first time it did appear it would mean "a card arrived broken".

**What a trader loses, stated plainly:** a card whose side does not parse is invisible on the
chart. It is not lost, because `SignalBoard.tsx:63` already renders it on the list as `●` with the
neutral variant and prints the raw type or an em dash. So the list is where a malformed card
surfaces, and that is the right surface for it.

**Work: none.** Measurement 2 shows both arms already exist. This section is the record, plus the
`Dnnn` row and the §10.4 close.

---

## 2. The covered news tablet: it yields the band and keeps a lip

This is the substance of the plan.

### 2.1 The defect as it stands

On a bar carrying both marks, the capsule is 18x13 at band row 1 and the tablet is 11x15 at band
row -1. The tablet is narrower and its bottom aligns with the capsule's, so **the whole tablet is
inside the capsule except its top 2px**, and the capsule draws over it. A trader cannot see that a
release happened. D481 then made the covered tablet unreachable by pointer as well, on purpose:
the capsule owns the pixels, so the capsule owns the clicks.

That fix was right about the picking and left the visibility open, which is what §10.5 is.

### 2.2 The fork, and it is forced by measurement 3

The band has no spare rows. So every possible fix falls on one side of a line:

- **Keep the tablet's own glyph visible.** Its glyph sits at the tablet's centre, so the tablet
  must move roughly 14px clear of the capsule, which puts a glyph in the **price field**.
- **Stay in the band.** Then the tablet's glyph is covered whatever else is done, and the release
  has to reach the trader some other way.

**Ruling (mine, ratified): stay in the band.** A fully covered tablet gives up its glyph, shows a
legible lip above the capsule, pushes no hit entry of its own, and travels on the capsule's card.

**Why, and the argument is about which mistake is worse rather than which design is prettier.**
Lifting the tablet into the plot risks a trader reading a floating mark as sitting at a price,
which is a false claim on a chart and the exact confusion the band exists to prevent. Yielding
risks a trader seeing a lip, not knowing what it means, and not hovering. **Yielding's worst case
is today's behaviour; lifting's worst case is a new false claim.** That asymmetry decides it.

Yielding also has a property no other shape has: on a covered bar there is exactly **one** hit
entry, so the whole G1 class of picker ambiguity becomes unreachable rather than resolved.

### 2.3 The four shapes that were rejected, and what each died on

| Shape | What it is | Why not |
|---|---|---|
| **Horizontal offset** (§10.5 shape 1) | Draw the two side by side within the bar | Both marks then lie about their time, and the x IS the claim for both. At the range where this bites a slot is about 1.4px, so a 15px offset puts the release about ten candles from where it happened. |
| **Taller band** (§10.5 shape 2) | A second band row for the tablet | Pays about 15px of plot height on every chart, on every product, in every session, for a case that only arises when the two coincide. It is the one shape whose cost is unconditional. D473 has just spent the band's last spare rows. |
| **Merge into one mark** (§10.5 shape 3) | A single glyph carrying both | Invents a fourth band glyph, and destroys the wider-than-tall against taller-than-wide contrast the two shapes were deliberately chosen for. Largest build of the four. |
| **Lift on collision** (not in §10.5) | Raise the covered tablet clear of the capsule, keep two cards | The strongest rejected option, and the only one that keeps both glyphs. Rejected on the asymmetry in §2.2, and on two interactions: the capsule's own tether then crosses the raised tablet, and a tablet raised far enough to clear the capsule but not far enough to escape its hit circle recreates the G1 inversion exactly. |

### 2.4 The design

Four parts. The cover test is unchanged from D481: `|capsuleAnchorX - tabletAnchorX| <= 3.5`, that
is `(BIAS_W - NEWS_W) / 2`, which is where the two marks' edges meet. **Partial overlap, 3.5 to
14.5px, is untouched**: the tablet is visible there, so it keeps its glyph, its tether, its own hit
centre, and its own card.

1. **Draw.** A covered tablet raises from `NEWS_RISE` 2 to `NEWS_LIP` 5, so 5px of it clears the
   capsule's top edge. It draws **no currency glyph** (a 9px character in a 5px lip renders as a
   sliver of a letter, which reads as a rendering fault), **no `xN` badge** (it sits at `X + 6.5`,
   inside the capsule's `±9`, so it is covered today and would stay covered), and **no tether**
   (the capsule at the same anchor already draws one, and two dotted columns on one bar is noise).
   The `noprint` alpha still applies, so a release nobody recorded shows a faint lip, which is
   honest.
2. **Hit.** A covered tablet pushes **nothing**. The capsule's entry gains an optional
   `under?: NewsGroup`, a new field on the `{ kind: 'bias' }` member of the hit union at
   `engine/types.ts:271`.
3. **Card.** `markerCardContent.ts` `case 'bias'` appends, when `under` is present, a row reading
   `release this bar` and then one line per member as `HH:MM name`, on the news card's own pattern.
   Nothing interpretive: a release is context, per the news plan's operator rulings 1 and 2, so the
   bias card states it and says nothing about it.
4. **Retire `coveredHitX`.** Its predicate becomes the draw-and-push decision, and a covered tablet
   that pushes no entry can never reach the snap. Dead code my own change creates, so it goes in the
   same change (§6 of AGENTS.md).

⚠️ **This supersedes part of two council-reviewed fixes and that must be said out loud in the row.**
D481's snap is retired outright. F-G1's `bandHitY` **stays**, because two band marks that are both
visible still have to agree on a hit centre; what changes is that its same-bar arms now pass because
there is one entry rather than because a tie resolves. Those arms get retargeted honestly rather
than left to pass for a reason they no longer describe.

### 2.5 Why the lip is 5

Three rows more than the 2 it has today, of which the tablet already spends one inside the band
(row 0) and the rest in the plot. At 5 the lip is 11px wide with a 1px stroke, leaving a 3px
interior, so it reads as a shape and not as a line; measurement 4 doubles that on a 2x display.
Lower and the `noprint` case at 0.35 alpha disappears. Higher and every extra row is plot
intrusion bought for a case that is already handled. It is a constant with its reason beside it, so
moving it later is one line.

---

## 3. `newsGroups` clusters in screen space

**Ruling (mine, ratified): `newsGroups` gains the same anchor-measured screen-space merge
`biasGroups` got under F-G4, at `NEWS_W`.**

This is not a new design. `tasks/news-mark-plan.md:554` specifies the clustering as *"unified,
mirrors `biasGroups`"*. F-G4 then moved `biasGroups` off bar indices onto a screen-space cluster,
because a bar index catches only an exact collision while the mark is a fixed pixel width and the
slot is not. The news side stayed where it was, so the file no longer does what its own spec says.
Bringing it across executes that spec rather than overruling it.

**What it fixes:** two releases on adjacent bars currently draw two tablets on top of each other,
and the `xN` badge counts only one of them, so a trader reads two releases as one and the count
agrees with neither.

**Why it must land first.** §2's cover test compares a tablet anchor against a capsule anchor. If
tablet anchors can sit 1.4px apart, one capsule can cover several of them and `under` stops being a
single group. With both sides clustered, capsule anchors are at least 18px apart and tablet anchors
at least 11px, while cover is at most 3.5px, so **at most one tablet is covered by at most one
capsule**. That is what makes `under` a single optional field instead of a list, and it is a
property of the ordering rather than an assumption.

**Ownership.** This item belongs to `tasks/news-mark-plan.md`, whose STATUS reads BUILT AND VERIFIED
with only an operator-gated deploy outstanding. Nothing is in flight there and the working tree is
clean, so routing it back would leave it in a complete plan with nobody on it. It is taken here,
and the news plan's §A.1 gets a pointer to this file in the same commit.

---

## 4. Steps

Every step is a red commit then a green commit, path-scoped, with the STATUS block updated in the
same turn. Red before green is binding: the failing test is committed on its own so the red state
is in git history.

**A. News clustering.**

- **A1 red.** Two econ releases on adjacent bars at a 1.4px slot. Assert one tablet is drawn, at the
  leftmost bar's anchor, and that the group carries both members so the badge reads 2. A control at
  a wide slot keeps two tablets. A second control asserts a dense run does not chain into a smear,
  which is the arm F-G4's M3 needed.
- **A2 green.** Mirror `biasGroups:398-407`: sort the bar map, walk it, and merge anything inside
  `NEWS_W` of the **anchor** rather than of the previous member. The merge runs after the existing
  future-clamp, on the final index map. `newsGroups` takes `i2x`, which `drawNewsPins` already has.
  Re-sort each merged group, because the merge appends across bars and the lead order is econ, then
  earliest, then name.
- **A3 mutants.** Distance to 0; measured from the previous member instead of the anchor; the
  re-sort dropped; the merge placed before the clamp instead of after.

**B. The covered tablet yields.**

- **B1 red.** Four arms. A covered tablet draws a 5px lip and no glyph. It pushes no hit entry, so a
  covered bar has exactly one. The capsule's entry carries the release group. The bias card prints
  the release. Controls: a partly covered tablet is untouched in all four respects, and a tablet with
  the bias gear off is untouched.
- **B2 green.** The draw change, the push change, the `under` field, and the card rows.
- **B3.** Delete `coveredHitX` and retarget the arms it owns, plus F-G1's same-bar arms, so each
  states the reason that is now true. This is its own commit: it is a deliberate retirement of a
  shipped fix and should be readable as one.
- **B4 mutants.** The lip left at 2; the cover test widened to any overlap; the glyph still drawn;
  the covered tablet still pushing an entry; `under` never populated; the card branch dropped. At
  least one mutant must be killed by exactly one arm, or that arm is not load-bearing.

**C. The record.**

Most of this is already done, in the same turn this plan was written. What is left runs with the
code:

- ✅ **D482** in `docs/work-inventory.md` carries all three calls, the measurements, the four
  rejected shapes, and the supersession. ✅ `tasks/operator-rulings.md` carries the delegation with
  this file as its destination. ✅ §10.4 and §10.5 of the bias-surface plan, and
  `tasks/news-mark-plan.md` §A.1, point here.
- ⬜ **In the B3 commit, D481's row gains a superseded-by pointer to D482.** It is true today and
  stops being true the moment a covered tablet pushes nothing, so a reader of that row alone would
  get a mechanism that had been retired. This is the one record change that cannot be made in
  advance.
- ⬜ Any tape learning to `docs/market-dynamics-ledger.md`; none is expected, since nothing here
  reads the market.

---

## 5. Verification

- `npx vitest run src/features/chart/` and `npx tsc -b`, both from `frontend/`, output shown.
  ⛔ **Never a bare `npm run build`**: `frontend/dist` is bind-mounted into the running caddy
  container on the public TLS edge and is read per request, so only `scripts/deploy.ps1` may write
  one.
- Mutation report per target, kills named, each mutant applied and reverted singly, and the restore
  confirmed by hash rather than by eye.
- `python scripts/vale_changed.py` on this file and any other prose touched.
- **Then a phase review**, `opus-phase-reviewer` at xhigh, because this supersedes two fixes that a
  two-model council signed off. That needs an effort change and is therefore an operator pause, on
  the §8.1 shape the bias-surface plan used.

---

## 6. Out of scope

- Any deploy. The news-mark plan's deploy is already operator-gated and this work joins that queue
  rather than jumping it.
- Anything under `config/`, `skills/`, or `.env.prod`. No Python, no migration, no schema.
- The band's glyph vocabulary. Nothing here adds a mark; the lip is the existing tablet, cropped by
  the capsule that covers it.
- The news feed itself, which is Part B of the news-mark plan and complete.

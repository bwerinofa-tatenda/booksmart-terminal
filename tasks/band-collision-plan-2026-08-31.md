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
STATUS:       PHASE CLOSED AND PUSHED. All five findings closed, the
              fixes review returned APPROVE WITH MINORS and its one
              minor is closed too, the close-out record landed in D482
              at 7b36ab5f, and the lip is ruled. Nothing is waiting on
              the operator and nothing is left to do in this plan.
LAST UPDATED: 2026-08-31, tenth write, after the close-out and the lip
              ruling, correcting a ninth-write STATUS that still read
              "pending the close-out record" after that record shipped.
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
FIXES:        F1 CLOSED. Red 58c251ef (four arms), green d28f6f55.
              samePublished now compares the covered release through the
              sameMark already there, widened by `undefined`; hitUnder
              narrows to the bias member rather than widening HoverHit.
              Mutation 3 of 3 killed, ONE by exactly one arm (comparing
              `under` by reference dies on the control alone). The control
              earned itself twice: it also caught a defect in my own
              fixture, which rebuilt the emission object per frame and so
              republished on `mark`, making the other three arms pass for
              a reason unrelated to the defect.
              F2 CLOSED at 94aec92f, test only, the code was right. The
              mutant survived 243 tests before the arm and dies alone
              after it.
              F4 CLOSED. Red 64a96e25 (five arms, two of them existing
              lines retargeted), green 969f22fc. A covered release prints
              its surprise beside its name, through the same parseRelease
              the news card uses, as two spans so the tone sits on the
              reading and not on the name. Mutation 3 of 3 killed, TWO by
              exactly one arm each.
              F5 CLOSED. Red 381b6c36 (two arms plus a control that is
              green on both sides), green fa05bd61. The covered tablet's
              fill and outline are clipped to the lip in one save, so it
              ends where the capsule begins instead of running its full
              height behind a 25% ground. Mutation 4 of 4 killed; the
              restore-before-the-stroke mutant dies on the outline arm
              ALONE, which is why the fill and the stroke are two arms.
              The spy gained strokeClips beside fillClips, since it
              recorded the clip a FILL was subject to and not a stroke's.
              F3 CLOSED as a record, no code. D482's reasoning cell now
              states the markerInfo dependency, and its what-would-make-me
              -wrong cell carries the toggle-usage trigger.
REVIEW:       FIXES LEG, Fable at xhigh, report deb9338b, verdict APPROVE
              WITH MINORS. 10 raw findings culled to 1, no blocker, no
              major. It had NO SHELL AT ALL, so every claim is analytic;
              it reported that rather than asserting past it, which is
              why its one finding cost one command.
              R-1 ACCEPTED and CLOSED at ff3e62a7, test only. Deleting
              `if (hidden) x.restore()` SURVIVED all 397 arms; the new arm
              kills it alone. Its consequence was checked here and holds:
              ChartEngine.ts:1427 wraps the overlay loop in nothing, so a
              leaked clip crops the capsule, the flash ring and the rest
              of the frame to 13 by 6 px.
              ⚠️ SECOND TIME IN THIS PHASE a mutant outlived arms that each
              looked sufficient, F2 being the first, and both for the same
              reason: the arms read ONE INDEX of a recorded sequence, so
              they measured the value under test and never the state the
              pass left behind. Assert the balance, not only the entry.
              ⚠️ STRUCTURAL, RAISED NOT SCHEDULED: two review legs in a row
              ran on this host with Bash returning empty output, and the
              second had no shell at all because PowerShell is not in
              opus-phase-reviewer's tool list. That is a gap in the agent
              definition rather than a flake.
NEXT:         NO AGENT IS RUNNING. The fixes review LANDED and is TRACKED
              at docs/band-collision-fixes-review-2026-08-31.md, committed
              at deb9338b, adjudicated in its own tail. It read f8989679,
              so resolve any citation in it with `git show f8989679:<path>`
              and not against the working copy.
              Remaining: NOTHING. The close-out record landed in D482 at
              7b36ab5f and everything through 909a9ffd is pushed.
              GATES GREEN at f8989679 and NOT to be re-run: frontend suite
              2444 passed across 188 files, npx tsc -b clean, vale_changed
              0 on changed lines. The chart suite was re-run after R-1's
              arm at 971 passed across 45 files, tsc clean.
              ⚠️ THE TWO VERIFICATIONS ARE DONE AND MUST NOT BE REPEATED.
              The reviewer ran with a DEAD Bash and every one of its claims
              is analytic, so both majors were re-checked here:
                F2  MECHANICALLY CONFIRMED. The mutant it names, out.set
                    (ci, g) -> out.set(ni, g) at pins.ts:610, was applied
                    and SURVIVED 243 tests across draw.test.ts and
                    markerCardContent.test.ts. Reverted; git diff --numstat
                    on frontend/src is clean.
                F1  CONFIRMED BY READING, and the seam is located.
                    samePublished (ChartEngine.ts:801-806) compares x, y,
                    kind and mark and NOT under, while the draw re-resolves
                    a shown card at :1509-1512. The red test goes in the
                    'marker info hover sink' describe at
                    ChartEngine.test.ts:2506, whose hoverEngine harness
                    already has push() to change the pushed hits between
                    frames; :2628 and :2661 are the arms to copy.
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
OPEN:         Nothing blocking. The lip height is RULED, 2026-08-31:
              "for the open and unchanged ill go with your recommendation".
              NEWS_LIP stays at 5 and is settled on the live look item 5
              is already waiting for; if it reads thin there, go to 6 and
              not 7. Per D298 that call stays MINE. It is not a code
              change and no arm moves, because the number a trader
              notices at 1x is not measurable from here; the state to
              watch is `noprint` at 0.35 alpha, where it fades first.
              Registered in tasks/operator-rulings.md; substance in D482.
              ⚠️ F3 and F4 came back on 2026-08-31 with the operator going
              with the recommendations in §7, and BOTH ARE NOW APPLIED.
              Per D298 both calls stay MINE: F3 leaves the covered tablet
              as it is and records the markerInfo dependency in D482, F4
              appends the surprise span alone. Ratifying is not authoring.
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

---

## 7. The phase review, and what it changes

The review is `docs/band-collision-phase-review-2026-08-31.md`, tracked at `490a3360`. Verdict
**fix-first**, and it is right that this is not an escalation: frontend draw and hover only, no
irreversible operation, no emission path, one phase rather than a whole-plan close.

⚠️ **Read every finding in it as ANALYTIC.** `Bash` was dead for the whole leg, so no suite, no
`tsc -b`, no applied mutant and no `git show` ran there. That is exactly the case where this repo's
own rule puts a mechanical gate above a reviewer's reasoning, so both majors were re-checked here
before either was accepted.

### What the review got right, and what it cost to check

| # | Finding | Verified how | Taken |
|---|---|---|---|
| F1 | `samePublished` omits `under`, so a cover that appears under a held card never republishes | reading, plus the seam located | yes |
| F2 | the cross-bar `under` keying is pinned by no arm | **mutant applied, survived 243 tests** | yes |
| F3 | with `markerInfo` off the lip has no route to its meaning | reading | **operator** |
| F4 | a covered release loses its surprise span, and cover is set by zoom | reading | **operator** |
| F5 | a covered tablet still paints its full body under the capsule | reading | yes |

The four refutations are the half worth keeping, because each one attacks a claim this plan
actually leans on. R1 could not break the one-to-one cover property, which is what makes `under` a
single field rather than a list. R2 measured the lip reachable at every visible pixel: worst corner
`hypot(5.5, 11.5) = 12.748` against the capsule's `hitRadius` of `14.1018`. R3 confirmed the engine
does re-resolve, which is what moves F1 one layer up into the publish equality. R4 swept all ten
news arms and found only the two respacings this plan already names.

### F2 is the one that had to be run

The mutant is `out.set(ci, g)` to `out.set(ni, g)` at `pins.ts:610`, keying cover by the tablet's
bar instead of the capsule's. Applied on this tree it **survived 243 tests** across `draw.test.ts`
and `markerCardContent.test.ts`, then was reverted to a clean `git diff --numstat`.

That settles it as a real gap rather than a reasoned one. The surviving behaviour is a user-visible
defect at the slot this plan itself calls the common case: a capsule covering the tablet on the
next bar hides the release **and** drops it from the card, which is the pre-D482 state with 3px
more lip. The reason no arm caught it is that `under` is asserted in exactly one place, and there
the bias pin and both releases sit on the same bar, so `ci === ni` and the mutant is a no-op.

🔑 **The lesson for the mutation set, and it generalises past this fix: a mutant that is a no-op on
every arm's DATA is not killed by any of them, however many arms there are.** Eleven of eleven were
killed in step B and this line was still unpinned, because the set mutated the geometry and the
guard and never the key. When a value is used as a map key, vary the key.

### The fixes, in order

Each is red then green, path-scoped, with STATUS updated in the same turn.

- **F1 red.** In the `marker info hover sink` describe (`ChartEngine.test.ts:2506`), copy the idiom
  of `:2628` and `:2661`. Hold the pointer on a bias capsule, frame, then `push()` the same hit with
  `under` added and frame again. Assert the sink saw the release. Three arms, because the fix has
  three ways to be written wrong: cover appearing, cover vanishing, and cover CHANGING to a
  different release of the same length.
- **F1 green.** One clause in `samePublished` (`ChartEngine.ts:801-806`). `under` lives only on the
  bias member, so read it through a narrowing helper rather than widening `HoverHit`, and compare it
  with the `sameMark` already there so a rebuilt array of the same members stays equal.
- **F2 arm.** Test only, the code is correct. One arm in the hit-index cover block asserting
  `under` on a CROSS-BAR cover. It is proved by re-applying the mutant above and confirming it now
  dies, which is the measurement that made the finding.
- **F5 red and green.** Clip the covered tablet's body to the lip. The silhouette must not change,
  so clip rather than shorten the path: a shorter path would round the bottom corners and put a
  curve where the capsule's edge should cut a straight line. Check whether the spy records `clip`
  before writing the arm; extending the spy is part of the fix if it does not.

### F3 and F4: finished but unapplied

Both are routed because their product is what a trader reads, not a coding call. Root cause, the
exact change and the test are all here so the decision is one word.

**F3.** `markerInfo` is a per-product toggle (`store/chartSettings.ts:23`, default on). With it off
the engine passes no `pushHit` at all, so there is no hit index and no card, and a covered tablet is
then an 11x5 blank stub with no route to its meaning anywhere in the UI. The review checked for a
second surface and there is none. So this plan's §2.2 argument, that yielding's worst case is
today's behaviour, is true only while the card exists.

Three options, and all three are visual trades:

1. **Leave it, and record the dependency in D482.** The stub still says something is here, and it
   makes no false claim about a price.
2. **Keep the glyph when `pushHit` is absent.** With no hit index there is no picker ambiguity to
   resolve, so suppression buys nothing there. But the glyph's centre sits at band offset 3.5,
   inside the capsule, so this puts the overdraw back exactly where D482 removed it.
3. **Do not cover at all when `markerInfo` is off.** Restores the full overdraw.

**My recommendation is 1**, and per D298 it stays mine if it is taken. A blank stub is a weaker
failure than a glyph that reads as belonging to the capsule under it, the toggle defaults on, and
option 2 pays for discoverability with the collision the phase exists to remove.

**F4.** The capsule's card prints `${cardTs(o.ts)} ${o.name}` for a covered release and nothing
else, while the news card for the same row carries currency and impact, `Actual · Fc · Prev`, the
computed surprise and the print state. That is this plan's §2.4 item 3, so it is not drift. What
the review adds is that cover is decided by pixel distance and therefore by zoom, so one wheel
notch changes which version of the same release the trader gets, with no cue anything was dropped.

**My recommendation is to append the surprise span only** (`beat fc by 0.1pp`), not the whole
`Actual · Fc · Prev` block: the surprise is the one number that decides whether the print mattered,
and it is one short line, where the full block would make the release section longer than the
capsule's own reading. `parseRelease` is already exported from that module, so it is a small change
in `markerCardContent.ts` plus one arm in its test.

### Not taken

The review's second open question, that a covered lip crosses the axis line by 4px against 2px for
an uncovered one, is noted and left. Its own judgement is that 4px hard against the axis reads as
attached to it rather than as sitting at a price, and I agree: the failure lifting was rejected for
is a mark floating in the price field, which this is not.

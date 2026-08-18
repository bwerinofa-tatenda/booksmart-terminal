# VP/DP Phase B progress log (V7 to V9)

The spec is `docs/vp-dp-sprint-plan.md` section 6, Phase B, and it is not restated here. This file is
the progress log that `AGENTS.md` requires for multi-step work. Phase A's log is
`tasks/vp-dp-phase-a.md`; the gutter redesign this phase was blocked on is `tasks/chart-gutter-redesign.md`.

**Why this is the work in front of us.** `docs/implementation-order-2026-08-15.md` tier 3 rules the
build order inside itself and it is not ours to change: VP/DP Phase A, then the whole gutter redesign,
then VP/DP Phase B. Phase A closed at `95e131d`, the gutter redesign closed at its G14 gate and its
two ruling batches closed at `cd08b7b` and `102ee55`, so Phase B is next by that order. The operator
ruled on 2026-08-17 to start it now.

**Read the Phase B inbound-debt note first** (`docs/vp-dp-sprint-plan.md:548-560`). It was written by
the gutter session and it says which parts of V7 already arrived, which matters because the item as
specified is partly banked and its specified red test is already satisfied.

---

STATUS: V7, V8 and V9 all DONE and REVIEWED. V7/V8 PASS with six minors, all applied; V9
        NEEDS-FIXES with three majors, all three fixed. Phase B's implementation is complete
        and nothing is running outside the tree.

        All FOUR operator items are now ANSWERED, on 2026-08-17, and the answers are ruled
        rather than implemented: the instruction was to pause before implementation and the
        tree is untouched. The operator added THREE more from screenshots in the same
        message. Seven rulings, registered with their destinations at
        `tasks/operator-rulings.md` under 2026-08-17.

        The answers redraw the band rather than finishing it, so they are NOT Phase B work.
        Phase B is complete against its own spec; the recommendation in NEXT is to close it
        and open the redraw as its own item, with the bin granularity ahead of it.

        OPEN item A is CLOSED, 2026-08-18, by ruling 8: the greyscale option is removed, so
        C3 is withdrawn, VD4 is replaced and the band has one appearance. Rulings 8 and 9 are
        registered under 2026-08-18. The band's arrangement was confirmed from a picture the
        same day and did not change.

        PHASE B IS CLOSED, 2026-08-18. Items C and D are TAKEN rather than waiting: the
        operator's instruction of the same day was to continue without them at the desk and
        to use my own recommendation where a decision is needed, adding each to the decision
        log. Both recommendations were already written here and both are taken as written.
        D265 puts the `SESSION` fallback on the lookback control; D266 rules out per-row
        delta numbers and moves the quantity onto the crosshair. Nothing is open and nothing
        blocks the redraw.

        THE WHOLE FILE IS CLOSED, later on 2026-08-18. OPEN item B, the last one this block
        left standing, shipped as `tasks/vp-bin-granularity.md` and is deployed and verified
        live; the band redraw it gated is built and reviewed at `tasks/vp-band-redraw.md`.
        Nothing here is a work list any more. This file is the record of phase B and of the
        four decisions taken out of it, and the live successor is `vp-band-redraw.md`.

LAST UPDATED: 2026-08-18, at the close of OPEN item B.

DONE (committed, newest first, each line with its sha):

- `1f105e2` V9 reworked against its review, `docs/vp-dp-phase-b-v9-review.md`, verdict
  NEEDS-FIXES, three majors and three minors, 21 raw findings culled to 6. All three majors
  were things the four committed cases could not see. Z-order: the tags sat inside the band
  pass, which VD12 puts BEFORE the level lines, so each name was struck through by the line
  it names; they become their own exported pass, called after. The provenance marker: see
  the DECIDED row below, and it revises the operator ruling's premise. Collision: opaque
  backings at one x erased a name outright, so the chips' forward separation is applied to
  the three tags. Also the colour justification, wrong in three places. Full suite
  1498/1498, `tsc -b --noEmit` clean, `npm run headless:golden` passes, eslint 4
  pre-existing errors only. Six mutations, six kills.
- `b99ca0a` red for the three majors, alone. All seven cases failed on `drawProfileTags` not
  existing, which is the shape V7's red took.
- `b2488a4` the V9 review report, written to disk before it was acted on.
- `b5b5497` V9 green, which is the last item of Phase B. `drawProfileBand` draws the three
  tags `profileBandLayout` was already returning, and `levelsOverlay.ts` stops pushing the
  trio's gutter chips when, and only when, the band is composed. Four mutations, four kills,
  each by the case written for it: the exclusion made unconditional kills the band-off case,
  the condition inverted kills both chip cases, POC drawn in `C.mid` kills the colour case,
  and the backing removed kills its own. Full suite 1494/1494, `tsc -b --noEmit` clean,
  `npm run headless:golden` passes, eslint 4 pre-existing errors only.
- `d6f10e7` V9 red, second half, alone. The first pair pinned which names appear and which
  chips survive, which is two of the three things the study rules; a name drawn in one flat
  ink over no backing would have passed all of it. Both new cases failed with nothing drawn.
- `a25e1d5` V9 red, first half, alone. Case 1 failed for the stated reason, all four levels
  chipping where only PDL should.
- V7/V8 review landed and all six minors applied. `docs/vp-dp-phase-b-v7-v8-review.md`,
  verdict PASS, no blocker and no major, 22 raw findings culled to 6 minors. What changed:
  the V8 control is now DIFFERENTIAL and the narrow-arm case has a premise run, because
  both passed with every level line culled; `keyLevels.test.ts` pins the `va`-never-carries-
  `heat` invariant that the untestable heat branch rests on; the surviving-mutant row below
  is corrected; V8's departure from its specified `x1` is recorded in the plan and below;
  three em dashes removed from lines this phase added. Full suite 1490/1490, `tsc -b
  --noEmit` clean, `npm run headless:golden` passes, eslint 4 pre-existing errors only.
- `6db91d2` V8 green. `levelsOverlay.ts` gives the trio `x1 = bands().profileX1` and every
  other line keeps `W - gut`. Full suite 1489/1489, `tsc -b --noEmit` clean,
  `npm run headless:golden` passes.
- `8c423a4` V8 red, alone. Three cases: the wide arm crosses, the same five levels with `va`
  dropped cross nothing, and the narrow arm extends nothing at all.
- `9e5fc7e` V7 green. `bands.ts` exports `PROFILE_W` and `profileBand.ts` consumes it, so the
  ruled 105 is written down once; the reduced alpha becomes `b.profileInline ? 0.6 : 1`, read
  once per draw before the bar loop that shadows `b`. Full suite 1486/1486, `tsc --noEmit`
  clean, `npm run headless:golden` passes.
- `1e22c38` V7 red, alone, plus this log. Both failures for the stated reasons: `PROFILE_W`
  undefined, and the wide arm drawing at 0.6.

NEXT: NOTHING IS RUNNING. The V9 review returned, its report is on disk and tracked at
      `docs/vp-dp-phase-b-v9-review.md`, and its three majors and three minors are all
      applied at `1f105e2`. Its findings cite lines against `b5b5497`, so resolve one with
      `git show b5b5497:<path>` and not against the working copy, which has moved past it.

      THIS FILE IS CLOSED AND HOLDS NO NEXT ACTION. All four OPEN items are closed and all
      three parts of the recommended split below have run: phase B closed, the bin
      granularity shipped and DEPLOYED as `tasks/vp-bin-granularity.md` (D267, D268, D272),
      and the band redraw built and reviewed as `tasks/vp-band-redraw.md`. The live work is
      in that last file; read its STATUS, not this one. Its own next action is the crosshair
      volume and delta readout, which is D266, item D below.

      One correction to item 2 of the split, kept because the split is the record of a
      recommendation and not only of a plan: its "second, larger finding" is WITHDRAWN. The
      row ladder it says was never built is implemented in full, and it is a different
      ladder anyway. The strike is at the end of OPEN item B.

      RECOMMENDED SPLIT OF THE WORK, which is the answer to the operator's question 5,
      "what do you recommend". Three items, in this order, and the order is the whole of
      the recommendation:

      1. CLOSE PHASE B NOW, as complete. V7, V8 and V9 are built, reviewed and green
         against the spec they were written against, and none of the seven rulings faults
         any of them. Holding the phase open until the band is redrawn would relabel
         finished, reviewed work as unfinished.
      2. BIN GRANULARITY FIRST, as its own item. OPEN item B. It is backend work with no
         overlap with the redraw, and it has to run first for a reason that is not
         sequencing convenience: judging a new bar composition on eight fat bars is judging
         the wrong picture. It also lands a second, larger finding, that the row ladder the
         gutter plan ruled in its section 6 was never built, and finer bins without it push
         rows under the legibility floor the ladder exists to hold.
      3. THE BAND REDRAW as one new item after it, carrying rulings 1, 2, 3, 4, 6 and 7
         together. They are one picture and splitting them ships intermediate states nobody
         asked to see. This is NOT Phase B and it is not a fix to Phase B: it reopens the
         band composition, which is V6 and closed at `95e131d` in Phase A.
         `docs/implementation-order-2026-08-15.md` tier 3 owns where it sits.

      After item A is settled and Phase B closes, the next item comes from that same tier 3
      ordering.

      DECISION AID ON DISK, 2026-08-17. The operator asked to see the options rather than read
      them, so the four calls are rendered on canvas at 1:1 in the app's own tokens, from the
      study's source rather than from the screenshot. Source
      `<scratchpad>/vp-band-open-calls.html`, published at
      `https://claude.ai/code/artifact/8d82c25f-ef1a-4a78-8ede-2151d7154471`. The scratchpad is
      session-local and dies with the session; the page does not, and the page is the
      deliverable. It has no dependency on the tree, so it does not go stale when the code moves.

      WARNING ON THAT PAGE, 2026-08-18. Its section 02 letters its three panels A, B and C,
      and this file numbers OPEN item A's three ways out 1, 2 and 3. They are different
      lists, and panel A is the buy-against-sell split that F12c forbids. An answer given as
      a bare letter is ambiguous between them; the operator's "section 2: option A" needed
      three other facts to disambiguate. Carry the option's words, not its letter.

      One thing the review could NOT verify and it is worth repeating rather than trusting:
      its `Bash` tool returned exit 0 with no output for the whole session, so it ran no
      test, no typecheck, no lint and no mutation, and every mutation result in its report is
      reasoned from source rather than measured. The six mutations recorded above were run
      here against the reworked tree, and the report's own survival table is the part most
      worth re-measuring if anyone builds on it.

      Command: `npx vitest run src/features/chart/`

DECIDED:

- **V7's specified red test is obsolete and is NOT what gets written.** The plan asks for a
  geometry contract test asserting the band width plus the axis width does not exceed `GUT`,
  failing because `GUT = 136` and `105 + 74 = 179`. `GUT` no longer exists: the gutter redesign's
  G4 deleted it and every horizontal position now comes from `bands()`, whose wide arm reserves
  the 105 outright. So that assertion cannot fail and pinning it would pin G4's work, not V7's.
  The plan's own inbound-debt note says to re-read V7 against the tree for exactly this reason.
- **The rect handover is already banked, so V7 is down to two things.** F1 of the gutter review
  made `drawProfileBand` read its right edge from `bands()` (`profileBand.ts:217`), and
  `ChartEngine.test.ts:1754` pins that it draws into the reserved column rather than over the
  candles. What is left is the alpha parameter and the duplicated width constant.
- **`bands.ts` owns the 105 and `profileBand.ts` imports it, not the other way round.** The
  gutter plan owns where the slot sits and this sprint owns what is drawn inside it, so the
  geometry module is the authority on the width; `bands()` also computes `chrome` from it, which
  makes it load-bearing there and merely descriptive in the draw module. The direction is forced
  as well as chosen: `profileBand.ts` imports `./types` for `DrawContext`, `types.ts` imports
  `Bands` from `./bands`, so a `bands.ts` to `profileBand.ts` import would close a cycle.
- **`bands.test.ts`'s equality assertion becomes a literal rather than being deleted.** It
  currently reads `profileX1 - profileX0 === BAND_W`, which is vacuous once the two are one
  constant. It becomes `=== 105`, which pins the ruled number against plan section 3.1 instead
  of against itself. Same reasoning as `restingBand.test.ts` asserting its inset as a literal.

- **V8's heat branch takes the same end-x and is unreachable for the trio today.** Measured
  rather than assumed: `composeKeyLevels` sets `va` at `keyLevels.ts:111`, on the drafts the
  value-area block pushes, and `heat` at `:188`, on the draft the liquidity-zone loop just
  pushed; `pushValid` (`:292-307`) never dedups, so those are always different drafts, and
  `:220` maps drafts one-to-one onto lines. No line carries both, so no test can reach that
  line and a mutation on it survives. It is written for consistency with the other branch, not
  for a case that occurs.
- **One V7 mutant survives and no assertion on output can kill it, and it is the CONSISTENT PAIR,
  not either half.** Corrected 2026-08-17 by the V7/V8 review, which could not reproduce what this
  row first claimed. The band is right-anchored and never strokes its own edge, so `x + w` is the
  only thing `profileBandLayout` reads off it (`profileBand.ts:124`). Re-measured on the engine
  suite at 143:

  | mutation at `profileBand.ts:221` | result |
  | --- | --- |
  | `x: right - 100`, `w: PROFILE_W` | 10 killed |
  | `x: right - PROFILE_W`, `w: 100` | 10 killed |
  | `x: right - 100`, `w: 100` | **survives 143/143** |

  So `ProfileBandInput.w` is load-bearing and this row's first wording, "the redundant width
  argument", was wrong: what is over-determined is the PAIR `(x, w)` expressing one edge, not the
  field. Moving either term alone moves the right edge and dies. The invariant that does matter,
  that the reserved column and the drawn content are the same width, is
  `VOL_W + DELTA_W === PROFILE_W` in `bands.test.ts`, and that one dies along with six others when
  the constant moves. The call stands: `ProfileBandInput` is left alone, since narrowing a Phase A
  interface is not what V7 was asked for.

- **V8's end-x is read off `bands().profileX1`, NOT off the spec's `W - gut + bandWidth`.** The
  specified form is a defect rather than a ruling: `W - gut` is `plotW` on the narrow arm, so
  `plotW + 105` paints across the price axis and the resting column at every pane below
  `PROFILE_MIN_W`. Recorded here and struck in the plan at its own line after the review found the
  departure carried no record anywhere, unlike V7's. The narrow-arm case is the only test that
  catches the literal form.

- **V9 drops the trio's annotations rather than relocating them. Operator ruling 2026-08-17,
  register entry in `tasks/operator-rulings.md`.** A trio level can carry ` +RESTING` from the COB
  merge (`keyLevels.ts:207`) and ` · NAKED` from the naked pass (`:215`), and the band tag is the
  bare literal `'POC'` with about 60 px to the band's right edge, which holds the name and nothing
  else. Three ways out were offered; the operator ruled that these two annotations are not ones
  they read on a VP/DP level, so the chip goes entirely and the annotations go with it. `· NAKED`
  has no other visual and is genuinely lost on the trio; `+RESTING` is not, because G6's resting
  band already draws that block at the same y in its own column. The rejected middle option, a
  chip carrying the annotation without the name, would also have left a nameless `NAKED` chip
  whenever the band composed but drew no bins (`profileBand.ts:243`).

- **The ruling above was taken against an INCOMPLETE list of annotations, found by the V9
  review.** A third exists and it is not a level attribute: `composeKeyLevels:103` appends
  ` · APPROX`, ` · PARTIAL` or ` · SESSION` to these three descriptors and to nothing else on
  the pane, and `SESSION` means the requested lookback held no bars and the session profile was
  substituted (`useOverlayData.ts:138-141` marks it precisely so that fallback is not passed off
  as the window the trader asked for). The chip was its only surface. Interim, and it is a
  coding decision taken so that nothing is lost while the design question is open: a profile
  carrying a marker keeps the old gutter behaviour and draws no tags. The marker rides on
  `VpBandSpec.mark`, since it describes the profile rather than the three prices.

- **The tag colour mapping is VD13's, not the study's, and it is NOT the pair the lines stroke
  in.** Corrected 2026-08-17 by the V9 review, which found the same wrong justification in three
  places. The study gives the names `--plot-ink`; §6.1 of the plan departs from it. The trio's
  lines take `C.bull`/`C.bear` by `cls` (`levelsOverlay.ts:83`); 0.95 against 0.55 is their
  ALPHA pair and a different axis entirely. The colour choice itself stands.

- **V9 removes nothing from the stored data, and the operator asked, so it is measured rather than
  asserted.** The ` · NAKED` and ` +RESTING` suffixes are string concatenation done in the browser
  onto a display label; nothing composed in `keyLevels.ts` travels back. What the mech directive and
  the AI models read is a separate backend path and it is untouched: `ai/prompt_builder.py:1779-1786`
  writes `volume_profile["naked_prior_pocs"]` into the prompt, and `signals/construction.py:74` and
  `:1049-1052` turn each naked prior POC into a magnet through `_POC_SOURCES`. Persisted too:
  `booksmart_data.level_reactions` has no `naked` column and needs none, because the monitor stamps
  `evidence["path"] = "naked"` into the row's `evidence_json` JSONB (`signals/level_reactions.py:74`
  writes, `websocket/history_api.py:413` reads it back through `websocket/serializers.py:669-677`,
  which the live serializer and the history normalizer share so both derive it identically); the
  resting side is columns rather than JSON, `block_size` and `block_age_s`. Worth carrying: the
  backend's "naked" is `naked_prior_pocs`, a volume-profile concept, while the chart's `· NAKED` is
  a naked `LEVEL_REACTION` within one tick. Two mechanisms sharing a word.

- **Two of the study's `.ptag` values are deliberately NOT carried into V9, and both are
  recorded at the constants in `profileBand.ts` rather than only here.** The `.06em` tracking,
  because `letterSpacing` is not in the 2D context this engine draws through and there is no
  cheap canvas equivalent; and the 3 px `border-radius`, because a rounded corner costs a path
  per tag per frame and is not visible on an 11 px box. Everything else is the study's:
  9 px at the default `FS` (the house chip text is `FS - 0.5`, which is 9), weight 650,
  `padding: 1px 4px`, the y being the line's own y, the pane background as the backing, and
  no border.

RULED 2026-08-17. The four items below were the operator's and are now ANSWERED. They are kept
here with their reasoning intact rather than collapsed into DECIDED lines, because the reasoning
is what the redraw is built from and it is the only place the six divergences are measured.
Register with destinations: `tasks/operator-rulings.md`. Nothing here is implemented.

**Where the spec is.** The operator's screenshot of 2026-08-17 is `docs/gutter-contention.html`,
option E/F, drawn by `profileBand()` at `:1105-1173` with its CSS at `:353-382`. That is the layout
study `docs/vp-dp-sprint-plan.md` says the band's proportions were carried from, so this is not a new
design; it is the design of record, and the implementation diverged from it. **Six divergences,
measured against the study's source:**

| what | shipped | study, `:` cited |
| --- | --- | --- |
| bar composition | two sub-bands, delta 40 around a zero rule plus volume 65 | one bar, right-anchored, split internally (`:1129-1139`) |
| longest bar | `0.9 * 65 = 58.5 px` | `0.9 * 105 = 94.5 px` (`:1129`) |
| tag x | `right - VOL_W + 5`, so 45 px in from the band's left edge | `left + 5` (`.ptag { left: 5px }`, `:368`) |
| tag colour | POC `C.acc`, VAH and VAL `C.mid` | each name in its own line's colour, at FULL strength (`:1160`, `:1167`) |
| trio line colour | `C.bull` or `C.bear` by `cls` (`levelsOverlay.ts:83`) | `--plot-ink` for VAH and VAL, `--heat-mid` for POC (`:1151-1153`) |
| band ground | none, the band sits on the plot | `--plot-2`, one step up (`.profile.gutter`, `:359`) |

The `0.34` outside the value area, the `0.74` and `0.88` row fills and the `1.0` inside are the study
already and do not move. ⚠️ **CORRECTED 2026-08-18 by D274, and that sentence is wrong twice**, which
is worth keeping visible because a plan sentence that reads the study loosely is what a faithful
implementation then encodes. **The `0.74` is the study's GUTTER value, not a band-wide one**:
`.pbar` is 66 % (`:357`) and `.profile.gutter .pbar` overrides to 74 % (`:360`), and the study gives
its overlay variant the classes `rows profile` and never `gutter`, so the in-plot arm's number is
0.66. The implementation followed this sentence exactly and applied 0.74 on both arms; D274 splits
it. **And the `1.0` inside is not the study either**: the study composites the parent's opacity with
a child at `.85` on the reserved arm and `.5` on the overlay (`:1134`), so its in-value-area bar is
0.85. That half was already carried correctly, as a RATIO rather than as an absolute
(`profileBand.ts:61-67`), so only this sentence was loose. **The `0.88` and the `0.34` are right as
written**; `.profile .row.pocrow .pbar` is four classes against the gutter rule's three, so the POC
row wins on both arms and stays one number. The palette does not move either: the study's tokens map onto this app's at close
to an identity (`--bid` `#35B37B` to `--bull` `#35A26C`, `--ask` `#E4675E` to `--bear` `#E5484D`,
`--heat-mid` `#F0A63F` to `--accent` `#B9892F`, `--plot-ink` `#C9D2E0` to `--ink` `#E8EAED`), so
VD13's "no new tokens" survives the move.

1. **What the split MEANS. RULED: it is an OVERLAY of two profiles, not a split of one.** The
   operator read the picture as *green is the delta profile (abs), red is the volume profile*, and
   confirmed it against the alternative with *"what I described"*. So the bar's full length is the
   unsigned volume total and the delta profile is drawn coincident inside it at `|delta|`, leaving a
   coloured tip against the axis and the volume remainder continuing left. Two profiles in one bar,
   in 105 px, with no delta sub-band and no zero rule.

   **This was never a genuine fork and the table row above needs reading with that in mind.** The
   study sets the bar's width from volume and splits it into a **buy** child and a **sell** child
   with `flex-direction: row-reverse` (`:1129-1139`). **F12c forbids exactly that**: ruled by the
   operator on 2026-08-13, the volume profile "does not draw buy against sell, either as two bars or
   as one bar split into two colours" (`heatmap-architecture-decisions.md:1758-1761`), and
   `docs/vp-dp-sprint-plan.md:25` already carries it as binding. The study predates that ruling by
   four days. So the study is the design of record for the band's geometry, tags, opacities and
   ground, and its bar semantics were retired before this question was put. The operator's answer
   agrees with a ruling that was already in the register. **The lesson, since it cost a turn:** the
   question was derived from the picture, and a screenshot carries no record of what has been ruled
   against it. Check the decision register for the surface before offering a fork on it.

   **What the overlay keeps of F12c.** The volume profile is still one unsigned total per bin, since
   it is the bar's whole length, and the buy-against-sell question is still answered once, by the
   delta. What it costs is VD4, which is OPEN item A.
2. **The colourway. RULED: the chart's own up and down, with a greyscale option.** The delta segment
   takes `--bull` for positive and `--bear` for negative, matching the candles, over a greyscale
   volume remainder; the operator's words are *"the color way matches the up/down in the chart, with
   an option to make it greyscale"*, which together with their earlier *"the volume profile is
   greyscale and the delta bars are color coded"* reads as: the volume remainder is grey by default,
   and the option greys the delta as well so the whole band is monochrome. That reading is stated
   here rather than assumed silently, because it is the one the ruling turns on and the alternative
   (the option greys only the volume, which is already grey) makes the option a no-op.

   **`data-updown` is inherited for free and is a separate axis.** The segment reads `C.bull` and
   `C.bear` through `readTokens()`, so the `cb` palette (`tokens.css:129-215`, `--bull-d #3D8FD9`
   against `--bear-d #CC7A1C`) re-tints it with no code, and `bluered` likewise. There is no
   greyscale up/down palette, which is why the greyscale option is the band's own toggle and not a
   palette. It also means colour-vision accessibility never depends on that toggle.
3. **The trio's colour and strength. RULED: *"follow the screenshot"*, so the study is adopted whole.**
   That answers this item as written and it ABSORBS the legibility question the reviewer opened.
   That question was whether VAH and VAL at `0.55` (`levelsOverlay.ts:121`) survive over bars V7
   raised to full alpha, and the study answers it directly: `0.55` and `0.95` are where the shipped
   pair came from, and `:1160` applies the opacity to the LINE only, never to the tag, so the study
   names them at full strength. The shipped code puts the tags in `C.mid`, which is dimmer than spec
   on the half that carries the identification. Adopting the study is therefore the whole fix and no
   new number has to be picked; `0.75` stays in reserve. **The second half is what made this a ruling
   rather than a correction, and it is now accepted:** taking the study's colours means the trio stops
   encoding support against resistance, which VD13 had recorded as a deliberate departure in the other
   direction. VD13's departure is therefore withdrawn. The trio draws in `--plot-ink` for VAH and VAL
   and `--heat-mid` for POC, mapped onto this app as `C.ink` and `C.acc`, and the tags return to
   `left + 5`, which is the tag-x row of the table above.
4. **What surface the provenance marker should get. RULED: none. It is removed outright**, which is
   option 3 of the three that were offered, the one this file recommended against. The operator's
   words: *"I dont want to see APPROX anywhere."* The interim in the tree, where a marked profile
   keeps its gutter chips and draws no tags, goes with it: there is no marked path any more, so the
   inconsistency it created disappears rather than being resolved. `VpBandSpec.mark` stops gating
   anything and the tags always draw.

   **This takes `PARTIAL` and `SESSION` with it, and that is flagged back rather than argued.** All
   three are one mechanism: `composeKeyLevels:103` appends ` · ${vpMarker}` to POC, VAH and VAL and to
   nothing else on the pane, and `useOverlayData.resolveVp` is the only producer. So "no APPROX
   anywhere" is not separable from the other two by any change smaller than splitting the mechanism.
   `APPROX` and `PARTIAL` say the client computed the profile, which the operator plainly does not
   want narrated. **`SESSION` is different in kind:** it fires when the requested lookback held no
   loaded bars and the SESSION profile was substituted, so it says the window on screen is not the
   window that was asked for. Removing it makes a 24H selection that silently fell back look
   identical to a 24H selection that worked. That is OPEN item C, and it is a small question with a
   home already available: the lookback control itself, which is where the request was made.

5. **RULED in the same message, from a screenshot: an option to remove the three name tags from the
   band.** *"I also want an option to remove the markers (POC, VAH, VAL) from the profile section."*
   A gear setting alongside the two greyscale toggles, defaulting to showing them. Note the collision
   this creates with the label-gutter ruling of the same day, recorded in
   `docs/chart-gutter-redesign-plan.md` section 5.4: with the trio's chips gone unconditionally and
   the tags hidden, the three dashed lines are named nowhere. It takes two deliberate settings to
   reach and it is accepted, not guarded.

---

OPEN:

**Four items. ALL FOUR are now CLOSED.** A closed by operator ruling 8; C and D closed on 2026-08-18
by taking the recommendations written below, under the operator's instruction to continue in their
absence and use my own recommendation where a decision is needed. **C is D265 and D is D266** in
`docs/work-inventory.md`. Their reasoning is left below exactly as it was written, because it is what
each call was taken on and neither call changed it.

**B closed 2026-08-18 as its own item and is DEPLOYED**, at `95180b6-dirty`, verified in the running
containers rather than in the repo. It is **D267, D268 and D272**, and the paragraph below stops at
the shape of the fix because the widths, the deploy ordering and the council that reviewed them all
live in `tasks/vp-bin-granularity.md`. Two things from it are worth carrying back here, because both
refute something this section argued. The bin widths are GC 20 to 10 ticks, ES 16 to 4, NQ 60 to 20,
chosen from a target BAR COUNT and not from a target width: measured over 30 days, **ES was the
coarsest product and not NQ**, at 16.8 bars an average session against NQ's 26.9 and GC's 38.4, so
"NQ is by far the coarsest" below is true of the width and false of what the trader sees. And D268's
own claim that the change moves no thresholds and so cannot make the system more active is REFUTED
by D272: `compute_hvns` calls a bin a peak by comparing it against its immediate neighbours, so a
finer grid finds more peaks with no threshold touched, and the published shelf count went 23 to 51
before the detection step was split from the de-clustering radius and brought back to 36.

**A. CLOSED 2026-08-18 by operator ruling 8. The greyscale option is removed.** *"section 2: option
A, but I also just realized that greyscale on delta profile does not make sense, we'll remove it."*
Option A below is taken, so the sign lives in the colour and VD4 is rewritten to say so; the second
clause then removes the thing that would have erased it. `vpDeltaGrey` goes because the operator
removed it, and `vpGrey` goes because ruling 2's colourway already makes grey the only volume
appearance, so its other state is the arrangement that ruling replaced. That second half is a
reading and is flagged as one in the plan's ruled box. **C3 is withdrawn entirely and the band has
one appearance.** Options 2 and 3 are dead rather than held: option 2's anchor-end encoding was
insurance against a state that no longer exists, and option 3 is what the ruling does anyway, by a
shorter route.

The reasoning below is kept as written, because it is what the ruling was taken against.

**A (as it stood). Where the delta's sign lives, now that the overlay has no zero rule.** This is the
one thing rulings 1 and 2 leave unresolved, and they create it together rather than either doing it
alone.

VD4 rules the sign is carried by growth direction about a zero rule, which is what makes C3's
greyscale toggle a pure palette swap. The overlay has no zero rule and `|delta|` is unsigned, so the
tip's LENGTH says nothing about direction and the sign falls entirely on the colour. Turn the ruled
greyscale option on and a `+310` row and a `-310` row draw identically. Section 4.4 of the sprint plan
cannot arbitrate it: its options B, C and D were all rejected against a bar that HAD a zero rule.

Three ways out, and the third is new because only the overlay makes it available:

1. **Accept it. RECOMMENDED.** The sign is the colour, VD4 is rewritten to say so, and whole-band
   greyscale is documented as a mode that trades direction for a monochrome band. The case for it is
   that the operator chose colour as the sign carrier in the same breath as the toggle, so the toggle
   is a deliberate "I read length here, not direction" state and not an accident; and that colour
   vision is covered on a different axis entirely, since `data-updown="cb"` re-tints `--bull` and
   `--bear` at the token level and the segment inherits it with no code. Nothing is lost that the
   reader did not switch off themselves.
2. **Make the anchor end carry the sign.** Positive delta grows from the axis end of the volume bar,
   negative from the far end. Structural, so it survives any palette, costs no width, needs no zero
   rule, and never moves a bar off its own price, which is what killed option D. This is option A of
   section 4.4 adapted to the overlay and it is the honest way to keep VD4. Its cost is a second
   reading grammar in a 105 px band that already carries value-area opacity, the POC row's emphasis
   and three name tags; a small negative delta becomes a stub floating at the far left, away from the
   axis the eye is anchored on.
3. **Drop the greyscale option on the delta only**, so greyscale means the volume remainder and the
   tip always keeps its sign colour. Smallest change, loses nothing, and it matches the operator's
   earlier description word for word. It is not recommended only because it reads as overruling the
   plain sense of *"with an option to make it greyscale"*.

The product is a picture a trader reads, so it is the operator's call. `C3`'s independence
requirement in `docs/vp-dp-sprint-plan.md:191` and VD4 at `:294` both get rewritten under 1 and 3.

**B. How much finer the volume-profile bins go, and the shared grid that stops it being a config
nudge.** The operator ruled at least three times finer on NQ, expects ES to match and asked GC to be
checked. Measured, not assumed:

- The bin width is `bin_size = config.cluster_ticks * config.tick_size`
  (`src/booksmart/indicators/volume_profile/tracker.py:77`), and the tracker is built
  `from_heatmap_config`, so the volume profile has no bin width of its own at all; it borrows the
  liquidity heatmap's clustering grid.
- Per product, from the templates: GC `cluster_ticks` 20 at a 0.10 tick is **$2.00**
  (`config/templates/gc-default.yaml:48`); ES 16 at 0.25 is **4.00 points**
  (`es-draft.yaml:53`); NQ 60 at 0.25 is **15.00 points** (`nq-draft.yaml:53`). NQ is by far the
  coarsest, which is why it is the one that was noticed.
- The frontend does not re-bin. `deriveBinWidth(ev.price_buckets)` reads the step back off the
  backend payload (`useOverlayData.ts:355`) and both the live band and the client-computed lookback
  profile use it (`computeClientVp(windowBars, data.vpBinWidth)`, `:143`). So there is exactly one
  lever and it is the backend's.

**The lever is shared, which is the trap.** `cluster_ticks` also sets the liquidity heatmap's
clustering, the specialist co-location grid pinned by `tests/test_wp10_fix_c_esnq.py:87`, and the
Telegram key-level bucket width (`dm-28-telegram-integration.md:64-66,148`). Lowering it to get finer
bars moves all four.

**One of those four writes back at RUNTIME, which is the part that turns a coupling into a defect.**
`dm-28:148` records that a bucket-width expression sent to the Telegram key-levels thread updates
`bot.key_level_bucket_ticks` **and** propagates the new count into `LiquidityHeatmap` through
`on_key_level_bucket_ticks_update`, wired to `heatmap.set_cluster_ticks` in `main.py`
(`dm-28:64-66`). So while the volume profile borrows that grid, a trader typing a bucket width into
a Telegram thread silently re-bins the chart's volume profile, with nothing on the chart saying why.
That is true today, before any of this work, and decoupling the VP's bin width closes it as a side
effect rather than as a separate fix.

**The shape of the fix is therefore a VP-owned bin width**: `VolumeProfileConfig`
gains its own tick count, `from_heatmap_config` reads `vp_config` first and falls back to
`cluster_ticks` so nothing else moves, and the three templates set it. `config/` is a live bind
mount, so that edit is a deploy and takes the ordering check.

**B IS NOW ITS OWN ITEM, `tasks/vp-bin-granularity.md`**, opened 2026-08-18 with the widths chosen
and the deploy ordering measured. Read that file rather than this paragraph for the live plan.

⛔ **WITHDRAWN 2026-08-18: the "second finding" below is wrong on both of its halves, and it is left
here struck rather than deleted because it was carried as the larger of the two.** It claimed the
row ladder of `docs/chart-gutter-redesign-plan.md` section 6 was never implemented. It is
implemented in full, with its review fix applied: `frontend/src/features/chart/engine/axes.ts:90`
holds `LADDER`, `:99` GD11's float-safe multiple test, `:113` `rowStep` with section 6.6's doubling
fallback, `:161` `priceRows`; `ChartEngine.ts:385` calls it and `:988` draws from it. And it is a
DIFFERENT ladder: section 6 is the price AXIS row step, which decides which prices carry a number in
the gutter and where grid lines draw. The profile band's rows are the backend's bins and have to be,
since a client cannot re-bin a profile finer than the buckets it was sent. So there is no floor to
hold and nothing to reconcile, and the granularity item is one part rather than two. **The lesson:
the evidence was a grep that returned a test fixture, which is a zero from a search rather than a
measurement, and a zero was read as an absence.**

~~And there is a second finding underneath it, larger than the first. The band draws **one row per
backend bin**, at that bin's height in pixels: `row(bin.price, binSize, ...)` at `profileBand.ts:157`,
computed as `px2y(price + binSize/2)` to `px2y(price - binSize/2)` at `:328-334`. Section 6 of
`docs/chart-gutter-redesign-plan.md` rules something different: hold the row at a ~16 px legibility
floor and pick the finest step from the ladder `0.25, 0.5, 1, 2, 5, 10, 25` that still fills the
height, with GD11 filtering it for tick legality. That ladder is not implemented anywhere in
`frontend/src` (`rowStep` appears only in `test/fixtures/mockup-golden.json:1737`). Today the two
are the same thing because rows are bins; three times finer bins make rows three times thinner and
push them under the floor the ladder exists to hold. So the granularity item is two parts, and the
ladder is the part that makes the first one safe at any zoom rather than at one zoom.~~

**C. CLOSED 2026-08-18 as D265: the warning goes on the LOOKBACK CONTROL.** The recommendation below
is taken as written. Where the `SESSION` fallback warning goes, if anywhere. Falls out of ruling 4
above and is stated there. One line to decide: put it on the lookback control, or accept that a silent
fallback looks like a successful selection. Nothing blocks on it.

**D. CLOSED 2026-08-18 as D266: NO per-row numbers, and volume and delta go on the crosshair
readout.** The recommendation below is taken as written, including its fourth reason, so the
crosshair readout is ruled IN as its own item after the redraw rather than the information being
dropped. Ruling 9's placement is unused but kept, with its three constraints, in case the call is
ever reversed. Whether the band prints a per-row delta number at all. Raised by the operator on 2026-08-18:
*"im considering if we need the numbers?"*, clarified as *"the numbers with the +/- signs on the left
of the volume profile"*. Placement is already ruled if they are taken (ruling 9): innermost part of
the bars, at the right, in black.

**They are not on this product today.** Measured, not assumed: `profileBand.ts` draws exactly one
piece of text in the whole module, the POC/VAH/VAL name tag at `:317`, and nothing anywhere in
`frontend/src` prints a per-row delta. So this is an addition, not a relocation.

**RECOMMENDATION: no numbers per row. Put volume and delta on the crosshair readout instead.** Four
reasons, and the first is the one that would bite soonest.

1. **They collide with the granularity ruling that is queued ahead of the redraw.** The band draws
   one row per backend bin at that bin's own height (`profileBand.ts:157`, `:328-334`), and the drawn
   bar is `ROW_FILL` 0.74 of the row (`:52`, `:341`). The gutter plan's row ladder holds the row at a
   16 px floor, which leaves a bar about 10.8 px tall; the house text here is 9 px. So the number
   fits at the floor and nowhere below it. Ruling 5 makes NQ's bins at least three times finer, which
   is a third of today's row height. The numbers would be legible exactly while the bars are still
   wrong, and stop being legible the moment they are right.
2. **The tip already says it, twice.** Under the ruled overlay the tip's length is `|delta|` and its
   colour is the sign. A number restates both, at 9 px, in a 105 px band that also carries the
   value-area opacity, the POC row's emphasis and three name tags.
3. **What a number WOULD add is the one thing it cannot deliver per row.** The bars are normalised to
   the widest bin in view (`perContract = 0.9 * VOL_W / maxVolume`, `:152`), so no length on the band
   is an absolute quantity and the same bar means different volumes on different days. A number is
   the only way to recover that. But it is a value a trader reads once, for one row, not thirty times
   at once.
4. **The surface for it exists and is idle.** The chart has a crosshair with dashed lines and axis
   chips (`ChartEngine.ts:1186`), and a hover index. Volume and delta for the row under the cursor
   belong there: room for both numbers and their labels, no legibility floor to fight, and no cost to
   the band's silhouette, which is what the profile is read for.

**If they are taken anyway**, the placement is right and the reason is worth keeping: the bars are
right-anchored and grow left, so the innermost end of every bar is painted whatever its length, and
black always has a ground there. At the far end a short bar would leave the text on the plot. Three
constraints on top of that:

- **A row-height floor, or the finer bins overlap the text with itself.** Skip the label below about
  12 px of bar.
- **A tip-width floor.** Black on the coloured tip is legible; black on the grey volume remainder is
  weak. When the tip is narrower than the text the number spills onto the grey, so either right-align
  and clip it inside the tip or drop it for that row.
- **It can only be the delta**, since the `+`/`-` sign says so. Volume then has no number, which is
  the right way round: volume is what the silhouette already answers.

TAKEN 2026-08-18 as D266, on the operator's instruction to use my own recommendation while they are
away. The three constraints above are unused and kept, because they are the whole of what a reversal
would need.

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
        and nothing is running outside the tree. It closes on the two OPEN items below, and
        both are the operator's rather than the code's.

LAST UPDATED: 2026-08-17.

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

      The next action is the operator's, not the code's. Both OPEN items below need a human
      to look at a pane, and the second one has an interim in place that is deliberately
      inconsistent: a marked profile keeps its gutter chips and gets no tags, so a 24H
      lookback that fell back to the session profile looks different from a clean one. That
      is correct as a hold and wrong as a resting state.

      After they are settled, Phase B closes and the next item comes from
      `docs/implementation-order-2026-08-15.md` tier 3.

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

OPEN:

- **Legibility of the trio over full-alpha bars. The reviewer's one open question, and it is the
  operator's by the standing rule.** V7 raised the wide-arm bars from `0.6`/`0.204` to `1.0`/`0.34`
  and V8 then runs the trio across them. VAH and VAL stroke at `0.55` (`levelsOverlay.ts:121`) over
  accent bars that are now fully opaque inside the value area, which is exactly where those two
  lines sit. POC gets `0.95` and is fine. This cannot be settled headlessly. RAISED with the
  operator 2026-08-17, unanswered.

- **What surface the provenance marker should get. Opened by the V9 review, and it is the
  operator's because its product is what a trader reads.** The interim in the tree is a hold, not
  an answer: a profile marked `APPROX`, `PARTIAL` or `SESSION` keeps its gutter chips and draws no
  tags, so a 24H lookback that silently fell back to the session profile now LOOKS different from a
  clean one, which is inconsistent as a resting state even though it loses nothing. The three ways
  out, and the cost of each measured rather than guessed:

  1. **A marker on the tag itself.** `POC · APPROX` is 12 characters, about 73 px with the padding,
     against roughly 60 px from `tagX` to the band's right edge, so it overflows into the price
     axis. It also repeats the same word three times for one profile-level fact.
  2. **One marker badge for the whole band**, since the marker describes the profile and not the
     three prices. Needs a position ruled and has no precedent in the study.
  3. **Accept the loss and drop the marker on the band-on path.** Cheapest, and the one the ruling
     of 2026-08-17 would probably have taken had the marker been on the list; but `SESSION` is a
     stale-data warning rather than a level attribute, so this is the one worth reading twice.

  Whichever way it goes, `VpBandSpec.mark` is already carrying the value to the draw pass, so the
  change is small in every direction.

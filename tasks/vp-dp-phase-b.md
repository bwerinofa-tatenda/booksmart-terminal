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

STATUS: V7 and V8 DONE. V9 next, and it needs an operator answer before its code is written.

LAST UPDATED: 2026-08-17.

DONE (committed, newest first, each line with its sha):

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

NEXT, part 1, RUNNING OUTSIDE THE TREE: `opus-phase-reviewer` was dispatched on V7 and V8 in the
      same turn this line was written. Report path `docs/vp-dp-phase-b-v7-v8-review.md`, whose
      `.gitignore` exception is already in place. It is reading `6db91d2`, so every line number
      it cites resolves with `git show 6db91d2:<path>` and NOT against the working copy, which
      V9 will have moved. Scope given: the four commits `1e22c38`, `9e5fc7e`, `8c423a4`,
      `6db91d2`, explicitly excluding V9. Six attack lines, of which three are claims of mine it
      was told to verify independently rather than accept: that a `va` line can never carry
      `heat`, that the `b` shadowing in `drawProfileBand` is harmless, and that the surviving
      width mutant is a fact about the code rather than a hole in the tests.

      Did it leave anything behind: `ls docs/vp-dp-phase-b-v7-v8-review.md`

NEXT, part 2: V9, now RULED and startable, but HOLD until the review above returns. The reviewer
      was told to revert any mutation it makes and to confirm a clean tree, so an uncommitted V9
      edit sitting in `levelsOverlay.ts` or `profileBand.ts` while it does that is a file it
      could take with it. Every step here is committed the moment it is made for the same
      reason: a revert then restores the committed state rather than an older one.

      What V9 is: draw the three tags `profileBandLayout` already returns and
      `drawProfileBand` currently drops on the floor, and stop pushing the trio's gutter chips.
      Spec `docs/vp-dp-sprint-plan.md:578-588`; the exclusion site is the `ov.kl` branch's
      `pushGutter` call in `levelsOverlay.ts`.

      The spec's warning still binds: the exclusion is conditional on `vpBand !== null`. Written
      unconditionally it loses all three names whenever the gear is off, and nothing fails.

      Two red tests, per the spec: the trio is absent from the pushed gutter items and present
      in the band's tag list; and with the band off, all three are still pushed.

      Command: `npx vitest run src/features/chart/engine/`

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
- **One V7 mutant survives and no assertion on output can kill it.** Drawing the band rect at a
  width other than the ruled one changes nothing observable: the band is right-anchored and
  never strokes its own edge, so `x + w` is the only thing `profileBandLayout` reads off it.
  Measured, by mutating `right - PROFILE_W` to `right - 100` and running the engine suite, which
  stayed 140/140. The invariant that does matter, that the reserved column and the drawn content
  are the same width, is `VOL_W + DELTA_W === PROFILE_W` in `bands.test.ts`, and that one dies
  along with six others when the constant moves. The redundant width argument on
  `ProfileBandInput` predates this work; it is left alone rather than removed, since narrowing a
  Phase A interface is not what V7 was asked for.

- **V9 drops the trio's annotations rather than relocating them. Operator ruling 2026-08-17,
  register entry in `tasks/operator-rulings.md`.** A trio level can carry ` +RESTING` from the COB
  merge (`keyLevels.ts:207`) and ` · NAKED` from the naked pass (`:215`), and the band tag is the
  bare literal `'POC'` with about 60 px to the band's right edge, which holds the name and nothing
  else. Three ways out were offered; the operator ruled that these two annotations are not ones
  they read on a VP/DP level, so the chip goes entirely and the annotations go with it. `· NAKED`
  has no other visual and is genuinely lost on the trio; `+RESTING` is not, because G6's resting
  band already draws that block at the same y in its own column. The rejected middle option, a
  chip carrying the annotation without the name, would also have left a nameless `NAKED` chip
  whenever the band composed but drew no bins (`profileBand.ts:232`).

OPEN:

- Nothing. V9's one question is ruled above; the only thing outstanding is the V7/V8 review, which
  is a dispatch and is tracked in NEXT rather than here.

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

STATUS: V7 IN PROGRESS. Nothing committed yet in this phase.

LAST UPDATED: 2026-08-17.

DONE (committed, newest first, each line with its sha):
      nothing yet.

NEXT: V7 red, committed alone. Two failures, and they are the two halves of what V7 actually
      still owes once the banked part is subtracted:

      1. `bands.test.ts` imports `PROFILE_W` from `./bands`, which is module-private today, so
         the spec does not resolve. This is the constant-unification half.
      2. A new case in `ChartEngine.test.ts`'s V6 block asserts the WIDE arm draws the band at
         full alpha: value-area bar 1.0, outside-the-area bar 0.34, zero rule 1.0. It fails
         today at 0.6, `0.34 * 0.6` and 0.6, because `INLINE_ALPHA` is applied on both arms.
         The three existing narrow-arm alpha cases are the control and must stay green
         throughout, since the narrow arm keeps the 0.6.

      Command: `npx vitest run src/features/chart/engine/bands.test.ts src/features/chart/engine/ChartEngine.test.ts`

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

OPEN:

- **V9 carries a question about product text and it is not settled.** The exclusion moves POC,
  VAH and VAL out of the label gutter and into the band as bare three-letter tags, but a level in
  that trio can carry annotations the tag has no room for: the COB merge appends ` +RESTING` and
  the naked pass appends ` · NAKED`, so `POC · NAKED` is producible and the band tag would say
  only `POC`. The band's tag sits inside the 65 px volume sub-band, which is narrower than the
  90 px gutter field the annotated form already fills, so carrying the suffix into the band is
  not available. Raise it at V9 with a recommendation rather than choosing silently, because what
  a trader reads is the operator's call. V7 and V8 do not depend on the answer.

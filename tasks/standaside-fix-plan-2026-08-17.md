# Fix plan: the stand-aside directive, the frozen-looking briefs, and the silent signal thread

```
STATUS: awaiting operator ruling on F1 / F4 / F5; F2 design pass queued behind that ruling
LAST UPDATED: 2026-08-17, same session as tasks/brief-standaside-recheck-2026-08-17.md
DONE:
  - re-measurement of the whole surface committed at 4f765cf (recheck doc)
  - this plan, the D257 row, the operator-ruling register row, and the A2-row
    cross-reference committed together (this commit)
NEXT: on the F1 ruling, build F1 red-first (failing fusion tests committed alone,
  then the code), mutation pass, council review (opus-reviewer shape: Opus max +
  Fable max as two parallel agent() legs), then scripts/deploy.ps1. F2 design pass
  (opus-planner) dispatches after the F1 ruling so the design knows F1's state.
DECIDED: (D257) the BALANCED-vs-DEFER variant is closed, BALANCED stays; A2 stays
  closed even though its revisit trigger fired, because F1 subsumes it.
OPEN: F1 ruling; F2 ruling after its design pass; F4 wording sign-off at draft;
  F5 env application (operator applies, .env writes are operator-only).
```

## The operator ruling this plan is built under

**"I want the changes live and reflecting everywhere where they appear, no shadow or
nulls."** Given 2026-08-17, mid-turn, while this plan was being researched. Read as:

1. Fixes land on the **live emission path** and every surface that renders them
   (briefs, signal cards, Telegram, dashboard) in the same change. No half-integration
   that leaves a surface showing a placeholder where a live value belongs.
2. **No shadow legs.** `AI_BRIEF_MODE=mech_shadow` (and `shadow`) are off the table as
   vehicles. This **withdraws D-B item 1** (the mech_shadow switch recommended for M1
   parity data) in `docs/implementation-order-2026-08-15.md` §4. Consequence, flagged
   rather than decided here: M1 (LLM-vs-mech parity reading) loses its instrument;
   if it is ever wanted it must be redesigned onto stored history (the 07-30 to 08-04
   no-LLM window is the natural control). M1 was last in the queue, so nothing moves.
3. The `brain_*` columns stay NULL in `mech` mode **by design**: only a shadow LLM
   call could fill them, and the same sentence forbids that call. "No nulls" is read
   as rule 1 (no placeholder surfaces), not as an instruction to fabricate provenance.

If reading 3 is wrong and the operator wants those columns populated some other way,
say so; nothing below depends on it.

## What is broken, in one paragraph

Both sprints are deployed and working (`tasks/brief-standaside-recheck-2026-08-17.md`).
The specialist legs are now healthy on GC and they vote NEUTRAL, so fusion reads
INCONCLUSIVE, and the directive's only directional doors need `flow_agreement ==
"COHERENT"` (`mech_directive.py:824,:831`) or a price trend OPPOSING the dominant side
(reversal, `:814-818`). A healthy-but-flat leg **vetoes** coherence
(`fusion.py:239,:201`), the delta leg is flat on 97 to 99.7% of windows by
construction (p95 reward floors), and price trend can never confirm, only oppose. So
the directive is BALANCE/WAIT on 23 of 24 cycles, the briefs render the BALANCE
template's fixed hypothesis block, and every signal attempt declines `MECH_WAIT`. On
ES (and NQ partly) there is a second, upstream cause: the svi leg itself is still
degraded `warmup`, so those panels read WARMING before any of this matters.

## What the register has already closed here (do not re-litigate)

- **A2 is CLOSED INEFFECTIVE** (D191, `docs/work-inventory.md:931`): its addressable
  population was at most 7 cycles in 1,095, and R4 catches INTERNAL_DISAGREE before
  `_select_regime` anyway. Its revisit trigger ("when the SVI degrade rate falls") has
  now fired on GC, but A2 stays closed: under F1 below, a directional svi leg makes
  the panel non-INCONCLUSIVE by construction, so admitting INCONCLUSIVE panels can
  never again be the binding relaxation. F1 subsumes A2's intent correctly.
- **A3 is KILLED** (operator ruling 2026-08-13, `docs/work-inventory.md:933`): there
  is no degraded-but-usable SVI state to pass through; `warmup` belongs to T5 and
  `stale_clock` was re-filed as T23. Nothing in this plan re-files it, and nothing
  touches `_fstate`, which is a mutation-pinned cross-dimension contract.
- **Delta floor options 1 and 2 are refuted** (`tasks/mech-input-path-diagnosis-2026-08-11.md`):
  below the floor the delta sign is noise (48 to 51% agreement with the forward move),
  so lowering or per-product-scaling the floor admits coin flips.
- **The BALANCED-vs-DEFER variant is closed by D257, BALANCED stays.** Two reasons,
  either sufficient. (a) Below the floor the sign is noise, so "balanced flow" is the
  honest assertion; DEFER would claim "could not read" about a read that succeeded.
  (b) Composition: `fuse_flow_vote` sends any present-but-degraded CVD leg to
  INCONCLUSIVE (`fusion.py:232-236`), so a DEFER'd below-floor leg would **veto the
  very panels F1 opens**; DEFER is strictly worse than BALANCED under either F1
  outcome, and identical in effect today.

## The fixes

### F1: a healthy flat leg abstains instead of vetoing (fusion doctrine change)

Option 3 of the 08-11 diagnosis, unruled until now. One sentence of doctrine: **a
healthy leg with nothing to say is treated exactly like an absent leg, everywhere in
the flow vote.** Today a single directional leg whose sibling is ABSENT already counts
COHERENT vote=±1 (`fusion.py:204`), while the same leg next to a present-but-flat
sibling reads INCONCLUSIVE; F1 removes that asymmetry. COHERENT becomes "at least one
directional present leg, and no leg opposing". Untouched: pure-flat panels stay
INCONCLUSIVE, opposing signs stay INTERNAL_DISAGREE, degraded CVD stays INCONCLUSIVE,
degraded/warming SVI stays WARMING, and the `emerging_enabled` demotion arm keeps its
meaning (both flags on still demotes the single-leg shape to the advisory EMERGING,
exactly as it does for the ABSENT-sibling case today).

- **Replay-validated** on 411 stored panels (08-05 to 08-11): COHERENT 1 (0.24%) to
  40 (9.7%); the WARMING share untouched at 56.9%. That 9.7% is a panel-stage upper
  bound, not an emission prediction: the directive still needs dominant alignment,
  `svi_state` in TRENDING/DRIFT, no R3/R6/R7, and the tier gate.
- **It binds more now than in the replay window**: the replay ran when svi was
  degraded 56.9% of panels; post-specialist-sprint GC svi is healthy on ~7 of 8
  cycles, and healthy svi reads directional roughly 20% of the time (T10's
  distribution: 31 directional of 160 non-degraded findings). Expect GC COHERENT
  well above the replay's 9.7% once live.
- **What it does not fix**: the 3am shape. At 01:00Z today svi read NEUTRAL while the
  ladder read TRENDING_UP; F1 opens the door only when svi reads directional. That
  gap is F2's.
- Build standard: red-first (failing tests committed alone), mutation pass, council
  review at max (live emission path), `scripts/deploy.ps1`, then live verification
  (below). Ships live on all three products; no soak leg, per the ruling above.

### F2: a price-led continuation door (design pass, then ruling, then build)

The direct fix for the operator's observed contradiction: two regime-watch advisories
on the long side, then a stand-aside brief. The directive **already receives** the
ladder labels the detector advises on (`inputs.trend_30m` / `trend_1h`,
`mech_directive.py:446-451`) and uses them only to oppose (the reversal arm). At
01:00Z today every internal was flat (svi NEUTRAL, delta BALANCED, dominant NEUTRAL)
while the ladder held TRENDING_UP, so **no flow-side change can open that cycle**;
only a door where the established trend supplies the direction can.

Shape to be designed (leading candidate): when the ladder holds DRIFT/TRENDING on one
side, and no internal opposes (no INTERNAL_DISAGREE, svi not opposing-side, not
r3/r7), select CONTINUATION on that side with conviction capped WEAK and invalidation
anchored to the drift structure. This is a genuine doctrine change: price evidence may
lead, internals demote from co-requirement to veto. It is the change that makes the
directive consistent with the advisory the trader already received on their phone.

Input plumbing already exists, so it is a door change in `_select_regime`, not new
wiring. Needs its own design pass (opus-planner) because the guard set, the conviction
cap, the invalidation anchor, and the interaction with the reversal arm (which reads
the same `pt`) each have real alternatives. Design pass dispatches after the F1
ruling so the design assumes the right fusion doctrine; ruling on the designed door
comes back to the operator; build to the same standard as F1.

### F3: the WARMING half on ES and NQ (already queued, no new ruling)

ES svi read 8/8 degraded `warmup` in the recheck window; that window was
weekend-heavy, so re-measure after tonight's 22:00Z reopen before treating it as the
live rate. The fix path is already the top of tier 5 in
`docs/implementation-order-2026-08-15.md`: **build T24 Layer 1** (ruled D231:
contiguity, 5-minute tolerance, structural close exclusion, front month only, fill
only missing sub-ranges; D250: distinct `source` literal, harness check first,
one-product-one-week first run), then **re-measure T5**, then rule the
`warm_up_buckets = 20` calibration. The seed race half (T22) is already in the
deployed 08-15 image (`e3700f6` wait_for_postgres and `83cf6c5` suites_failed, both
committed 08-13, image built 08-15 06:03Z). F1 without F3 leaves ES/NQ panels WARMING
whenever the seed has not filled; F3 without F1 leaves healthy panels INCONCLUSIVE.
They compose; neither substitutes.

### F4: briefs render what the system sees (kills the perceived blindness)

The BALANCE brief renders the doctrine constants (P 0.30/0.40/0.25) and a fixed
sentence, and nothing from the transition detector, which is why a brief minutes
after two advisories reads as blind. Add to the brief's evidence block the current
ladder/transition state and any advisory sent in the last hour, for example:
"Regime watch: TRENDING_UP escalation 01:09Z; directive holds BALANCE, flow internals
flat." The doctrine constants stay; the brief stops contradicting the trader's own
notification history even on cycles where standing aside is correct. The wording is
operator-facing product text, so the draft comes back for sign-off; the decision to
include it is what this plan asks. Renders on every brief surface (Telegram and
dashboard) in the same change, per the ruling above.

### F5: the surviving D-B switches (operator applies; env is operator-only)

Item 1 (mech_shadow) is withdrawn by today's ruling. The surviving two align exactly
with "live and reflecting everywhere":

- **Item 2**: `AI_VALUE_REJECT_ENABLED=true` on ES and NQ. Unlocks `RECIPE_VP_EDGE`,
  dead code while the flag is unset. The flag is also unset on GC; D-B scoped the
  switch to ES/NQ, so GC is a one-word extension if wanted, not assumed here.
- **Item 3**: the ES/NQ soak window as D-B defines it.

Application is an `.env.prod` edit plus a recreate of the two product containers, and
`.env` writes are operator-only by standing STOP condition. Snippet on the ruling:

```
# .env.prod (ES and NQ services read it; recreate them after editing)
AI_VALUE_REJECT_ENABLED=true
```
then: `docker compose --env-file .env.prod -p booksmart up -d booksmart-es booksmart-nq`

## Verification, stated before the build starts

- **F1 close condition**: within the first live sessions after deploy, the GC flow
  panel shows COHERENT on a non-trivial share of healthy directional-svi cycles
  (replay floor: ~10% of all panels), and at least one directive selects a
  CONTINUATION regime on a cycle where delta was below floor. Command: the recheck
  doc's panel query over `staging_fusion_panels` / `staging_mech_directives`.
- **Signal path**: `signal_attempts` shows declines other than `MECH_WAIT` falling
  below 100% ex-08-14. No promise of an emitted signal by a date; the promise is the
  gate opens whenever svi reads directional, which is market-dependent.
- **F4 close condition**: a BALANCE brief generated within an hour of a sent advisory
  names that advisory.
- Suite and lint before any commit: `PYTHONPATH=src python -m pytest tests -q`,
  `python -m ruff check src scripts tests`.

## The rest of the pending queue, reconciled

- **D-B**: item 1 withdrawn (this plan); items 2 and 3 are F5.
- **D-G** (authorize C2, costs one live product's feed 0.6 to 23.6 s): untouched,
  still open, unrelated to this surface.
- **D-E** (iVolatility credential rotation at the vendor): untouched, still open.
- **C1 step 4** (bridge image deploy authorization): untouched, still open.
- **Tier 5** (`docs/implementation-order-2026-08-15.md`): T24 build is F3's first
  step, so this plan consumes the queue head rather than jumping it. T23
  (stale_clock ruling) stays ranked below T5. M1 last, and see ruling consequence 2.
- **Persistence plan** schedule row 1: startable and displaced by this plan, on the
  assumption that the operator's two turns today express priority. Say so if wrong.
- **The other session's chart-gutter chain and its uncommitted section in
  `tasks/mech-input-path-diagnosis-2026-08-11.md`**: untouched by any edit here.

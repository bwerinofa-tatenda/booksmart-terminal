# Direction bias and the quiet windows - diagnosis

**STATUS:** ROOT CAUSE ESTABLISHED IN CODE AND MEASURED ON THE TAPE. FIX NOT
APPLIED (bin 2: the fix is a doctrine change to how direction is selected, which
is a product decision on the live emission path).

**LAST UPDATED:** 2026-08-20 20:10Z

**DONE:** measurement only, no code touched. This file is the artifact.
Companion files: `tasks/signal-stop-geometry-2026-08-20.md` (stop geometry,
451d6af), `tasks/gc-options-dark-2026-08-20.md`, `tasks/feed-dark-2026-08-20.md`.

**NEXT:** operator decision on the regime doctrine. See "The fix, unapplied".

**OPEN:**
- Why SVI read DRIFT_SHORT at 05:00-07:00Z on 08-19 while the tape delta was
  POSITIVE (+421, +203 per hour) and price was rising. Leading hypothesis: the
  tracker's publish-time confirmation hysteresis carrying 08-18's genuine
  selloff regime into the next day. Not measured.
- The attempt log only began SKIPPING at ~13:00Z on 08-19, though
  `tasks/feed-dark-2026-08-20.md` records the live feed lost from 01:20Z. The
  signals emitted 03:10-10:00Z on 08-19 therefore ran on inputs whose live-tape
  provenance is unclear (GC minute bars for those hours are `source=history`
  only). The freshness gate lagging a dead feed by ~12 hours is its own defect.

---

## The operator's reports, decomposed

Four named misses plus the wrong-direction reports. Sessions in UTC (ASIA
00-07Z, LON 07-13Z, NY 13-21Z).

| miss | what the market did | what the system did | cause |
|---|---|---|---|
| ES long 08-19 LON | 7714 -> 7758 | 34 MECH_WAIT, zero directional attempts | ES cannot take a side: SVI degraded or NEUTRAL 49 of 50 cycles, and no directional regime exists without SVI |
| NQ long 08-19 LON | 29558 -> 29757 | CAUGHT: directive LONG, 6 emitted | all killed by the stop-geometry defect (companion file); every one reached T3 |
| GC long 08-19 NY (14:00Z on) | 4496 -> 4580 | 42 SKIPPED | feed dark; unwinnable |
| Asia + London short 08-20 | NQ 29672 -> 29240, GC 4568 -> 4506 | 75 SKIPPED per product | feed dark until 12:26Z; unwinnable |
| GC NY long 08-20 | 4529 -> 4597 | 13 SHORT attempts (1 emitted 13:00Z, 12 floor-gated), 0 LONG | the direction defect below |
| "great long signals emitted as short" | GC rallying both days | GC directives 08-19/08-20: NEUTRAL 44, SHORT 6, LONG 1 | same defect |

Two of the six are the feed outage and were unwinnable. One (NQ) was caught and
destroyed by stop geometry. One (ES) is input starvation. The remaining two are
the direction defect proper.

## Root cause: direction is selected from flow alone, and price never gets a vote

`src/booksmart/ai/mech_directive.py:853-868`, the continuation branch of
`_select_regime`:

    if (dominant == "SHORT"
        and flow_agreement == "COHERENT"
        and svi_state in {"TRENDING_SHORT", "DRIFT_SHORT"}
        and not r3_raw):
        return "CONTINUATION_DOWN"

Every term is flow-derived: `dominant` is the fusion alignment of the
dimensions, `svi_state` is signed-volume-imbalance direction, `flow_agreement`
is svi-vs-delta coherence. `price` is a parameter of the function and is
consulted only by the COILING branch (value-area containment). Nothing anywhere
in the cascade asks which way price is actually going.

`mech_dimensions.py:166-168` states the design single point of failure
explicitly: no `CONTINUATION_*` regime can be selected unless SVI's state
agrees, so SVI direction IS system direction whenever the system is directional.

### Measured on the tape, both failure shapes

**Shape 1 - absorption read as continuation (08-20 NY).** The directive said
CONTINUATION_DOWN / bias SHORT at 12:26Z and 14:00Z, and REVERSAL_TOP / SHORT
at 15:00Z. The tape those hours:

| hour | aggressor delta | price |
|---|---|---|
| 14:00Z | **-1147** | 4535.8 -> 4572.0 |
| 15:00Z | -415 | into the 4597.1 high |

Heavy aggressive selling absorbed while price rallies is the strongest
failed-selling tape there is, and the system's own panel labelled it
(`flow quality: EXHAUSTION(svi_absorbing)` at 15:00Z) while choosing SHORT.
Under this cascade the read is definitional: negative flow + coherence =
continuation down, whatever price does. The 13:00Z emitted short (200826NY1,
stopped in 60 seconds) and all 12 floor-gated shorts came off these directives.
At 14:00Z the options specialist said LONG and was outvoted by svi + liquidity.

**Shape 2 - flow read wrong even in flow terms (08-19 LON).** SVI said
DRIFT_SHORT at 05:00-07:00Z while hourly delta was +421, +12, +203 and price
rose off the 4378 low. Three shorts emitted 07:10-07:50Z, all stopped by 08:09Z,
and GC then rallied 180 points. This is the OPEN item (hysteresis hypothesis).

### The R6 asymmetry that suppresses recovery longs

A selloff leaves price BELOW value, so the next morning's shorts fire with no
veto. A rally off that low must travel THROUGH value, where R6 fires
("chop / rotation inside value - BALANCE, WAIT"). Measured: GC 08-19 08:00Z had
long-alignment 1, short-alignment 0, dominant LONG - and the directive was
NEUTRAL with R6 fired, while the mirror-image 05:00Z reading (sa=1, la=0) had
produced a SHORT bias unvetoed. ES sat in this trap its entire London rally
(R6 fired 10:00Z and 11:00Z). By the time price exits value upward, the rally is
an absorption tape and Shape 1 takes over. The two shapes chain: longs are
vetoed inside value, then inverted above it.

### Fragility of the votes

The fusion alignment scores that set `dominant` ran 0 to 2 all week. A single
dimension voting while the others sit NEUTRAL sets the direction of a real
emitted trade. Both wrong-direction moments were decided by exactly two voters
(svi + liquidity, both flow-family, both reading the same tape the same way)
against an options specialist saying LONG.

### What was protective

The emission floor gated 12 of the 13 SHORT attempts on 08-20 NY
(SCORE_BELOW_FLOOR). The floor is currently the only thing standing between the
direction defect and the Telegram channel. Do not loosen it to get volume back.

## Ruled out

- **A stuck or inverted indicator.** SVI does publish DRIFT_LONG (6 of 20
  directional reads across 08-18/08-20) and liquidity published LONG/BREAKOUT
  9 times on 08-19. The indicators move; the aggregation discards the long
  readings (R6) and converts flow-short into trade-short (cascade).
- **The GC options darkness.** Wrong-direction emissions span 08-14 to 08-20,
  mostly with options healthy; at the worst moment (08-20 14:00Z) the options
  specialist was the one voting LONG.
- **The LLM leg.** Off since 08-05; every directive here is mech.

## The fix, unapplied

All doctrine, so all operator calls.

1. **Give price a vote in the continuation cascade.** Require the price side to
   agree with the flow side before CONTINUATION_* (a structural drift check over
   the last N minutes, or the existing regime-transition machinery), and treat
   flow-vs-price DISAGREEMENT as the absorption/exhaustion fact it is - a
   candidate for the OPPOSITE side, not for continuation. The system already
   computes everything needed: the 15:00Z panel carried
   `EXHAUSTION(svi_absorbing)` while shorting the top of a 60-point rally.
2. **Re-examine R6's value-area geometry after a range shift.** As written it
   structurally vetoes the recovery leg of any V-bottom. The cheapest form: R6
   should not fire when price is traversing value directionally on elevated
   volume (its own text says "rotation").
3. **ES is a separate infrastructure item.** With SVI degraded or NEUTRAL ~98%
   of cycles, ES can never be directional by design. Either fix SVI's inputs on
   ES or accept ES silence as intended.

**Recommended: 1, then 2, red tests first** (a fixture replaying 08-20
14:00-15:00Z must refuse CONTINUATION_DOWN). The stop-geometry fix in the
companion file is still the higher-expectancy change and is independent.

**This recommendation is mine, not the operator's.** If it is taken and turns
out wrong, it was wrong when I wrote it.
